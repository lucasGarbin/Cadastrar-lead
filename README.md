# Automação de Criação de Leads - CNPJ

Automação para buscar dados de empresas pelo CNPJ e criar leads automaticamente no sistema.

## 🚀 Funcionalidades

- Extrai CNPJs de texto (pode colar direto do ChatGPT)
- Busca dados da empresa no cnpj.biz automaticamente
- Preenche formulário de leads no sistema
- Cria leads automaticamente

## 📋 Pré-requisitos

- Python 3.8 ou superior
- Opera GX instalado (ou Google Chrome como fallback)

## 🔧 Instalação

1. Instale as dependências:
```bash
pip install -r requirements.txt
```

2. Configure o arquivo `.env`:
```bash
copy .env.example .env
```

3. Edite o `.env` com suas credenciais:
```
SISTEMA_URL=https://seu-sistema.com/leads
SISTEMA_EMAIL=seu-email@empresa.com
SISTEMA_SENHA=sua-senha
USUARIO_PADRAO=Lucas Garbin - Leads
```

## 💻 Como Usar

### Opção 1: Colar CNPJs direto

```bash
python main.py
```

Escolha opção 1 e cole os CNPJs (pode vir direto do ChatGPT).

### Opção 2: Usar arquivo

Crie um arquivo `cnpjs.txt` com os CNPJs (um por linha):
```
12.345.678/0001-90
98.765.432/0001-10
```

Execute:
```bash
python main.py
```

Escolha opção 2.

## ⚙️ Personalização

O script precisa ser ajustado para o seu sistema específico:

1. Abra `lead_automation.py`
2. Ajuste os seletores CSS/XPath no método `criar_lead()` conforme os campos do seu formulário
3. Ajuste o método `fazer_login()` se necessário

## 📝 Notas

- O script faz pausas entre requisições para não sobrecarregar os sites
- Você pode revisar os dados antes de criar as leads
- Os dados são salvos em `dados_empresas.txt` para backup

## ⚠️ Importante

- Use com responsabilidade
- Respeite os termos de uso dos sites
- Teste primeiro com poucos CNPJs
