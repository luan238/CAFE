"""Cotações de café do Notícias Agrícolas: mercado físico por praça, indicadores CEPEA/ESALQ
(republicados pelo site) e bolsas (Nova York, Londres e B3). Cada página mostra os últimos dias."""
import re
import pandas as pd
from lxml import html
from .comum import baixar, num_br, salvar

BASE = "https://www.noticiasagricolas.com.br/cotacoes/cafe/"
# slug: (grupo, produto, padrão)
PAGINAS = {
    "cafe-arabica-mercado-fisico-tipo-6-7": ("fisico", "arabica", "Tipo 6/7 bebida dura, bica corrida"),
    "cafe-arabica-mercado-fisico-tipo-6-duro": ("fisico", "arabica", "Tipo 6 bebida dura"),
    "cafe-cereja-descascado-mercado-fisico": ("fisico", "arabica", "Cereja descascado"),
    "cafe-conillon-disponivel-vitoria-es": ("fisico", "conilon", "Conilon disponível"),
    "indicador-cepea-esalq-cafe-arabica": ("cepea", "arabica", "Indicador CEPEA/ESALQ tipo 6 bebida dura para melhor"),
    "indicador-cepea-esalq-cafe-conillon": ("cepea", "conilon", "Indicador CEPEA/ESALQ conilon tipo 7/8"),
    "cafe-bolsa-de-nova-iorque-nybot": ("bolsa", "arabica", "ICE Nova York (KC)"),
    "cafe-bolsa-de-londres-liffe": ("bolsa", "robusta", "ICE Londres (RC)"),
    "cafe-arabica-4-5-b3-prego-regular": ("bolsa", "arabica", "B3 arábica 4/5 (ICF)"),
}
RE_DATA = re.compile(r"(\d{2})/(\d{2})/(\d{4})")


def _iso(txt):
    m = RE_DATA.search(txt or "")
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else None


def ler_pagina(slug):
    arv = html.fromstring(baixar(BASE + slug).text)
    linhas = []
    blocos = arv.xpath('//div[contains(@class,"cotacao")][.//table]')
    for bloco in blocos:
        data_bloco = _iso(" ".join(bloco.xpath('.//div[contains(@class,"fechamento")]//text()')))
        tab = bloco.xpath(".//table")[0]
        cab = [" ".join(th.text_content().split()) for th in tab.xpath(".//thead//th")]
        for tr in tab.xpath(".//tbody/tr"):
            cel = [" ".join(td.text_content().split()) for td in tr.xpath("./td")]
            if len(cel) < 2:
                continue
            d = _iso(cel[0])
            linhas.append({
                "data": d or data_bloco,
                "item": None if d else cel[0],
                "valor": num_br(cel[1]),
                "variacao": num_br(cel[2]) if len(cel) > 2 else None,
                "unidade": cab[1] if len(cab) > 1 else None,
                "outras_colunas": " | ".join(f"{h}={c}" for h, c in zip(cab[3:], cel[3:])) or None,
            })
    return linhas


def coletar():
    grupos = {"fisico": [], "cepea": [], "bolsa": []}
    falhas = []
    for slug, (grupo, produto, padrao) in PAGINAS.items():
        try:
            lin = ler_pagina(slug)
            if not lin:
                raise ValueError("nenhuma tabela encontrada")
            for l in lin:
                l.update({"produto": produto, "padrao": padrao, "fonte_pagina": slug})
            grupos[grupo] += lin
            print(f"  ok {slug}: {len(lin)} linhas")
        except Exception as e:  # noqa: BLE001
            falhas.append(f"{slug}: {e}")
            print(f"  FALHA {slug}: {e}")
    cols = ["data", "produto", "padrao", "item", "valor", "variacao", "unidade", "outras_colunas", "fonte_pagina"]
    if grupos["fisico"]:
        df = pd.DataFrame(grupos["fisico"])[cols].rename(columns={"item": "praca"})
        salvar("T1_NA_cotacao_cafe_fisico_pracas", df, ["data", "fonte_pagina", "praca"])
    if grupos["cepea"]:
        df = pd.DataFrame(grupos["cepea"])[cols].drop(columns=["item"])
        salvar("T2_CEPEA_indicador_cafe_arabica_conilon", df, ["data", "fonte_pagina"])
    if grupos["bolsa"]:
        df = pd.DataFrame(grupos["bolsa"])[cols].rename(columns={"item": "contrato"})
        salvar("T3_ICE_B3_cotacao_cafe_futuros", df, ["data", "fonte_pagina", "contrato"])
    return falhas
