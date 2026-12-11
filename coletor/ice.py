"""ICE Futures US: estoques certificados de café arábica (Coffee "C"), relatório diário por porto
e histórico mensal por porto desde nov/1996."""
import io
import re
from datetime import date, timedelta
import pandas as pd
from .comum import baixar, salvar

BASE = "https://www.ice.com/publicdocs/futures_us_reports/coffee/"
PORTOS = {"ANT", "BAR", "HA/BR", "HOU", "MIAMI", "NO", "NY", "VA", "NOLA", "NEW ORLEANS", "NEW YORK",
          "ANTWERP", "BARCELONA", "HOUSTON", "VIRGINIA", "HAMBURG/BREMEN", "HAMBURG"}


def _acha_cabecalho(df):
    for i in range(min(len(df), 40)):
        vals = {str(v).strip().upper() for v in df.iloc[i] if not pd.isna(v)}
        if len(vals & PORTOS) >= 3:
            return i
    return None


def _longo(df, extra):
    i = _acha_cabecalho(df)
    if i is None:
        print(df.head(15).to_string()[:2500])
        raise ValueError("cabeçalho de portos não encontrado")
    cab = {j: str(v).strip() for j, v in enumerate(df.iloc[i]) if not pd.isna(v)}
    linhas = []
    for _, lin in df.iloc[i + 1:].iterrows():
        rotulo = lin.iloc[0]
        if pd.isna(rotulo) or str(rotulo).strip() == "":
            continue
        for j, porto in cab.items():
            if j == 0:
                continue
            v = pd.to_numeric(lin.iloc[j], errors="coerce")
            if not pd.isna(v):
                linhas.append({**extra, "linha": str(rotulo).strip(), "porto": porto, "sacas": v})
    return linhas


def coletar():
    falhas = []
    # diário: o relatório mais recente dos últimos 10 dias
    for d in range(10):
        dia = date.today() - timedelta(days=d)
        try:
            arq = baixar(BASE + f"coffee_cert_stock_{dia:%Y%m%d}.xls", tentativas=1).content
        except Exception:  # noqa: BLE001
            continue
        df = pd.read_excel(io.BytesIO(arq), header=None)
        lin = _longo(df, {"data": dia.isoformat()})
        salvar("T11_ICE_estoque_certificado_cafe_diario", pd.DataFrame(lin), ["data", "linha", "porto"])
        break
    else:
        falhas.append("ICE diário: nenhum relatório nos últimos 10 dias")
    try:
        arq = baixar(BASE + "EOM_KC_cert_stox_by_port_nov96-present.xls", timeout=120).content
        df = pd.read_excel(io.BytesIO(arq), header=None)
        lin = _longo(df, {})
        h = pd.DataFrame(lin).rename(columns={"linha": "mes"})
        salvar("T12_ICE_estoque_certificado_cafe_mensal", h, ["mes", "porto"], substituir=True)
    except Exception as e:  # noqa: BLE001
        falhas.append(f"ICE mensal: {e}")
        print(f"  FALHA ICE mensal: {e}")
    return falhas
