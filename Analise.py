
import requests
import pandas as pd
base_url = "https://laboratoriodefinancas.com/api/v2"
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzc2NTEyNTU3LCJpYXQiOjE3NzM5MjA1NTcsImp0aSI6IjFkM2QxMDA0YTI4ZDRjMzk5N2ZhM2Q2ZTg3OTZhNjhlIiwidXNlcl9pZCI6Ijk3In0.M83oF3cJTJHKAk36o8hVl72eIzopngrBieqXDqOqgTc"
resp = requests.get(
    f"{base_url}/bolsa/planilhao",
    headers={"Authorization": f"Bearer {token}"},
    params={"database": "2021-04-01"},
)
dados = resp.json()
df = pd.DataFrame(dados)
df2 = df[["ticker", "roic", "earning_yield"]].copy()
df2['rank_roic'] = df2['roic'].rank(ascending=False)
df2['rank_earning_yield'] = df2['earning_yield'].rank(ascending=False)
df2["rank_final"] = (df2['rank_roic'] + df2['rank_earning_yield']) / 2
df2.sort_values("rank_final", ascending=False)['ticker'][:20]

# API para pegar os preços das ações
base_url = "https://laboratoriodefinancas.com/api/v2"
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzc2NTEyNTU3LCJpYXQiOjE3NzM5MjA1NTcsImp0aSI6IjFkM2QxMDA0YTI4ZDRjMzk5N2ZhM2Q2ZTg3OTZhNjhlIiwidXNlcl9pZCI6Ijk3In0.M83oF3cJTJHKAk36o8hVl72eIzopngrBieqXDqOqgTc"
params = {"ticker": "BBSE3", "data_ini": "2001-01-01", "data_fim": "2026-03-26" }
resp = requests.get(
    f"{base_url}/proco/corrigido",
    headers={"Authorization": f"Bearer {token}"},
    params=params,
)
dados = resp.json()
df_preco = pd.DataFrame(dados)
#preço final
filtro1 = df_preco["data"]=="2026-03-23"
preco_final = df_preco.loc[filtro1, 'fechamento'].iloc[0]
preco_final = float(preco_final)
# Filtro inicial
filtro2 = df_preco["data"]=="2021-03-21"
precos_inicial = df_preco.loc[filtro2, 'fechamento'].iloc[0]
precos_inicial = float(precos_inicial)
preco_final/precos_inicial - 1

#% anos
#preco final
filtro1 = df_preco["data"]=="2021-03-23"
preco_final = df_preco.loc[filtro1, 'fechamento'].iloc[0]
preco_final = float(preco_final)
#preco inicial
filtro2 = df_preco["data"]=="2021-03-22"
preco_inicial = df_preco.loc[filtro2, 'fechamento'].iloc[0]
preco_inicial = float(preco_inicial)
preco_final/precos_inicial - 1