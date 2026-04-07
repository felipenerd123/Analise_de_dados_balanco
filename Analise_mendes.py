import requests
import pandas as pd
import numpy as np
import yfinance as yf

url   = "https://laboratoriodefinancas.com/api/v2"
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzc2NTEzMTk1LCJpYXQiOjE3NzM5MjExOTUsImp0aSI6ImU2ZGFhM2U5ZGEzMzQzNzJiMzAwMTNmNzNkMTVkNzczIiwidXNlcl9pZCI6IjExMCJ9.aNw1HPkLXRviOgrZmrX7eCp6ZSBv0M-gLcQ6XT3nz2c"
headers = {"Authorization": f"Bearer {token}"}

# Datas de rebalanceamento: abril de cada ano (últimos 5 anos)
REBALANCE_DATES = ["2021-04-01", "2022-04-01", "2023-04-01", "2024-04-01", "2025-04-01"]
END_DATE = "2026-04-01"
TOP_N = 20


# ─── FUNÇÕES ─────────────────────────────────────────────────────────────────

def get_planilhao(date_str):
    resp = requests.get(
        f"{url}/bolsa/planilhao",
        headers=headers,
        params={"database": date_str},
    )
    return pd.DataFrame(resp.json())


def magic_formula_top_n(df, top_n=TOP_N):
    """
    Magic Formula de Greenblatt:
      - ROIC alto       → empresa de qualidade
      - Earning Yield alto → preço barato
    Menor rank_final = melhor ação.
    """
    df2 = df[["ticker", "roic", "earning_yield"]].copy()
    df2 = df2.dropna(subset=["roic", "earning_yield"])
    df2 = df2[(df2["roic"] > 0) & (df2["earning_yield"] > 0)]

    df2["rank_roic"]  = df2["roic"].rank(ascending=False)
    df2["rank_p_ey"]  = df2["earning_yield"].rank(ascending=False)
    df2["rank_final"] = df2["rank_roic"] + df2["rank_p_ey"]

    return df2.sort_values("rank_final", ascending=True).head(top_n)  # menor rank = melhor


def get_preco(ticker, date_ini, date_fim):
    resp = requests.get(
        f"{url}/preco/corrigido",
        headers=headers,
        params={"ticker": ticker, "data_ini": date_ini, "data_fim": date_fim},
    )
    if resp.status_code != 200 or not resp.json():
        return None
    df = pd.DataFrame(resp.json())
    df["data"] = pd.to_datetime(df["data"])
    return df.sort_values("data").reset_index(drop=True)


def preco_mais_proximo(df_preco, data_alvo, direcao="forward"):
    """
    Retorna o preço de fechamento mais próximo da data alvo.
    direcao='forward'  → primeiro pregão NA ou APÓS a data
    direcao='backward' → último  pregão NA ou ANTES da data
    """
    alvo = pd.to_datetime(data_alvo)
    if direcao == "forward":
        sub = df_preco[df_preco["data"] >= alvo]
        if sub.empty:
            sub = df_preco[df_preco["data"] <= alvo]
    else:
        sub = df_preco[df_preco["data"] <= alvo]
        if sub.empty:
            sub = df_preco[df_preco["data"] >= alvo]
    if sub.empty:
        return None
    idx = 0 if direcao == "forward" else -1
    return float(sub.iloc[idx]["fechamento"])


# ─── IBOV (benchmark via yfinance) ────────────────────────────────────────────

ibov = yf.download("^BVSP", start="2021-01-01", end="2026-04-01", progress=False)
ibov_close = ibov["Close"].squeeze()  # Series de preços


def retorno_ibov(date_ini, date_fim):
    ini = ibov_close.index[ibov_close.index >= pd.to_datetime(date_ini)]
    fim = ibov_close.index[ibov_close.index <= pd.to_datetime(date_fim)]
    if ini.empty or fim.empty:
        return None
    return float(ibov_close.loc[fim[-1]]) / float(ibov_close.loc[ini[0]]) - 1


# ─── BACKTEST ────────────────────────────────────────────────────────────────

print("=" * 62)
print("  BACKTEST — MAGIC FORMULA (Joel Greenblatt)")
print(f"  Período: 2021–2026  |  Top {TOP_N}  |  Rebalanceamento anual")
print("=" * 62)

resultados = []

for i, date_ini in enumerate(REBALANCE_DATES):
    date_fim = REBALANCE_DATES[i + 1] if i + 1 < len(REBALANCE_DATES) else END_DATE

    print(f"\n{'─'*62}")
    print(f"  Período: {date_ini[:7]}  →  {date_fim[:7]}")

    # 1. Selecionar ações pela Magic Formula
    try:
        df_planilhao = get_planilhao(date_ini)
    except Exception as e:
        print(f"  [ERRO] Planilhão: {e}")
        continue

    top     = magic_formula_top_n(df_planilhao)
    tickers = top["ticker"].tolist()
    print(f"  Ações selecionadas: {tickers}")

    # 2. Calcular retorno de cada ação no período
    retornos = []
    for ticker in tickers:
        df_p = get_preco(ticker, date_ini, date_fim)
        if df_p is None or df_p.empty:
            continue
        p_ini = preco_mais_proximo(df_p, date_ini, "forward")
        p_fim = preco_mais_proximo(df_p, date_fim, "backward")
        if p_ini and p_fim and p_ini > 0:
            retornos.append({"ticker": ticker, "retorno": p_fim / p_ini - 1})

    if not retornos:
        print("  [AVISO] Sem dados de preço disponíveis.")
        continue

    df_ret   = pd.DataFrame(retornos).sort_values("retorno", ascending=False)
    media    = df_ret["retorno"].mean()
    ibov_ret = retorno_ibov(date_ini, date_fim)

    print(f"  Ações com preço:   {len(retornos)}/{TOP_N}")
    print(f"  Retorno portfólio: {media:+.2%}")
    if ibov_ret is not None:
        print(f"  Retorno IBOV:      {ibov_ret:+.2%}")
    print(f"  Melhor: {df_ret.iloc[0]['ticker']}  ({df_ret.iloc[0]['retorno']:+.2%})")
    print(f"  Pior:   {df_ret.iloc[-1]['ticker']}  ({df_ret.iloc[-1]['retorno']:+.2%})")

    resultados.append({
        "periodo":  f"{date_ini[:7]} → {date_fim[:7]}",
        "portfolio": media,
        "ibov":      ibov_ret,
        "n_acoes":   len(retornos),
    })


# ─── RESULTADO CONSOLIDADO ───────────────────────────────────────────────────

print(f"\n{'='*62}")
print("  RESULTADO CONSOLIDADO")
print(f"{'='*62}")

if resultados:
    df_final = pd.DataFrame(resultados)
    df_final["acum_portfolio"] = (1 + df_final["portfolio"]).cumprod() - 1
    df_final["acum_ibov"]      = (1 + df_final["ibov"]).cumprod() - 1

    df_show = df_final[["periodo", "portfolio", "ibov", "acum_portfolio", "acum_ibov", "n_acoes"]].copy()
    for col in ["portfolio", "ibov", "acum_portfolio", "acum_ibov"]:
        df_show[col] = df_show[col].map("{:+.2%}".format)
    print(df_show.to_string(index=False))

    retorno_total = (1 + df_final["portfolio"]).prod() - 1
    ibov_total    = (1 + df_final["ibov"]).prod() - 1
    n_anos        = len(resultados)
    cagr          = (1 + retorno_total) ** (1 / n_anos) - 1
    cagr_ibov     = (1 + ibov_total)    ** (1 / n_anos) - 1

    print(f"\n  >> Retorno acumulado Magic Formula: {retorno_total:+.2%}  (CAGR: {cagr:+.2%})")
    print(f"  >> Retorno acumulado IBOV:          {ibov_total:+.2%}  (CAGR: {cagr_ibov:+.2%})")
else:
    print("  Nenhum resultado disponível.")
