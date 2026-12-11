"""Banco Central: dólar PTAX venda (SGS 1), para converter cotações em US$ e R$."""
from datetime import date, timedelta
import pandas as pd
from .comum import baixar, salvar


def coletar():
    ini = (date.today() - timedelta(days=3650)).strftime("%d/%m/%Y")
    url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados?formato=json&dataInicial={ini}"
    df = pd.DataFrame(baixar(url).json())
    df["data"] = pd.to_datetime(df["data"], dayfirst=True).dt.strftime("%Y-%m-%d")
    df = df.rename(columns={"valor": "ptax_venda_rs_usd"})
    salvar("T8_BCB_dolar_ptax", df[["data", "ptax_venda_rs_usd"]], ["data"])
    return []
