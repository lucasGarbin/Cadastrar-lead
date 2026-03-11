@echo off
echo ========================================
echo INSTALACAO AUTOMATICA - AUTOMACAO LEADS
echo ========================================
echo.

echo [1/4] Verificando Python...
python --version
if errorlevel 1 (
    echo ERRO: Python nao encontrado!
    echo Baixe em: https://www.python.org/downloads/
    pause
    exit
)
echo OK!
echo.

echo [2/4] Instalando dependencias Python...
pip install selenium==4.18.1 webdriver-manager==4.0.1 requests==2.31.0 beautifulsoup4==4.12.3 python-dotenv==1.0.1 playwright
if errorlevel 1 (
    echo ERRO ao instalar dependencias!
    pause
    exit
)
echo OK!
echo.

echo [3/4] Instalando navegador Playwright...
playwright install chromium
if errorlevel 1 (
    echo ERRO ao instalar Playwright!
    pause
    exit
)
echo OK!
echo.

echo [4/4] Criando arquivo de configuracao...
if not exist .env (
    copy .env.example .env
    echo Arquivo .env criado!
    echo IMPORTANTE: Edite o arquivo .env com suas credenciais!
) else (
    echo Arquivo .env ja existe.
)
echo.

echo ========================================
echo INSTALACAO CONCLUIDA!
echo ========================================
echo.
echo Proximos passos:
echo 1. Edite o arquivo .env com suas credenciais
echo 2. Adicione CNPJs no arquivo cnpjs.txt
echo 3. Execute: python main_playwright.py
echo.
pause
