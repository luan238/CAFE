"""Preenchimento único de histórico (rodar à mão: python -m coletor historico).
- T14 praças: últimos 30 dias de cada cidade (1 página por cidade, com pausa entre elas)
- T11 estoque ICE diário: relatórios do último ano
- T13 OIC: PDFs mensais dos últimos 5 anos"""
import os
import re
import time
import pandas as pd
from lxml import html
from .comum import PASTA_DADOS, baixar, num_br, salvar
from . import ice, ico

T14 = "T14_COTACAODOCAFE_cotacao_cafe_pracas_cidades"


def pracas():
    base = pd.read_csv(os.path.join(PASTA_DADOS, T14 + ".csv"), dtype=str, keep_default_na=False)
    cid = base[base.uf != ""].drop_duplicates("pagina")
    linhas, erros = [], 0
    for _, r in cid.iterrows():
        try:
            doc = html.fromstring(baixar(f"https://cotacaodocafe.com/cotacao/{r.pagina}/", tentativas=2).text)
        except Exception:  # noqa: BLE001
            erros += 1
            continue
        for tr in doc.iter("tr"):
            cel = [td.text_content().strip() for td in tr.findall("td")]
            if len(cel) >= 2 and re.match(r"\d{2}/\d{2}/\d{4}$", cel[0]):
                d, m, a = cel[0].split("/")
                v = re.search(r"[\d.]+,\d{2}", cel[1])
                if v:
                    linhas.append({"data": f"{a}-{m}-{d}", "praca": r.praca, "uf": r.uf, "regiao": r.regiao,
                                   "tipo": r.tipo, "rs_saca": num_br(v.group(0)), "pagina": r.pagina})
        time.sleep(1)
    print(f"  praças: {len(cid)} páginas, {erros} erros, {len(linhas)} valores")
    if linhas:
        salvar(T14, pd.DataFrame(linhas), ["data", "pagina"])
    return [] if linhas else ["histórico praças: nada lido"]


def coletar():
    falhas = []
    for nome, f in (("praças", pracas), ("OIC", lambda: ico.coletar(60)),
                    ("ICE diário", lambda: [] if ice.diario(370) else ["sem relatórios"])):
        print("==", nome, flush=True)
        try:
            falhas += f() or []
        except Exception as e:  # noqa: BLE001
            falhas.append(f"histórico {nome}: {e}")
    return falhas
