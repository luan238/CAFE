"""Cotação do Café (cotacaodocafe.com): preços por cidade/praça e fechamento das bolsas.

robots.txt do site permite tudo (só bloqueia /chat/ e /conversa/). São só 2 páginas por dia:
  - /cotacao/         -> todas as praças (cidades) num lugar só
  - /cafe-na-bolsa/   -> Nova York (ICE arábica), Londres (ICE robusta) e B3 (ICF 4/5)
Atenção: em várias cidades o site mostra um valor de referência regional (o mesmo número
repetido em muitas cidades); as praças com cotação própria (cooperativas) têm valores distintos.
"""
import re
from datetime import datetime, timedelta, timezone
import pandas as pd
from lxml import html
from .comum import baixar, num_br, salvar

BASE = "https://cotacaodocafe.com"
UF_RE = re.compile(r"-([a-z]{2})/?$")
PRECO_RE = re.compile(r"R\$\s*([\d.]+,\d{2})")


def _num(txt):
    return num_br(re.sub(r"[▲▼\s]", "", str(txt)).replace("−", "-"))


def _hoje_brt():
    return (datetime.now(timezone.utc) - timedelta(hours=3)).date().isoformat()


def pracas():
    doc = html.fromstring(baixar(f"{BASE}/cotacao/").text)
    data = _hoje_brt()
    regiao, linhas, vistos = None, [], set()
    for el in doc.iter("h3", "a"):
        if el.tag == "h3":
            regiao = el.text_content().strip()
            continue
        href = el.get("href") or ""
        txt = el.text_content()
        m = PRECO_RE.search(txt)
        if "/cotacao/cafe-" not in href or not m:
            continue
        slug = href.rstrip("/").split("/")[-1]
        if slug in vistos:
            continue
        vistos.add(slug)
        partes = slug.split("-")
        tipo = partes[1] if len(partes) > 1 and partes[1] in ("arabica", "conilon", "robusta") else "arabica"
        nome = txt[: m.start()].strip()
        nome = re.sub(r"[+\-−]?\d+,\d+%$", "", nome).strip()
        nome = re.sub(r"\s*(arábica|conilon|robusta)\s*(·.*)?$", "", nome, flags=re.I).strip()
        if nome.lower() == "café":
            nome = "Brasil (indicador nacional)"
        uf = UF_RE.search(slug)
        linhas.append({"data": data, "praca": nome, "uf": uf.group(1).upper() if uf else "",
                       "regiao": regiao or "", "tipo": tipo, "rs_saca": num_br(m.group(1)),
                       "pagina": slug})
    df = pd.DataFrame(linhas)
    print(df.head(5).to_string())
    salvar("T14_COTACAODOCAFE_cotacao_cafe_pracas_cidades", df, ["data", "pagina"])
    return [] if len(df) else ["cotacaodocafe praças: nenhuma linha"]


def bolsas():
    r = baixar(f"{BASE}/cafe-na-bolsa/")
    doc = html.fromstring(r.text)
    m = re.search(r"[Ff]echamento de (\d{2})/(\d{2})/(\d{4})", doc.text_content())
    data = f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else _hoje_brt()
    linhas = []
    for tab in doc.iter("table"):
        cab = [th.text_content().strip().lower() for th in tab.iter("th")]
        if not cab or "contrato" not in cab[0]:
            continue
        for tr in tab.iter("tr"):
            cel = [td.text_content().strip() for td in tr.findall("td")]
            if len(cel) < 4:
                continue
            partes = [p.strip() for p in cel[0].split("·")]
            if len(partes) >= 3:
                bolsa, contrato = " ".join(partes[:-1]), partes[-1]
            else:
                bolsa, contrato = "Nova York · arábica", partes[0]
            nb = cel[2]
            unidade = "US$/t" if "/t" in nb else "US$/saca" if "/saca" in nb else "c/lb"
            v = re.search(r"\d[\d.]*(?:,\d+)?", nb.replace("US$", ""))
            linhas.append({"data": data, "bolsa": bolsa, "contrato": contrato,
                           "valor_bolsa": num_br(v.group(0)) if v else None, "unidade_bolsa": unidade,
                           "rs_saca": num_br(PRECO_RE.search(cel[1]).group(1)) if PRECO_RE.search(cel[1]) else None,
                           "variacao_pct": _num(cel[3])})
    df = pd.DataFrame(linhas)
    print(df.to_string())
    salvar("T15_COTACAODOCAFE_cotacao_cafe_bolsas_ny_londres_b3", df, ["data", "bolsa", "contrato"])
    return [] if len(df) else ["cotacaodocafe bolsas: nenhuma linha"]


def coletar():
    falhas = []
    for f in (pracas, bolsas):
        try:
            falhas += f()
        except Exception as e:  # noqa: BLE001
            falhas.append(f"cotacaodocafe.{f.__name__}: {e}")
            print("  FALHA", f.__name__, e)
    return falhas
