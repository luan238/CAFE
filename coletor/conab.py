"""Conab: séries históricas de café (arábica, conilon, total e parque cafeeiro) por UF e safra:
área, produtividade e produção. Acha o .xls em cada página e transforma em tabela longa."""
import io
import re
import pandas as pd
from lxml import html
from .comum import baixar, salvar

BASE = "https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/series-historicas/cafe/"
PAGINAS = {"arabica": "arabica", "conilon": "conilon", "total": "total-arabica-e-conilon",
           "parque_cafeeiro": "cafe-total-parque-cafeeiro"}
RE_ANO = re.compile(r"^\s*(19|20)\d{2}(/\d{2,4})?\s*$")


def _link_xls(slug):
    arv = html.fromstring(baixar(BASE + slug).text)
    for href in arv.xpath("//a/@href"):
        if re.search(r"\.xlsx?(/view)?$", href, re.I):
            return re.sub(r"/view$", "", href) + "/@@download/file"
    raise ValueError("link da planilha não encontrado")


def _derreter(bruto, tipo, aba):
    """Acha a linha de cabeçalho (com vários anos/safras) e derrete as colunas de safra."""
    linhas = []
    for i in range(min(len(bruto), 30)):
        anos = [j for j, v in enumerate(bruto.iloc[i]) if RE_ANO.match(str(v))]
        if len(anos) >= 3:
            # linha acima pode dizer a variável de cada bloco (ÁREA, PRODUTIVIDADE, PRODUÇÃO)
            acima = bruto.iloc[i - 1].ffill() if i > 0 else pd.Series([None] * bruto.shape[1])
            for _, lin in bruto.iloc[i + 1:].iterrows():
                local = str(lin.iloc[0]).strip()
                if not local or local == "nan" or local.lower().startswith(("fonte", "nota", "obs")):
                    continue
                for j in anos:
                    linhas.append({"tipo_cafe": tipo, "aba": aba,
                                   "variavel": None if pd.isna(acima.iloc[j]) else str(acima.iloc[j]).strip(),
                                   "local": local, "safra": str(bruto.iloc[i, j]).strip(),
                                   "valor": pd.to_numeric(lin.iloc[j], errors="coerce")})
            break
    return linhas


def coletar():
    tudo, falhas = [], []
    for tipo, slug in PAGINAS.items():
        try:
            arq = baixar(_link_xls(slug), timeout=120).content
            abas = pd.read_excel(io.BytesIO(arq), sheet_name=None, header=None)
            n0 = len(tudo)
            for aba, bruto in abas.items():
                tudo += _derreter(bruto, tipo, aba)
            print(f"  ok Conab {tipo}: {len(tudo) - n0} linhas, abas {list(abas)}")
            if len(tudo) == n0:
                print(bruto.head(12).to_string()[:3000])
        except Exception as e:  # noqa: BLE001
            falhas.append(f"Conab {tipo}: {e}")
            print(f"  FALHA Conab {tipo}: {e}")
    if tudo:
        df = pd.DataFrame(tudo).dropna(subset=["valor"])
        salvar("T4_CONAB_safra_cafe_area_producao_produtividade", df,
               ["tipo_cafe", "aba", "variavel", "local", "safra"], substituir=True)
    return falhas
