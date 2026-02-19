import os
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("CLIENT_ID", "test_client_id")
CLIENT_SECRET = os.getenv("CLIENT_SECRET", "test_client_secret")
TOKEN_URL = os.getenv("TOKEN_URL", "http://localhost:5000/oauth2/token")
EXTRATO_URL = os.getenv("EXTRATO_URL", "http://localhost:5000/v1/extrato")
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))
CONTAS_FILE = os.getenv("CONTAS_FILE", "contas.xlsx")
EXTRATO_FILE = os.getenv("EXTRATO_FILE", "extrato.xlsx")
