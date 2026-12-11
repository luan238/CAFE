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
    cab = {j: " ".join(str(v).split()) for j, v in enumerate(df.iloc[i]) if not pd.isna(v)}
    primeiro = min(j for j, v in cab.items() if v.upper() in PORTOS or v.upper() == "TOTAL")
    corpo = df.iloc[i + 1:].copy()
    corpo.iloc[:, 0] = corpo.iloc[:, 0].ffill()  # ano/origem mesclados
    linhas = []
    for _, lin in corpo.iterrows():
        partes = [str(lin.iloc[k]).strip() for k in range(primeiro) if not pd.isna(lin.iloc[k])]
        rotulo = " ".join(p[:-2] if p.endswith(".0") else p for p in partes)
        if not rotulo:
            continue
        for j, porto in cab.items():
            if j < primeiro:
                continue
            v = pd.to_numeric(lin.iloc[j], errors="coerce")
            if not pd.isna(v):
                linhas.append({**extra, "linha": str(rotulo).strip(), "porto": porto, "sacas": v})
    return linhas


MESES = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july",
                                     "august", "september", "october", "november", "december"], 1)}


def _mes(rotulo):
    """'2002 2002-05-31 00:00:00' ou '2026 March 31,2026' -> '2002-05' / '2026-03'"""
    m = re.search(r"(\d{4})-(\d{2})-\d{2}", rotulo)
    if m:
        return f"{m.group(1)}-{m.group(2)}"
    anos = re.findall(r"\b(19\d{2}|20\d{2})\b", rotulo)
    nome = next((n for n in MESES if n in rotulo.lower()), None)
    return f"{anos[-1]}-{MESES[nome]:02d}" if anos and nome else None


def diario(dias, so_um=False):
    """Relatório diário de estoque: o mais recente (so_um) ou todos dos últimos N dias."""
    lin = []
    for d in range(dias):
        dia = date.today() - timedelta(days=d)
        if dia.weekday() >= 5:
            continue
        try:
            arq = baixar(BASE + f"coffee_cert_stock_{dia:%Y%m%d}.xls", tentativas=1, timeout=15).content
        except Exception:  # noqa: BLE001
            continue
        lin += _longo(pd.read_excel(io.BytesIO(arq), header=None), {"data": dia.isoformat()})
        if so_um:
            break
    if lin:
        salvar("T11_ICE_estoque_certificado_cafe_diario", pd.DataFrame(lin), ["data", "linha", "porto"])
    return len(lin)


def coletar():
    falhas = []
    if not diario(10, so_um=True):
        falhas.append("ICE diário: nenhum relatório nos últimos 10 dias")
    try:
        arq = baixar(BASE + "EOM_KC_cert_stox_by_port_nov96-present.xls", timeout=120).content
        df = pd.read_excel(io.BytesIO(arq), header=None)
        lin = _longo(df, {})
        h = pd.DataFrame(lin).rename(columns={"linha": "mes"})
        h["mes"] = h["mes"].map(_mes)
        h = h.dropna(subset=["mes"])
        salvar("T12_ICE_estoque_certificado_cafe_mensal", h, ["mes", "porto"], substituir=True)
    except Exception as e:  # noqa: BLE001
        falhas.append(f"ICE mensal: {e}")
        print(f"  FALHA ICE mensal: {e}")
    return falhas
