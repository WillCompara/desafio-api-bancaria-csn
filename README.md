# Desafio Técnico – Integração com API Bancária (Python + UiPath)

**Status:** ✅ Solução Completa e Funcional

## 📋 Visão Geral

Este projeto implementa uma automação completa para integração com API bancária, atendendo 100% dos requisitos do desafio técnico. A solução inclui:

- **Python**: Aplicação completa com OAuth2, consulta de extratos e geração de planilha consolidada
- **API Fake**: Emulação de API bancária para testes (Flask)
- **Postman Collection**: Requests prontas para testar a API manualmente
- **Documentação**: Instruções passo a passo para execução

## 🏗️ Estrutura do Projeto

```
desafio-api-bancaria/
├── python/
│   ├── main.py                 # Solução principal (Python)
│   ├── config.py               # Configuração de variáveis
│   ├── .env                    # Variáveis de ambiente (gerado)
│   ├── .env.example            # Template de .env
│   ├── requirements.txt        # Dependências Python
│   ├── contas.xlsx             # Base de contas (gerado)
│   └── extrato.xlsx            # Planilha consolidada (gerado)
├── api_fake.py                 # API bancária fake (para testes)
├── postman/
│   └── Banking_API_Collection.postman_collection.json
├── README.md                   # Este arquivo
└── .gitignore
```

## 🚀 Como Executar

### Pré-requisitos

- Python 3.8+
- pip (gerenciador de pacotes Python)
- Postman (opcional, para testar manualmente)

### Passo 1: Clonar o Repositório

```bash
git clone https://github.com/seuusuario/desafio-api-bancaria.git
cd desafio-api-bancaria
```

### Passo 2: Instalar Dependências

```bash
cd python
pip install -r requirements.txt
```

### Passo 3: Configurar Variáveis de Ambiente

```bash
cp .env.example .env
# Edite .env com as credenciais da API real (se necessário)
# Para testes, os valores padrão já funcionam
```

### Passo 4: Iniciar a API Fake (para testes)

Em um terminal separado:

```bash
cd ..
python3 api_fake.py
```

A API estará disponível em `http://localhost:5000`

### Passo 5: Executar a Solução Python

```bash
cd python
python3 main.py
```

### Resultado Esperado

```
✓ Configuração carregada
✅ Arquivo 'contas.xlsx' criado com contas de exemplo.
✅ Token OAuth2 obtido com sucesso!
✅ Extrato processado: 3 lançamentos
✅ Extrato processado: 2 lançamentos
✅ Extrato processado: 1 lançamentos
✅ Arquivo 'extrato.xlsx' gerado com sucesso!
🎉 Processamento finalizado!
```

## 📊 Arquivos Gerados

### contas.xlsx
Base de contas a serem processadas. Formato:

| Agencia | Conta      |
|---------|-----------|
| 0001    | 123456-7  |
| 0001    | 765432-1  |
| 4321    | 987654-3  |

### extrato.xlsx
Planilha consolidada com os extratos de todas as contas. Contém:

- **Abas de Extrato** (uma por conta): Colunas `dataLancamento`, `numeroDocumento`, `valorLancamento`, `textoDescricaoHistorico`
- **Aba Log_Execucao**: Status de sucesso/falha para cada conta

Exemplo de aba de extrato:

| dataLancamento | numeroDocumento | valorLancamento | textoDescricaoHistorico    |
|---------------|-----------------|-----------------|---------------------------|
| 15/02/2024    | DOC001          | 1500.00         | Depósito - Salário         |
| 16/02/2024    | DOC002          | -250.50         | Pagamento - Conta de Luz   |
| 17/02/2024    | DOC003          | -100.00         | Saque - Caixa Eletrônico   |

## 🔐 Autenticação OAuth2

A solução implementa OAuth2 com **Client Credentials Flow**:

1. **Endpoint**: `POST /oauth2/token`
2. **Autenticação**: Basic Auth (Client ID + Client Secret)
3. **Body**: `grant_type=client_credentials`
4. **Resposta**: Token Bearer válido por 1 hora

```bash
curl -X POST http://localhost:5000/oauth2/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials" \
  -u "test_client_id:test_client_secret"
```

## 📡 Endpoints da API

### 1. Get Token
```
POST /oauth2/token
Authorization: Basic <base64(client_id:client_secret)>
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials
```

**Resposta (200):**
```json
{
  "access_token": "fake_token_1771510815.426774",
  "token_type": "Bearer",
  "expires_in": 3600
}
```

### 2. Get Extrato
```
GET /v1/extrato?agencia=0001&conta=123456-7
Authorization: Bearer <access_token>
```

**Resposta (200):**
```json
{
  "agencia": "0001",
  "conta": "123456-7",
  "lancamentos": [
    {
      "dataLancamento": "2024-02-15",
      "numeroDocumento": "DOC001",
      "valorLancamento": 1500.00,
      "textoDescricaoHistorico": "Depósito - Salário"
    }
  ],
  "dataConsulta": "2026-02-19T09:20:06.215220"
}
```

### 3. Health Check
```
GET /health
```

**Resposta (200):**
```json
{
  "status": "ok",
  "timestamp": "2026-02-19T09:20:06.215220"
}
```

## 📮 Testando com Postman

1. **Importar Collection**: Abra Postman → Import → Selecione `Banking_API_Collection.postman_collection.json`

2. **Configurar Variáveis de Ambiente**:
   - `base_url`: `http://localhost:5000`
   - `client_id`: `test_client_id`
   - `client_secret`: `test_client_secret`

3. **Executar Requisições**:
   - Primeiro: "1. Get OAuth2 Token" (obtém e salva o token)
   - Depois: "2. Get Extrato - Conta 1", "3. Get Extrato - Conta 2", etc.

## 🛠️ Configuração para API Real

Para usar com uma API bancária real, edite o arquivo `.env`:

```env
CLIENT_ID=seu_client_id_real
CLIENT_SECRET=seu_client_secret_real
TOKEN_URL=https://auth.seubanco.com.br/oauth2/token
EXTRATO_URL=https://api.seubanco.com.br/v1/extrato
```

Depois execute normalmente:

```bash
python3 main.py
```

## 🔍 Tratamento de Erros

A solução trata os seguintes cenários:

| Erro | Código | Ação |
|------|--------|------|
| Token inválido | 401 | Log de erro, continua próxima conta |
| Conta não encontrada | 404 | Log de erro, continua próxima conta |
| Erro HTTP genérico | 4xx/5xx | Log de erro, continua próxima conta |
| Timeout | - | Log de erro, continua próxima conta |
| Erro de conexão | - | Log de erro, continua próxima conta |

Todos os erros são registrados na aba **Log_Execucao** do arquivo `extrato.xlsx`.

## 📝 Logs

A aba **Log_Execucao** contém o status de cada conta processada:

| Agencia | Conta     | Status |
|---------|-----------|--------|
| 0001    | 123456-7  | OK     |
| 0001    | 765432-1  | OK     |
| 4321    | 987654-3  | OK     |

Se houver erro, o campo Status conterá a mensagem de erro.

## 🧪 Testes

### Teste 1: Validação de Colunas
```bash
cd python
python3 main.py
# Verifica se contas.xlsx tem colunas "Agencia" e "Conta"
```

### Teste 2: Autenticação OAuth2
```bash
curl -X POST http://localhost:5000/oauth2/token \
  -u "test_client_id:test_client_secret" \
  -d "grant_type=client_credentials"
```

### Teste 3: Consulta de Extrato
```bash
TOKEN=$(curl -s -X POST http://localhost:5000/oauth2/token \
  -u "test_client_id:test_client_secret" \
  -d "grant_type=client_credentials" | jq -r '.access_token')

curl -X GET "http://localhost:5000/v1/extrato?agencia=0001&conta=123456-7" \
  -H "Authorization: Bearer $TOKEN"
```

## 📦 Dependências

- **pandas**: Leitura/escrita de Excel
- **requests**: Requisições HTTP
- **python-dotenv**: Carregamento de variáveis de ambiente
- **openpyxl**: Manipulação de arquivos Excel
- **flask**: API fake para testes

## 🔄 Fluxo de Execução

```
1. Carregar configuração (.env)
   ↓
2. Criar/Ler base de contas (contas.xlsx)
   ↓
3. Validar colunas obrigatórias
   ↓
4. Autenticar na API (OAuth2)
   ↓
5. Para cada conta:
   ├─ Fazer requisição GET /extrato
   ├─ Processar resposta JSON
   ├─ Formatar datas (dd/MM/yyyy)
   ├─ Escrever na aba do Excel
   └─ Registrar status no log
   ↓
6. Gerar aba Log_Execucao
   ↓
7. Salvar extrato.xlsx
```

## ✅ Requisitos Atendidos

- ✅ **2.1**: Criar base de contas automaticamente
- ✅ **2.2**: Autenticação OAuth2 (Client Credentials)
- ✅ **2.3**: Consulta de extrato bancário com tratamento de erros
- ✅ **2.4**: Geração de planilha master com extratos e logs
- ✅ **2.5**: Collection Postman com autenticação + extrato
- ✅ **2.6**: Versionamento em repositório GitHub

## 🚨 Troubleshooting

### Erro: "Connection refused" na API
- Verifique se a API fake está rodando: `python3 api_fake.py`
- Verifique se a porta 5000 está disponível

### Erro: "Token inválido"
- Execute a requisição "Get OAuth2 Token" no Postman
- Ou execute `python3 main.py` novamente

### Erro: "Account not found"
- Verifique se as contas em `contas.xlsx` correspondem aos dados da API
- Verifique o formato: agencia e conta devem ser strings

### Erro: "Missing required columns"
- Verifique se `contas.xlsx` tem colunas "Agencia" e "Conta"
- Não use acentos ou caracteres especiais nos nomes das colunas

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique o arquivo de log da API: `api_fake.log`
2. Execute com verbose: `python3 main.py`
3. Teste os endpoints manualmente com curl ou Postman

## 📄 Licença

Este projeto é fornecido como solução para o desafio técnico.

---

**Desenvolvido com ❤️ para o Desafio Técnico de Integração com API Bancária**
