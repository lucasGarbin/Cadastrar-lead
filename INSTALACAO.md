# Guia de Instalação - Automação de Leads

## Pré-requisitos

1. **Python 3.8 ou superior**
   - Download: https://www.python.org/downloads/
   - Durante instalação, marque "Add Python to PATH"

2. **Navegador**:
   - Google Chrome

## Passo a Passo

### 1. Instalar Python
```bash
# Verifique se Python está instalado
python --version
```

### 2. Instalar dependências
```bash
# Instale todas as bibliotecas necessárias
pip install selenium==4.18.1
pip install webdriver-manager==4.0.1
pip install requests==2.31.0
pip install beautifulsoup4==4.12.3
pip install python-dotenv==1.0.1
pip install playwright
```

OU instale tudo de uma vez:
```bash
pip install -r requirements.txt
```

### 3. Instalar Playwright (para navegador)
```bash
# Instala os navegadores do Playwright
playwright install chromium
```

### 4. Configurar variáveis de ambiente

Copie o arquivo `.env.example` para `.env`:
```bash
copy .env.example .env
```

Edite o arquivo `.env` com suas credenciais:
```
SISTEMA_URL=https://syslicit.com.br/admin/leads
SISTEMA_EMAIL=seu-email@empresa.com
SISTEMA_SENHA=sua-senha
USUARIO_PADRAO=Seu Nome - Leads
```

### 5. Preparar arquivo de CNPJs

Crie ou edite o arquivo `cnpjs.txt` com os CNPJs (um por linha):
```
12.345.678/0001-90
98.765.432/0001-10
```

### 6. Executar o programa

```bash
# Versão com Playwright (recomendada)
python main_playwright.py
```

## Comandos Resumidos (Copie e Cole)

```bash
# 1. Instalar todas as dependências
pip install selenium==4.18.1 webdriver-manager==4.0.1 requests==2.31.0 beautifulsoup4==4.12.3 python-dotenv==1.0.1 playwright

# 2. Instalar navegador Playwright
playwright install chromium

# 3. Copiar arquivo de configuração
copy .env.example .env

# 4. Executar programa
python main_playwright.py
```

## Solução de Problemas

### Erro: "pip não é reconhecido"
```bash
# Use python -m pip
python -m pip install -r requirements.txt
```

### Erro: "playwright não encontrado"
```bash
# Reinstale playwright
pip uninstall playwright
pip install playwright
playwright install chromium
```

### Erro: "ModuleNotFoundError"
```bash
# Reinstale todas as dependências
pip install --upgrade -r requirements.txt
```

## Estrutura de Arquivos Necessários

```
lead/
├── main_playwright.py          # Programa principal
├── cnpj_api_fast.py           # API de busca de CNPJs
├── lead_automation.py         # Automação do navegador
├── requirements.txt           # Lista de dependências
├── .env                       # Configurações (criar)
├── .env.example              # Exemplo de configuração
├── cnpjs.txt                 # CNPJs para processar
└── cnpjs_processados.txt     # CNPJs já processados (criado automaticamente)
```

## Notas Importantes

- O programa busca dados em 4 APIs públicas diferentes
- Se não encontrar telefone nas APIs, busca no Google automaticamente
- CNPJs já processados são salvos para não duplicar
- O programa faz pausas entre requisições para não ser bloqueado
- Busca paralela: processa 5 CNPJs ao mesmo tempo
