"""OIC/ICO: preços indicativos diários (I-CIP composto, Suaves Colombianos, Outros Suaves,
Naturais Brasileiros e Robustas, US cents/lb). Sai em PDF mensal, logo depois do fim do mês."""
import io
import re
from datetime import date, datetime
import pandas as pd
import pdfplumber
from .comum import baixar, salvar

HOSTS = ["https://ico.org", "https://icocoffee.org"]
GRUPOS = ["icip_composto", "suaves_colombianos", "outros_suaves", "naturais_brasileiros", "robustas"]
RE_LINHA = re.compile(r"^(\d{1,2})-([A-Za-z]{3})\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$")


def _pdf(ano, mes):
    nomes = [f"I-CIP_{mes:02d}.{ano}.pdf", f"I-CIP_{datetime(ano, mes, 1):%B}{ano}.pdf"]
    for h in HOSTS:
        for n in nomes:
            try:
                return baixar(f"{h}/documents/prices/{n}", tentativas=1).content
            except Exception:  # noqa: BLE001
                pass
    return None


def coletar(meses=13):
    linhas, meses_ok = [], 0
    hoje = date.today()
    for k in range(1, meses + 1):  # últimos N meses
        a, m = divmod(hoje.year * 12 + hoje.month - 1 - k, 12)
        m += 1
        arq = _pdf(a, m)
        if not arq:
            continue
        meses_ok += 1
        with pdfplumber.open(io.BytesIO(arq)) as pdf:
            texto = "\n".join(p.extract_text() or "" for p in pdf.pages)
        for l in texto.splitlines():
            mt = RE_LINHA.match(l.strip())
            if not mt:
                continue
            dia = datetime.strptime(f"{mt.group(1)} {mt.group(2)} {a}", "%d %b %Y").date()
            for g, v in zip(GRUPOS, mt.groups()[2:]):
                linhas.append({"data": dia.isoformat(), "grupo": g, "us_cents_lb": float(v)})
    print(f"  ICO: {meses_ok} PDFs mensais, {len(linhas)} valores")
    if not linhas:
        return ["ICO: nenhum preço lido dos PDFs"]
    salvar("T13_ICO_precos_indicativos_cafe", pd.DataFrame(linhas), ["data", "grupo"])
    return []
