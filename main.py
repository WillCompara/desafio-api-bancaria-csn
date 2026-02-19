import requests
import pandas as pd
import os
import sys
from datetime import datetime
from config import CLIENT_ID, CLIENT_SECRET, TOKEN_URL, EXTRATO_URL, REQUEST_TIMEOUT, CONTAS_FILE, EXTRATO_FILE

# ==================== FASE 1 ====================
print("\n" + "="*70)
print("FASE 1: Criação da base de contas")
print("="*70)

if not os.path.exists(CONTAS_FILE):
    df_contas = pd.DataFrame({
        "Agencia": ["0001", "0001", "4321"],
        "Conta": ["123456-7", "765432-1", "987654-3"]
    })
    df_contas.to_excel(CONTAS_FILE, index=False)
    print(f"✅ Arquivo '{CONTAS_FILE}' criado.")
else:
    print(f"✓ Arquivo '{CONTAS_FILE}' já existe.")

df_contas = pd.read_excel(CONTAS_FILE)
print(f"✓ Lidas {len(df_contas)} contas do arquivo:")
print(df_contas.to_string(index=False))

if not all(col in df_contas.columns for col in ["Agencia", "Conta"]):
    print("❌ ERRO: Planilha deve conter colunas 'Agencia' e 'Conta'.")
    sys.exit(1)

print("✓ Validação de colunas: OK")

# ==================== FASE 2 ====================
print("\n" + "="*70)
print("FASE 2: Autenticação OAuth2 (Client Credentials)")
print("="*70)

def obter_token():
    try:
        print(f"Conectando a: {TOKEN_URL}")
        print(f"Client ID: {CLIENT_ID}")
        
        data = {"grant_type": "client_credentials"}
        resp = requests.post(
            TOKEN_URL,
            auth=(CLIENT_ID, CLIENT_SECRET),
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=REQUEST_TIMEOUT
        )
        
        print(f"Status Code: {resp.status_code}")
        resp.raise_for_status()
        
        token_response = resp.json()
        token = token_response.get("access_token")
        
        if not token:
            raise ValueError("Token não encontrado na resposta")
        
        return token
    
    except requests.exceptions.ConnectionError as e:
        print(f"❌ ERRO de conexão: Verifique se a API está rodando em {TOKEN_URL}")
        raise
    except requests.exceptions.Timeout as e:
        print(f"❌ ERRO de timeout: A requisição demorou mais de {REQUEST_TIMEOUT}s")
        raise
    except Exception as e:
        print(f"❌ ERRO na autenticação: {e}")
        raise

try:
    token = obter_token()
    print(f"✅ Token OAuth2 obtido com sucesso!")
    print(f"   Token (primeiros 50 chars): {token[:50]}...")
except Exception as e:
    print(f"❌ Falha na autenticação. Encerrando.")
    sys.exit(1)

# ==================== FASE 3 ====================
print("\n" + "="*70)
print("FASE 3: Consulta de extratos e geração da planilha master")
print("="*70)

with pd.ExcelWriter(EXTRATO_FILE, engine="openpyxl") as writer:
    logs = []
    total_lancamentos = 0

    for idx, row in df_contas.iterrows():
        agencia = str(row["Agencia"]).strip()
        conta = str(row["Conta"]).strip()
        sheet_name = f"{agencia}-{conta}"

        print(f"\n[{idx+1}/{len(df_contas)}] Processando: {sheet_name}")

        try:
            headers = {"Authorization": f"Bearer {token}"}
            params = {"agencia": agencia, "conta": conta}

            print(f"  GET {EXTRATO_URL}")
            print(f"  Parâmetros: agencia={agencia}, conta={conta}")

            resp = requests.get(
                EXTRATO_URL,
                headers=headers,
                params=params,
                timeout=REQUEST_TIMEOUT
            )

            print(f"  Status Code: {resp.status_code}")

            resp.raise_for_status()

            data_json = resp.json()

            lancamentos = data_json.get("lancamentos") or \
                         data_json.get("data", {}).get("lancamentos") or \
                         data_json.get("transacoes", [])

            if not lancamentos:
                raise ValueError("Nenhum lançamento encontrado na resposta.")

            df_lanc = pd.DataFrame(lancamentos)

            df_lanc = df_lanc.rename(columns={
                "dataLancamento": "dataLancamento",
                "numeroDocumento": "numeroDocumento",
                "valorLancamento": "valorLancamento",
                "textoDescricaoHistorico": "textoDescricaoHistorico"
            })

            if "dataLancamento" in df_lanc.columns:
                df_lanc["dataLancamento"] = pd.to_datetime(
                    df_lanc["dataLancamento"], errors="coerce"
                ).dt.strftime("%d/%m/%Y")

            df_lanc = df_lanc[["dataLancamento", "numeroDocumento", "valorLancamento", "textoDescricaoHistorico"]]

            df_lanc.to_excel(writer, sheet_name=sheet_name, index=False)
            
            logs.append({
                "Agencia": agencia,
                "Conta": conta,
                "Status": "OK"
            })

            total_lancamentos += len(df_lanc)
            print(f"  ✅ Extrato processado: {len(df_lanc)} lançamentos")

        except requests.exceptions.HTTPError as e:
            erro_msg = f"HTTP {resp.status_code}: {resp.text[:200]}"
            logs.append({
                "Agencia": agencia,
                "Conta": conta,
                "Status": f"FALHA: {erro_msg}"
            })
            print(f"  ❌ Erro HTTP: {erro_msg}")

        except Exception as e:
            erro_msg = str(e)[:500]
            logs.append({
                "Agencia": agencia,
                "Conta": conta,
                "Status": f"FALHA: {erro_msg}"
            })
            print(f"  ❌ Erro: {erro_msg}")

    print(f"\nGerando aba de logs...")
    pd.DataFrame(logs).to_excel(writer, sheet_name="Log_Execucao", index=False)

print("\n" + "="*70)
print("RESUMO DA EXECUÇÃO")
print("="*70)
print(f"✅ Total de contas processadas: {len(df_contas)}")
print(f"✅ Total de lançamentos extraídos: {total_lancamentos}")
print(f"✅ Arquivo '{EXTRATO_FILE}' gerado com sucesso!")
print(f"   - Abas de extrato: {len(df_contas)}")
print(f"   - Aba de log: Log_Execucao")
print("\n🎉 Processamento finalizado!")
print("="*70 + "\n")
