"""CEPEA/ESALQ direto da fonte: indicadores diários do café arábica e robusta (R$ e US$ por saca).
Plano B para os indicadores quando o Notícias Agrícolas não responde."""
import re
import pandas as pd
from lxml import html
from .comum import baixar, num_br, salvar

URL = "https://www.cepea.org.br/br/indicador/cafe.aspx"
RE_DATA = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")


def coletar():
    arv = html.fromstring(baixar(URL).text)
    tabelas = arv.xpath('//table[contains(@class,"imagenet-table") or starts-with(@id,"imagenet-indicador")]')
    nomes = ["arabica", "robusta"]
    linhas = []
    for n, tab in enumerate(tabelas[:2]):
        for tr in tab.xpath(".//tbody/tr"):
            cel = [" ".join(td.text_content().split()) for td in tr.xpath("./td")]
            m = RE_DATA.match(cel[0]) if cel else None
            if not m or len(cel) < 2:
                continue
            linhas.append({"data": f"{m.group(3)}-{m.group(2)}-{m.group(1)}", "produto": nomes[n],
                           "valor_rs_saca": num_br(cel[1]),
                           "variacao_dia_pct": num_br(cel[2]) if len(cel) > 2 else None,
                           "variacao_mes_pct": num_br(cel[3]) if len(cel) > 4 else None,
                           "valor_usd_saca": num_br(cel[-1]) if len(cel) > 4 else None})
    if not linhas:
        raise ValueError(f"tabelas do indicador não encontradas ({len(tabelas)} tabelas na página)")
    print(f"  ok CEPEA: {len(linhas)} linhas")
    salvar("T9_CEPEA_indicador_cafe_direto", pd.DataFrame(linhas), ["data", "produto"])
    return []
