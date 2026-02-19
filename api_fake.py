"""
API Bancária Fake - Emulação para testes
Implementa OAuth2 (Client Credentials) e endpoints de extrato
"""

from flask import Flask, request, jsonify
from datetime import datetime, timedelta
import base64

app = Flask(__name__)

# Configurações
VALID_CLIENT_ID = "test_client_id"
VALID_CLIENT_SECRET = "test_client_secret"
TOKEN_EXPIRY = 3600

# Dados fake de contas
FAKE_ACCOUNTS = {
    ("0001", "123456-7"): [
        {
            "dataLancamento": "2024-02-15",
            "numeroDocumento": "DOC001",
            "valorLancamento": 1500.00,
            "textoDescricaoHistorico": "Depósito - Salário"
        },
        {
            "dataLancamento": "2024-02-16",
            "numeroDocumento": "DOC002",
            "valorLancamento": -250.50,
            "textoDescricaoHistorico": "Pagamento - Conta de Luz"
        },
        {
            "dataLancamento": "2024-02-17",
            "numeroDocumento": "DOC003",
            "valorLancamento": -100.00,
            "textoDescricaoHistorico": "Saque - Caixa Eletrônico"
        }
    ],
    ("0001", "765432-1"): [
        {
            "dataLancamento": "2024-02-14",
            "numeroDocumento": "DOC004",
            "valorLancamento": 3000.00,
            "textoDescricaoHistorico": "Depósito - Freelance"
        },
        {
            "dataLancamento": "2024-02-15",
            "numeroDocumento": "DOC005",
            "valorLancamento": -500.00,
            "textoDescricaoHistorico": "Transferência - Pagamento Fornecedor"
        }
    ],
    ("4321", "987654-3"): [
        {
            "dataLancamento": "2024-02-13",
            "numeroDocumento": "DOC006",
            "valorLancamento": 5000.00,
            "textoDescricaoHistorico": "Depósito - Investimento"
        }
    ]
}

# Aliases para pandas (converte "0001" para 1)
FAKE_ACCOUNTS[("1", "123456-7")] = FAKE_ACCOUNTS[("0001", "123456-7")]
FAKE_ACCOUNTS[("1", "765432-1")] = FAKE_ACCOUNTS[("0001", "765432-1")]

# Store de tokens
tokens_store = {}


@app.route('/oauth2/token', methods=['POST'])
def get_token():
    """OAuth2 - Client Credentials Flow"""
    try:
        auth_header = request.headers.get('Authorization', '')
        
        if not auth_header.startswith('Basic '):
            return jsonify({"error": "invalid_request"}), 400
        
        try:
            encoded = auth_header.replace('Basic ', '')
            decoded = base64.b64decode(encoded).decode('utf-8')
            client_id, client_secret = decoded.split(':', 1)
        except:
            return jsonify({"error": "invalid_request"}), 400
        
        if client_id != VALID_CLIENT_ID or client_secret != VALID_CLIENT_SECRET:
            return jsonify({"error": "invalid_client"}), 401
        
        grant_type = request.form.get('grant_type')
        if grant_type != 'client_credentials':
            return jsonify({"error": "unsupported_grant_type"}), 400
        
        token = f"fake_token_{datetime.now().timestamp()}"
        tokens_store[token] = {
            "client_id": client_id,
            "expires_at": datetime.now() + timedelta(seconds=TOKEN_EXPIRY)
        }
        
        return jsonify({
            "access_token": token,
            "token_type": "Bearer",
            "expires_in": TOKEN_EXPIRY
        }), 200
    
    except Exception as e:
        return jsonify({"error": "server_error"}), 500


@app.route('/v1/extrato', methods=['GET'])
def get_extrato():
    """Extrato Bancário"""
    try:
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return jsonify({"error": "unauthorized"}), 401
        
        token = auth_header.replace('Bearer ', '')
        
        if token not in tokens_store:
            return jsonify({"error": "unauthorized"}), 401
        
        agencia = request.args.get('agencia', '').strip()
        conta = request.args.get('conta', '').strip()
        
        if not agencia or not conta:
            return jsonify({"error": "bad_request"}), 400
        
        account_key = (agencia, conta)
        if account_key not in FAKE_ACCOUNTS:
            try:
                agencia_int = str(int(agencia))
                account_key = (agencia_int, conta)
            except:
                pass
        
        if account_key not in FAKE_ACCOUNTS:
            return jsonify({"error": "not_found"}), 404
        
        lancamentos = FAKE_ACCOUNTS.get(account_key, [])
        
        return jsonify({
            "agencia": str(agencia),
            "conta": str(conta),
            "lancamentos": lancamentos,
            "dataConsulta": datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        return jsonify({"error": "server_error"}), 500


@app.route('/health', methods=['GET'])
def health_check():
    """Health check"""
    return jsonify({"status": "ok"}), 200


if __name__ == '__main__':
    print("🚀 API rodando em http://localhost:5000")
    app.run(debug=False, port=5000, use_reloader=False)
