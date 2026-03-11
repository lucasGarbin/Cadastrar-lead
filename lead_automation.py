from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.opera import OperaDriverManager
import time
import os


class LeadAutomation:
    """Classe para automatizar criação de leads no sistema"""
    
    def __init__(self, sistema_url, email, senha, usuario_padrao):
        self.sistema_url = sistema_url
        self.email = email
        self.senha = senha
        self.usuario_padrao = usuario_padrao
        self.driver = None
    
    def iniciar_navegador(self):
        """Inicia o navegador Chrome"""
        options = webdriver.ChromeOptions()
        
        # Configurações para funcionar bem
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--start-maximized')
        options.add_argument('--disable-gpu')
        options.add_argument('--remote-debugging-port=9222')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        print("Iniciando Chrome...")
        
        try:
            # Tenta sem especificar o service (usa o driver do PATH)
            self.driver = webdriver.Chrome(options=options)
            print("✓ Navegador Chrome iniciado")
        except Exception as e1:
            print(f"Tentativa 1 falhou: {e1}")
            try:
                # Tenta com ChromeDriverManager
                from webdriver_manager.chrome import ChromeDriverManager
                from webdriver_manager.core.os_manager import ChromeType
                
                print("Baixando ChromeDriver compatível...")
                driver_path = ChromeDriverManager(chrome_type=ChromeType.GOOGLE).install()
                print(f"Driver baixado em: {driver_path}")
                
                self.driver = webdriver.Chrome(
                    service=Service(driver_path),
                    options=options
                )
                print("✓ Navegador Chrome iniciado")
            except Exception as e2:
                print(f"Tentativa 2 falhou: {e2}")
                raise Exception(f"Não foi possível iniciar o Chrome. Erro: {e2}")
    
    def fazer_login(self):
        """Faz login no sistema"""
        try:
            print("\n" + "="*50)
            print("FAZENDO LOGIN NO SISTEMA")
            print("="*50)
            
            login_url = "https://syslicit.com.br/admin/login"
            print(f"Acessando: {login_url}")
            self.driver.get(login_url)
            time.sleep(3)
            
            print(f"URL atual: {self.driver.current_url}")
            print(f"Título da página: {self.driver.title}")
            
            wait = WebDriverWait(self.driver, 15)
            
            # Aguarda e preenche email
            print("\nProcurando campo de email...")
            email_field = wait.until(EC.presence_of_element_located((By.NAME, "email")))
            print("✓ Campo de email encontrado")
            email_field.clear()
            email_field.send_keys(self.email)
            print(f"✓ Email preenchido: {self.email}")
            time.sleep(0.5)
            
            # Preenche senha
            print("\nProcurando campo de senha...")
            senha_field = self.driver.find_element(By.NAME, "password")
            print("✓ Campo de senha encontrado")
            senha_field.clear()
            senha_field.send_keys(self.senha)
            print("✓ Senha preenchida")
            time.sleep(0.5)
            
            # Clica no botão de login
            print("\nProcurando botão de login...")
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            print("✓ Botão de login encontrado")
            login_button.click()
            print("✓ Clicou no botão de login")
            
            time.sleep(4)
            print(f"\nURL após login: {self.driver.current_url}")
            print(f"Título após login: {self.driver.title}")
            
            # Verifica se o login foi bem-sucedido
            if "login" in self.driver.current_url.lower():
                print("\n✗ ERRO: Ainda na página de login!")
                print("Verifique se email/senha estão corretos no arquivo .env")
                time.sleep(10)  # Pausa para você ver
                return False
            
            print("✓ Login realizado com sucesso!")
            
            # Navega para a página de Leads
            print("\n" + "="*50)
            print("NAVEGANDO PARA PÁGINA DE LEADS")
            print("="*50)
            leads_url = "https://syslicit.com.br/admin/leads"
            print(f"Acessando: {leads_url}")
            self.driver.get(leads_url)
            time.sleep(3)
            print(f"URL atual: {self.driver.current_url}")
            print("✓ Na página de Leads")
            
            return True
        except Exception as e:
            print(f"\n✗ ERRO ao fazer login: {str(e)}")
            print(f"URL atual: {self.driver.current_url}")
            time.sleep(10)  # Pausa para você ver o erro
            return False
    
    def ir_para_novo_lead(self):
        """Clica no botão 'Novo Lead' para abrir o formulário"""
        try:
            wait = WebDriverWait(self.driver, 10)
            
            # Clica no botão "Novo Lead" (azul no canto superior direito)
            novo_lead_btn = wait.until(EC.element_to_be_clickable(
                (By.XPATH, "//button[contains(text(), 'Novo Lead')]")
            ))
            novo_lead_btn.click()
            time.sleep(2)
            print("✓ Formulário de nova lead aberto")
            return True
        except Exception as e:
            print(f"Erro ao abrir formulário: {str(e)}")
            # Tenta ir direto pela URL
            try:
                self.driver.get(self.sistema_url)
                time.sleep(2)
                return True
            except:
                return False
    
    def criar_lead(self, dados):
        """Preenche formulário e cria a lead"""
        try:
            # Abre o formulário de nova lead
            if not self.ir_para_novo_lead():
                print("Erro ao abrir formulário")
                return False
            
            wait = WebDriverWait(self.driver, 15)
            
            print(f"\nPreenchendo dados de: {dados.get('nome', 'N/A')}")
            
            # Mapeamento dos campos com placeholders visíveis na imagem
            campos_mapeamento = [
                ('nome', 'Nome da empresa', dados.get('nome', '')),
                ('email', 'contato@empresa.com', dados.get('email', '')),
                ('telefone', '(11) 99999-9999', dados.get('telefone', '')),
                ('cnpj', '12.345.678/0001-90', dados.get('cnpj', '')),
                ('cep', '12345-678', dados.get('cep', '')),
                ('logradouro', 'Rua das Flores', dados.get('logradouro', '')),
                ('bairro', 'Centro', dados.get('bairro', '')),
                ('cidade', 'São Paulo', dados.get('cidade', '')),
                ('uf', 'SP', dados.get('uf', '')),
                ('complemento', 'Apt 123, Bloco A, etc.', dados.get('complemento', ''))
            ]
            
            # Preenche cada campo
            for campo_id, placeholder, valor in campos_mapeamento:
                if valor:
                    try:
                        # Tenta encontrar por placeholder
                        element = wait.until(EC.presence_of_element_located(
                            (By.XPATH, f"//input[@placeholder='{placeholder}']")
                        ))
                        element.clear()
                        element.send_keys(valor)
                        print(f"  ✓ {campo_id}: {valor}")
                        time.sleep(0.3)
                    except:
                        try:
                            # Tenta por name
                            element = self.driver.find_element(By.NAME, campo_id)
                            element.clear()
                            element.send_keys(valor)
                            print(f"  ✓ {campo_id}: {valor}")
                            time.sleep(0.3)
                        except:
                            print(f"  ⚠ Campo '{campo_id}' não encontrado")
            
            # Seleciona usuário no dropdown "Criado Por"
            if self.usuario_padrao:
                try:
                    print(f"\n  Selecionando usuário: {self.usuario_padrao}")
                    # Clica no dropdown
                    dropdown = wait.until(EC.element_to_be_clickable(
                        (By.XPATH, "//div[contains(text(), 'Selecione um usuário')]")
                    ))
                    dropdown.click()
                    time.sleep(0.5)
                    
                    # Seleciona a opção "Lucas Garbin - Leads"
                    opcao = wait.until(EC.element_to_be_clickable(
                        (By.XPATH, "//div[contains(text(), 'Lucas Garbin - Leads')]")
                    ))
                    opcao.click()
                    print(f"  ✓ Usuário selecionado")
                    time.sleep(0.5)
                except Exception as e:
                    print(f"  ⚠ Não foi possível selecionar usuário: {str(e)}")
            
            # Clica no botão criar/salvar
            try:
                # Procura pelo botão "Criar Lead" (azul na imagem)
                criar_button = wait.until(EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(text(), 'Criar Lead')]")
                ))
                criar_button.click()
                time.sleep(3)
                print(f"\n✓ Lead criada com sucesso: {dados.get('nome')}\n")
                return True
            except:
                try:
                    # Fallback: tenta outros textos
                    criar_button = wait.until(EC.element_to_be_clickable(
                        (By.XPATH, "//button[contains(text(), 'Criar') or contains(text(), 'Salvar')]")
                    ))
                    criar_button.click()
                    time.sleep(3)
                    print(f"\n✓ Lead criada com sucesso: {dados.get('nome')}\n")
                    return True
                except:
                    print(f"\n⚠ Botão 'Criar Lead' não encontrado. Verifique manualmente.")
                    time.sleep(5)  # Pausa para você ver o formulário preenchido
                    return False
            
        except Exception as e:
            print(f"\n✗ Erro ao criar lead: {str(e)}\n")
            return False
    
    def fechar(self):
        """Fecha o navegador"""
        if self.driver:
            self.driver.quit()
            print("✓ Navegador fechado")
