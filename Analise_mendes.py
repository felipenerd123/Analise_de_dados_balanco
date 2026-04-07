import requests
import pandas as pd
import yfinance as yf

url = "https://laboratoriodefinancas.com/api/v2"
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzc2NTEzMTk1LCJpYXQiOjE3NzM5MjExOTUsImp0aSI6ImU2ZGFhM2U5ZGEzMzQzNzJiMzAwMTNmNzNkMTVkNzczIiwidXNlcl9pZCI6IjExMCJ9.aNw1HPkLXRviOgrZmrX7eCp6ZSBv0M-gLcQ6XT3nz2c"

resp = requests.get(
    f"{url}/bolsa/planilhao",
    headers = {"Authorization": f"Bearer {token}"},
    params = {'data_base': '2021-04-01'}
)
dados = resp.json()
df = pd.DataFrame(dados)

df2 = df[['ticker', 'roic', 'earning_yield']]
df2['rank_roic'] = df2['roic'].rank(ascending = False)
df2['rank_p_ey'] = df2['earning_yield'].rank(ascending = False)
df2['rank_final'] = (df2['rank_roic'] + df2['rank_p_ey']) / 2
df2.sort_values('rank_final', ascending = False)['ticker'][:20]

# API para pegar os preços das ações

params = {'ticker': 'BBSE3', 'data_ini': '2001-01-01', 'data_fim': '2026-03-26'}
resp = requests.get(
    f'{url}/preco/corrigido',
    headers = {"Authorization": f"Bearer {token}"},
    params = params
)
dados_preco = resp.json()
df_preco = pd.DataFrame(dados_preco)

# Preço final

filtro1 = df_preco['data'] == '2026-03-23'
preco_final = df_preco.loc[filtro1, 'fechamento'].iloc[0]
preco_final = float(preco_final)

# Filtro inicial

filtro2 = df_preco['data'] == '2021-03-22'
precos_inicial = df_preco.loc[filtro2, 'fechamento'].iloc[0]
precos_inicial = float(precos_inicial)
preco_final / precos_inicial - 1

# API para pegar o Ibov

ibov = yf.download('^BVSP', start = '2001-01-01', end = '2026-03-31')

# Preço inicial

filtro1_ibov = ibov.index == '2021-04-01'
ibov_ini = ibov[filtro1_ibov]['Close'].iloc[0]

# Preço final

filtro2_ibov = ibov.index == '2026-03-30'
ibov_fim = ibov[filtro2_ibov]['Close'].iloc[0]
ibov_fim / ibov_ini - 1