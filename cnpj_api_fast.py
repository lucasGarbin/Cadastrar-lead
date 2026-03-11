import requests
import time
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from bs4 import BeautifulSoup


class CNPJApi:
    """Busca dados de CNPJ usando APIs públicas brasileiras (versão paralela com threads)"""
    
    def __init__(self, max_workers=5):
        self.max_workers = max_workers
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def limpar_cnpj(self, cnpj):
        """Remove caracteres não numéricos do CNPJ"""
        return re.sub(r'\D', '', cnpj)
    
    def buscar_dados_cnpj(self, cnpj):
        """Busca dados da empresa pelo CNPJ"""
        cnpj_limpo = self.limpar_cnpj(cnpj)
        
        if len(cnpj_limpo) != 14:
            print(f"CNPJ inválido: {cnpj}")
            return None
        
        cnpj_formatado = f"{cnpj_limpo[:2]}.{cnpj_limpo[2:5]}.{cnpj_limpo[5:8]}/{cnpj_limpo[8:12]}-{cnpj_limpo[12:]}"
        
        print(f"Buscando: {cnpj_formatado}")
        
        # Tenta API 1: BrasilAPI (mais confiável)
        dados = self._buscar_brasilapi(cnpj_limpo, cnpj_formatado)
        if dados:
            # Se não tem telefone, tenta buscar no Google
            if not dados.get('telefone') or dados['telefone'] == '':
                print(f"  -> Telefone vazio, buscando no Google...")
                telefone_google = self._buscar_telefone_google(dados['nome'], dados.get('cidade', ''))
                if telefone_google:
                    dados['telefone'] = telefone_google
                    print(f"  [OK] Telefone encontrado no Google: {telefone_google}")
            return dados
        
        # Tenta API 2: ReceitaWS (boa para telefone)
        dados = self._buscar_receitaws(cnpj_limpo, cnpj_formatado)
        if dados:
            if not dados.get('telefone') or dados['telefone'] == '':
                print(f"  -> Telefone vazio, buscando no Google...")
                telefone_google = self._buscar_telefone_google(dados['nome'], dados.get('cidade', ''))
                if telefone_google:
                    dados['telefone'] = telefone_google
                    print(f"  [OK] Telefone encontrado no Google: {telefone_google}")
            return dados
        
        # Tenta API 3: Minha Receita (excelente fallback)
        dados = self._buscar_minha_receita(cnpj_limpo, cnpj_formatado)
        if dados:
            if not dados.get('telefone') or dados['telefone'] == '':
                print(f"  -> Telefone vazio, buscando no Google...")
                telefone_google = self._buscar_telefone_google(dados['nome'], dados.get('cidade', ''))
                if telefone_google:
                    dados['telefone'] = telefone_google
                    print(f"  [OK] Telefone encontrado no Google: {telefone_google}")
            return dados
        
        # Tenta API 4: CNPJ.ws
        dados = self._buscar_cnpjws(cnpj_limpo, cnpj_formatado)
        if dados:
            if not dados.get('telefone') or dados['telefone'] == '':
                print(f"  -> Telefone vazio, buscando no Google...")
                telefone_google = self._buscar_telefone_google(dados['nome'], dados.get('cidade', ''))
                if telefone_google:
                    dados['telefone'] = telefone_google
                    print(f"  [OK] Telefone encontrado no Google: {telefone_google}")
            return dados
        
        print(f"  [X] Não foi possível obter dados de {cnpj_formatado}")
        return None
    
    def buscar_multiplos_cnpjs(self, cnpjs):
        """Busca dados de múltiplos CNPJs em paralelo usando threads"""
        resultados = []
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submete todas as tarefas
            future_to_cnpj = {executor.submit(self.buscar_dados_cnpj, cnpj): cnpj for cnpj in cnpjs}
            
            # Coleta resultados conforme completam
            for future in as_completed(future_to_cnpj):
                try:
                    dados = future.result()
                    if dados:
                        resultados.append(dados)
                except Exception as e:
                    cnpj = future_to_cnpj[future]
                    print(f"Erro ao processar {cnpj}: {e}")
        
        return resultados
    
    def _buscar_brasilapi(self, cnpj_limpo, cnpj_formatado):
        """Busca usando BrasilAPI (com retry e backoff)"""
        url = f"https://brasilapi.com.br/api/cnpj/v1/{cnpj_limpo}"
        tentativas = 3
        espera = 2
        
        session = requests.Session()
        session.headers.update(self.headers)
        
        for i in range(tentativas):
            try:
                if i == 0:
                    print(f"  -> Consultando BrasilAPI...")
                
                response = session.get(url, timeout=15)
                
                if response.status_code == 429:
                    print(f"  [!] BrasilAPI: Limite atingido, aguardando {espera}s (tentativa {i+1}/{tentativas})...")
                    time.sleep(espera)
                    espera *= 2  # Backoff exponencial
                    continue
                
                if response.status_code != 200:
                    return None
                
                data = response.json()
                
                # Formata telefone
                telefone = data.get('ddd_telefone_1', '')
                if telefone:
                    telefone = self.limpar_cnpj(telefone)
                    if len(telefone) >= 10:
                        if len(telefone) == 10:
                            telefone = f"({telefone[:2]}) {telefone[2:6]}-{telefone[6:]}"
                        else:
                            telefone = f"({telefone[:2]}) {telefone[2:7]}-{telefone[7:]}"
                
                # Monta endereço completo
                logradouro = data.get('descricao_tipo_de_logradouro', '') + ' ' + data.get('logradouro', '')
                numero = data.get('numero', '')
                if numero:
                    logradouro = f"{logradouro.strip()}, {numero}"
                
                dados = {
                    'cnpj': cnpj_formatado,
                    'nome': data.get('razao_social', '') or data.get('nome_fantasia', ''),
                    'email': data.get('email', ''),
                    'telefone': telefone,
                    'cep': data.get('cep', '').replace('.', ''),
                    'logradouro': logradouro.strip(),
                    'bairro': data.get('bairro', ''),
                    'cidade': data.get('municipio', ''),
                    'uf': data.get('uf', ''),
                    'complemento': data.get('complemento', '')
                }
                
                print(f"  [OK] Encontrado: {dados['nome']}")
                return dados
                
            except Exception as e:
                if i == tentativas - 1:
                    print(f"  [!] BrasilAPI falhou: {str(e)}")
                    return None
                time.sleep(espera)
                espera *= 2
        
        return None
    
    def _buscar_receitaws(self, cnpj_limpo, cnpj_formatado):
        """Busca usando ReceitaWS (boa para telefone)"""
        try:
            url = f"https://www.receitaws.com.br/v1/cnpj/{cnpj_limpo}"
            print(f"  -> Consultando ReceitaWS...")
            
            session = requests.Session()
            session.headers.update(self.headers)
            
            response = session.get(url, timeout=15)
            
            if response.status_code == 429:
                print(f"  [!] ReceitaWS: Limite atingido, aguardando 20s...")
                time.sleep(20)
                response = session.get(url, timeout=15)
            
            if response.status_code != 200:
                return None
            
            data = response.json()
            
            if data.get('status') == 'ERROR':
                return None
            
            # Formata telefone
            telefone = data.get('telefone', '')
            if telefone:
                telefone = telefone.replace('(', '').replace(')', '').replace('-', '').replace(' ', '')
                if len(telefone) >= 10:
                    if len(telefone) == 10:
                        telefone = f"({telefone[:2]}) {telefone[2:6]}-{telefone[6:]}"
                    else:
                        telefone = f"({telefone[:2]}) {telefone[2:7]}-{telefone[7:]}"
            
            # Monta endereço
            logradouro = data.get('logradouro', '')
            numero = data.get('numero', '')
            if numero:
                logradouro = f"{logradouro}, {numero}"
            
            dados = {
                'cnpj': cnpj_formatado,
                'nome': data.get('nome', '') or data.get('fantasia', ''),
                'email': data.get('email', ''),
                'telefone': telefone,
                'cep': data.get('cep', '').replace('.', '').replace('-', ''),
                'logradouro': logradouro.strip(),
                'bairro': data.get('bairro', ''),
                'cidade': data.get('municipio', ''),
                'uf': data.get('uf', ''),
                'complemento': data.get('complemento', '')
            }
            
            print(f"  [OK] Encontrado: {dados['nome']}")
            return dados
            
        except Exception as e:
            print(f"  [!] ReceitaWS falhou: {str(e)}")
            return None

            
    def _buscar_minha_receita(self, cnpj_limpo, cnpj_formatado):
        """Busca usando Minha Receita (fallback robusto)"""
        try:
            url = f"https://minhareceita.org/{cnpj_limpo}"
            print(f"  -> Consultando Minha Receita...")
            
            session = requests.Session()
            session.headers.update(self.headers)
            
            response = session.get(url, timeout=15)
            if response.status_code != 200:
                return None
            
            data = response.json()
            
            # Formata telefone
            telefone = data.get('ddd_telefone_1', '')
            if telefone:
                telefone = self.limpar_cnpj(telefone)
                if len(telefone) >= 10:
                    if len(telefone) == 10:
                        telefone = f"({telefone[:2]}) {telefone[2:6]}-{telefone[6:]}"
                    else:
                        telefone = f"({telefone[:2]}) {telefone[2:7]}-{telefone[7:]}"
            
            # Endereço
            logradouro = data.get('logradouro', '')
            numero = data.get('numero', '')
            if numero:
                logradouro = f"{logradouro}, {numero}"
            
            dados = {
                'cnpj': cnpj_formatado,
                'nome': data.get('razao_social', '') or data.get('nome_fantasia', ''),
                'email': data.get('email', ''),
                'telefone': telefone,
                'cep': data.get('cep', '').replace('.', ''),
                'logradouro': logradouro.strip(),
                'bairro': data.get('bairro', ''),
                'cidade': data.get('municipio', ''),
                'uf': data.get('uf', ''),
                'complemento': data.get('complemento', '')
            }
            
            print(f"  [OK] Encontrado: {dados['nome']}")
            return dados
        except Exception as e:
            print(f"  [!] Minha Receita falhou: {str(e)}")
            return None

    def _buscar_cnpjws(self, cnpj_limpo, cnpj_formatado):
        """Busca usando CNPJ.ws"""
        try:
            url = f"https://publica.cnpj.ws/cnpj/{cnpj_limpo}"
            print(f"  -> Consultando CNPJ.ws...")
            
            session = requests.Session()
            session.headers.update(self.headers)
            
            response = session.get(url, timeout=15)
            
            if response.status_code != 200:
                return None
            
            data = response.json()
            
            # Formata telefone
            telefone = ''
            if data.get('estabelecimento', {}).get('ddd1'):
                ddd = data['estabelecimento']['ddd1']
                tel = data['estabelecimento'].get('telefone1', '')
                if tel:
                    tel_limpo = self.limpar_cnpj(tel)
                    if len(tel_limpo) == 8:
                        telefone = f"({ddd}) {tel_limpo[:4]}-{tel_limpo[4:]}"
                    elif len(tel_limpo) == 9:
                        telefone = f"({ddd}) {tel_limpo[:5]}-{tel_limpo[5:]}"
            
            # Endereço
            estab = data.get('estabelecimento', {})
            logradouro = estab.get('tipo_logradouro', '') + ' ' + estab.get('logradouro', '')
            numero = estab.get('numero', '')
            if numero:
                logradouro = f"{logradouro.strip()}, {numero}"
            
            dados = {
                'cnpj': cnpj_formatado,
                'nome': data.get('razao_social', '') or estab.get('nome_fantasia', ''),
                'email': estab.get('email', ''),
                'telefone': telefone,
                'cep': estab.get('cep', '').replace('.', ''),
                'logradouro': logradouro.strip(),
                'bairro': estab.get('bairro', ''),
                'cidade': estab.get('cidade', {}).get('nome', ''),
                'uf': estab.get('estado', {}).get('sigla', ''),
                'complemento': estab.get('complemento', '')
            }
            
            print(f"  [OK] Encontrado: {dados['nome']}")
            return dados
            
        except Exception as e:
            print(f"  [!] CNPJ.ws falhou: {str(e)}")
            return None
    
    def _buscar_telefone_google(self, nome_empresa, cidade=''):
        """Busca telefone da empresa no Google (com validação)"""
        try:
            # Monta query de busca mais específica
            query = f'"{nome_empresa}" {cidade} telefone'.strip()
            url = f"https://www.google.com/search?q={requests.utils.quote(query)}"
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
            }
            
            # Delay para não ser bloqueado
            time.sleep(1)
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code != 200:
                return None
            
            soup = BeautifulSoup(response.content, 'html.parser')
            texto = soup.get_text()
            
            # Procura por padrões de telefone brasileiro
            # Padrões: (11) 99999-9999, (11) 9999-9999, 11 99999-9999, etc
            padrao = r'\(?0?\d{2}\)?\s?\d{4,5}[-\s]?\d{4}'
            telefones_encontrados = re.findall(padrao, texto)
            
            if not telefones_encontrados:
                return None
            
            # Filtra e valida telefones
            telefones_validos = []
            for tel in telefones_encontrados:
                tel_limpo = re.sub(r'\D', '', tel)
                
                # Remove 0 do início se tiver
                if tel_limpo.startswith('0'):
                    tel_limpo = tel_limpo[1:]
                
                # Valida: deve ter 10 ou 11 dígitos
                if len(tel_limpo) in [10, 11]:
                    # Valida DDD (11-99)
                    ddd = int(tel_limpo[:2])
                    if 11 <= ddd <= 99:
                        telefones_validos.append(tel_limpo)
            
            if not telefones_validos:
                return None
            
            # Pega o primeiro telefone válido e formata
            telefone = telefones_validos[0]
            if len(telefone) == 10:
                return f"({telefone[:2]}) {telefone[2:6]}-{telefone[6:]}"
            else:
                return f"({telefone[:2]}) {telefone[2:7]}-{telefone[7:]}"
            
        except Exception as e:
            return None
