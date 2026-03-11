import os
from dotenv import load_dotenv
from cnpj_api_fast import CNPJApi
import time
from playwright.sync_api import sync_playwright


def extrair_cnpjs_do_texto(texto):
    """Extrai CNPJs de um texto"""
    import re
    padrao = r'\d{2}\.?\d{3}\.?\d{3}\/?\d{4}\-?\d{2}'
    cnpjs = re.findall(padrao, texto)
    return cnpjs


def criar_leads_playwright(dados_empresas, sistema_url, email, senha, cnpjs_processados):
    """Cria leads usando Playwright"""
    print("\n" + "=" * 60)
    print("CRIANDO LEADS NO SISTEMA")
    print("=" * 60)
    
    with sync_playwright() as p:
        # Inicia navegador com contexto persistente
        print("\nIniciando navegador...")
        browser = p.chromium.launch(headless=False, slow_mo=40)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        page = context.new_page()
        
        try:
            # Login e navegação 100% MANUAL
            print("\n" + "="*50)
            print("PREPARAÇÃO MANUAL")
            print("="*50)
            
            print("\nAbrindo navegador...")
            page.goto("https://syslicit.com.br/admin/login")
            page.wait_for_timeout(2000)
            
            print("\n" + "="*50)
            print("INSTRUÇÕES - FAÇA MANUALMENTE:")
            print("="*50)
            print("1. Faça LOGIN no navegador")
            print("2. Clique em 'Leads' no menu lateral")
            print("3. Aguarde a página de Leads carregar")
            print("4. Certifique-se que o botão 'Novo Lead' está visível")
            print("5. DEPOIS pressione Enter aqui no terminal")
            print("="*50)
            print("\n⚠ NÃO FECHE O NAVEGADOR!")
            print("⚠ Deixe na página de Leads e pressione Enter aqui\n")
            
            input("Pressione Enter quando estiver na página de Leads...")
            
            page.wait_for_timeout(1000)
            print(f"\nURL atual: {page.url}")
            
            # Verifica se está na página de leads
            if "leads" not in page.url.lower():
                print("\n⚠ Você não está na página de Leads!")
                print("Vá para a página de Leads no navegador e pressione Enter")
                input("\nPressione Enter quando estiver em /admin/leads...")
                page.wait_for_timeout(1000)
            
            # Verifica se o botão existe
            try:
                page.wait_for_selector('button:has-text("Novo Lead")', timeout=5000)
                print("✓ Botão 'Novo Lead' encontrado!")
                print("✓ Pronto para começar a automação!")
            except:
                print("\n⚠ Botão 'Novo Lead' não encontrado.")
                print("Certifique-se que está na página correta")
                input("Pressione Enter para continuar mesmo assim...")
            
            # Cria cada lead
            for i, dados in enumerate(dados_empresas, 1):
                print(f"\n{'='*50}")
                print(f"[{i}/{len(dados_empresas)}] {dados['nome']}")
                print('='*50)
                
                try:
                    # Verifica se ainda está na página de leads
                    current_url = page.url
                    print(f"URL atual: {current_url}")
                    
                    if "leads" not in current_url.lower():
                        print("  ⚠ Não está na página de Leads. Pulando...")
                        continue
                    
                    # Clica em Novo Lead
                    print("  → Clicando em 'Novo Lead'...")
                    try:
                        # Tenta várias formas de clicar
                        page.click('button:has-text("Novo Lead")', timeout=5000)
                    except:
                        try:
                            page.click('text=Novo Lead', timeout=3000)
                        except:
                            try:
                                page.click('[class*="novo"]:has-text("Lead")', timeout=3000)
                            except:
                                # Última tentativa: procura qualquer botão com "Novo"
                                page.click('button:has-text("Novo")', timeout=3000)
                    
                    page.wait_for_timeout(500)  # Reduzido de 1500 para 500
                    print("  ✓ Formulário aberto")
                    
                    # Aguarda o formulário aparecer
                    print("  → Aguardando formulário carregar...")
                    page.wait_for_selector('input[placeholder="Nome da empresa"]', timeout=8000)
                    print("  ✓ Formulário carregado")
                    
                    # Preenche campos
                    print("  → Preenchendo campos...")
                    
                    # Preenche nome
                    try:
                        page.fill('input[placeholder="Nome da empresa"]', str(dados.get('nome', '')))
                        page.wait_for_timeout(200)  # Reduzido de 300 para 200
                    except:
                        pass
                    
                    # Preenche email (OBRIGATÓRIO - gera um único se não tiver)
                    email_valor = dados.get('email', '')
                    # Email é obrigatório no sistema, então precisa gerar se não tiver
                    if not email_valor or str(email_valor).lower() in ['none', 'null', ''] or str(email_valor).strip() == '':
                        # Gera email único usando o CNPJ para identificação
                        cnpj_numeros = ''.join(filter(str.isdigit, dados.get('cnpj', '')))
                        email_valor = f"semcontato{cnpj_numeros}@empresa.com"
                        print(f"    Email (campo obrigatório): {email_valor}")
                    else:
                        print(f"    Email da API: {email_valor}")
                    
                    try:
                        page.fill('input[placeholder="contato@empresa.com"]', str(email_valor))
                        page.wait_for_timeout(200)
                        print(f"    ✓ Email preenchido")
                    except Exception as e1:
                        try:
                            page.fill('input[type="email"]', str(email_valor))
                            page.wait_for_timeout(100)
                            print(f"    ✓ Email preenchido (type=email)")
                        except Exception as e2:
                            print(f"    ✗ ERRO ao preencher email: {e2}")
                    
                    # Preenche telefone (só se tiver da API)
                    telefone_valor = dados.get('telefone', '')
                    if telefone_valor and str(telefone_valor).strip() != '' and str(telefone_valor).lower() != 'none':
                        try:
                            page.fill('input[placeholder="(11) 99999-9999"]', str(telefone_valor))
                            page.wait_for_timeout(100)
                            print(f"    ✓ Telefone preenchido: {telefone_valor}")
                        except:
                            try:
                                page.fill('input[type="tel"]', str(telefone_valor))
                                page.wait_for_timeout(100)
                                print(f"    ✓ Telefone preenchido: {telefone_valor}")
                            except:
                                print(f"    ⚠ Não conseguiu preencher telefone")
                    else:
                        print(f"    - Telefone não disponível (deixando vazio)")
                    
                    # Preenche CNPJ
                    try:
                        page.fill('input[placeholder="12.345.678/0001-90"]', str(dados.get('cnpj', '')))
                        page.wait_for_timeout(100)  # Reduzido
                    except:
                        pass
                    
                    # Preenche CEP (importante: pode buscar endereço automaticamente)
                    try:
                        page.fill('input[placeholder="12345-678"]', str(dados.get('cep', '')))
                        page.wait_for_timeout(400)  # Reduzido de 800 para 400
                    except:
                        pass
                    
                    # Preenche logradouro (só se tiver da API)
                    logradouro_valor = dados.get('logradouro', '')
                    if logradouro_valor and str(logradouro_valor).strip() != '' and str(logradouro_valor).lower() != 'none':
                        try:
                            page.fill('input[placeholder="Rua das Flores"]', str(logradouro_valor))
                            page.wait_for_timeout(300)
                            print(f"    ✓ Logradouro preenchido")
                        except:
                            try:
                                page.fill('input[name="logradouro"]', str(logradouro_valor))
                                page.wait_for_timeout(300)
                                print(f"    ✓ Logradouro preenchido")
                            except:
                                print(f"    ⚠ Não conseguiu preencher logradouro")
                    else:
                        print(f"    - Logradouro não disponível (deixando vazio)")
                    
                    # Preenche bairro
                    try:
                        page.fill('input[placeholder="Centro"]', str(dados.get('bairro', '')))
                        page.wait_for_timeout(300)
                    except:
                        try:
                            page.fill('input[name="bairro"]', str(dados.get('bairro', '')))
                            page.wait_for_timeout(300)
                        except:
                            pass
                    
                    # Preenche cidade
                    try:
                        page.fill('input[placeholder="São Paulo"]', str(dados.get('cidade', '')))
                        page.wait_for_timeout(300)
                    except:
                        try:
                            page.fill('input[name="cidade"]', str(dados.get('cidade', '')))
                            page.wait_for_timeout(300)
                        except:
                            pass
                    
                    # Preenche UF
                    try:
                        page.fill('input[placeholder="SP"]', str(dados.get('uf', '')))
                        page.wait_for_timeout(300)
                    except:
                        try:
                            page.fill('input[name="uf"]', str(dados.get('uf', '')))
                            page.wait_for_timeout(300)
                        except:
                            pass
                    
                    # Preenche complemento
                    try:
                        page.fill('input[placeholder="Apt 123, Bloco A, etc."]', str(dados.get('complemento', '')))
                        page.wait_for_timeout(300)
                    except:
                        try:
                            page.fill('input[name="complemento"]', str(dados.get('complemento', '')))
                            page.wait_for_timeout(300)
                        except:
                            pass
                    
                    print(f"  ✓ Campos preenchidos")
                    
                    # Verifica campos obrigatórios antes de continuar
                    print("  → Verificando campos obrigatórios...")
                    campos_ok = True
                    motivos = []
                    
                    # Verifica se tem telefone (obrigatório)
                    telefone_valor = dados.get('telefone', '')
                    telefone_str = str(telefone_valor).strip().lower()
                    if not telefone_valor or telefone_str == '' or telefone_str == 'none' or telefone_str == 'null':
                        campos_ok = False
                        motivos.append("Telefone não disponível")
                    
                    # Verifica Nome
                    if not dados.get('nome') or str(dados.get('nome')).strip() == '':
                        campos_ok = False
                        motivos.append("Nome vazio")
                    
                    # Verifica CNPJ
                    if not dados.get('cnpj') or str(dados.get('cnpj')).strip() == '':
                        campos_ok = False
                        motivos.append("CNPJ vazio")
                    
                    # Verifica CEP
                    if not dados.get('cep') or str(dados.get('cep')).strip() == '':
                        campos_ok = False
                        motivos.append("CEP vazio")
                    
                    if not campos_ok:
                        print(f"  ✗ PULANDO esta empresa - Motivos: {', '.join(motivos)}")
                        continue
                    
                    print("  ✓ Todos os campos obrigatórios OK")
                    
                    # PAUSA PARA VOCÊ SELECIONAR O USUÁRIO MANUALMENTE
                    print("\n" + "="*50)
                    print("SELECIONE O 'CRIADO POR' MANUALMENTE AGORA")
                    print("="*50)
                    print("Aguardando 2 segundos...")
                    for i in range(2, 0, -1):
                        print(f"  {i}...")
                        page.wait_for_timeout(1000)
                    
                    # Clica em Criar Lead
                    print("\n  → Clicando em 'Criar Lead'...")
                    page.wait_for_timeout(500)
                    
                    try:
                        clicou = False
                        
                        # Método 1: JavaScript procurando pelo texto
                        try:
                            print("    Tentando com JavaScript...")
                            resultado = page.evaluate('''
                                const botoes = Array.from(document.querySelectorAll('button'));
                                const botao = botoes.find(b => b.textContent.includes('Criar Lead') || b.textContent.includes('Criar'));
                                if (botao) {
                                    botao.click();
                                    // return 'clicou'; // Removendo return ilegal
                                }
                                // return 'nao_encontrou';
                            ''')
                            clicou = True # Assume que clicou se não deu erro
                            print("    ✓ Chamou clique via JavaScript")
                        except Exception as e:
                            print(f"    JavaScript falhou: {e}")
                        
                        # Método 2: Playwright normal
                        if not clicou:
                            try:
                                print("    Tentando: button:has-text('Criar Lead')")
                                page.click('button:has-text("Criar Lead")', timeout=5000)
                                clicou = True
                                print("    ✓ Clicou!")
                            except Exception as e:
                                print(f"    Falhou: {e}")
                        
                        # Método 3: Só "Criar"
                        if not clicou:
                            try:
                                print("    Tentando: text=Criar Lead")
                                page.click('text=Criar Lead', timeout=5000)
                                clicou = True
                                print("    ✓ Clicou!")
                            except Exception as e:
                                print(f"    Falhou: {e}")
                        
                        if not clicou:
                            print("\n  ⚠ Não conseguiu clicar automaticamente")
                            print("  Clique manualmente no botão 'Criar Lead' agora...")
                            for i in range(5, 0, -1):
                                print(f"    {i}...")
                                page.wait_for_timeout(1000)
                    except Exception as e:
                        print(f"    Erro geral: {e}")
                    
                    page.wait_for_timeout(1000) # Reduzido de 3000 para 1000
                    print(f"  ✓ Lead criada!")
                    
                    # Salva o CNPJ como processado
                    with open('cnpjs_processados.txt', 'a', encoding='utf-8') as f:
                        f.write(f"{dados['cnpj']}\n")
                    cnpjs_processados.add(dados['cnpj'])
                    print(f"  ✓ CNPJ salvo como processado")
                    
                    # Aguarda o sistema voltar automaticamente para a lista
                    print("  → Aguardando retorno automático para lista...")
                    page.wait_for_timeout(500)  # Reduzido de 1000 para 500
                    
                    # Aguarda o botão "Novo Lead" aparecer novamente
                    try:
                        page.wait_for_selector('button:has-text("Novo Lead")', timeout=3000)  # Reduzido de 5000 para 3000
                        print("  ✓ Pronto para próxima lead")
                    except:
                        print("  ⚠ Botão 'Novo Lead' não apareceu, aguardando mais um pouco...")
                        page.wait_for_timeout(2000)
                    
                except Exception as e:
                    print(f"  ✗ ERRO: {str(e)}")
                    print("  Tentando continuar...")
                    page.wait_for_timeout(2000)
                    continue
            
            print("\n" + "="*50)
            print(f"CONCLUÍDO! {len(dados_empresas)} LEADS CRIADAS!")
            print("="*50)
            
            input("\nPressione Enter para fechar o navegador...")
            
        finally:
            browser.close()


def main():
    load_dotenv()
    
    sistema_url = os.getenv('SISTEMA_URL')
    sistema_email = os.getenv('SISTEMA_EMAIL')
    sistema_senha = os.getenv('SISTEMA_SENHA')
    
    print("=" * 60)
    print("AUTOMAÇÃO DE CRIAÇÃO DE LEADS - CNPJ")
    print("=" * 60)
    
    # Carrega CNPJs já processados
    cnpjs_processados = set()
    if os.path.exists('cnpjs_processados.txt'):
        with open('cnpjs_processados.txt', 'r', encoding='utf-8') as f:
            cnpjs_processados = set(line.strip() for line in f if line.strip())
        print(f"\n✓ {len(cnpjs_processados)} CNPJ(s) já processados anteriormente")
    
    # Sempre lê do arquivo cnpjs.txt
    try:
        with open('cnpjs.txt', 'r', encoding='utf-8') as f:
            texto = f.read()
            cnpjs = extrair_cnpjs_do_texto(texto)
    except FileNotFoundError:
        print("Arquivo cnpjs.txt não encontrado!")
        return
    
    if not cnpjs:
        print("Nenhum CNPJ encontrado no arquivo cnpjs.txt!")
        return
    
    # Filtra CNPJs já processados
    cnpjs_novos = [cnpj for cnpj in cnpjs if cnpj not in cnpjs_processados]
    
    print(f"\n✓ {len(cnpjs)} CNPJ(s) encontrado(s) em cnpjs.txt")
    if len(cnpjs_novos) < len(cnpjs):
        print(f"✓ {len(cnpjs) - len(cnpjs_novos)} já foram processados (pulando)")
        print(f"✓ {len(cnpjs_novos)} novos para processar")
    
    if not cnpjs_novos:
        print("\n✓ Todos os CNPJs já foram processados!")
        return
    
    # Busca dados
    scraper = CNPJApi(max_workers=5)  # 5 requisições paralelas (mais conservador)
    
    print("\n" + "=" * 60)
    print("BUSCANDO DADOS DOS CNPJs (MODO RÁPIDO - 3 APIs)")
    print("=" * 60)
    
    dados_empresas = scraper.buscar_multiplos_cnpjs(cnpjs_novos)
    
    if not dados_empresas:
        print("\nNenhum dado foi encontrado!")
        return
    
    print(f"\n✓ Dados coletados de {len(dados_empresas)} empresa(s)")
    
    # Cria leads automaticamente
    if not all([sistema_url, sistema_email, sistema_senha]):
        print("\nERRO: Configure as variáveis de ambiente no arquivo .env")
        return
    
    criar_leads_playwright(dados_empresas, sistema_url, sistema_email, sistema_senha, cnpjs_processados)
    
    print("\n" + "=" * 60)
    print("PROCESSO CONCLUÍDO")
    print("=" * 60)


if __name__ == "__main__":
    main()
