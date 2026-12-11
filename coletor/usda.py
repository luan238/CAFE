"""USDA FAS PSD: oferta e demanda de café por país (produção arábica/robusta, consumo, exportação,
estoques), anos-safra desde 1960. Arquivo oficial completo, regravado a cada coleta."""
import io
import zipfile
import pandas as pd
from .comum import baixar, salvar

URL = "https://apps.fas.usda.gov/psdonline/downloads/psd_coffee_csv.zip"


def coletar():
    z = zipfile.ZipFile(io.BytesIO(baixar(URL, timeout=180).content))
    nome = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
    df = pd.read_csv(z.open(nome))
    df.columns = [c.strip().lower() for c in df.columns]
    salvar("T5_USDA_psd_cafe_oferta_demanda_paises", df,
           ["country_code", "market_year", "attribute_id", "month", "calendar_year"], substituir=True)
    return []
