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
RE_ANO = re.compile(r"^\s*((?:19|20)\d{2})")


def _link_xls(slug):
    arv = html.fromstring(baixar(BASE + slug).text)
    for href in arv.xpath("//a/@href"):
        if re.search(r"\.xlsx?(/view)?$", href, re.I):
            return re.sub(r"/view$", "", href) + "/@@download/file"
    raise ValueError("link da planilha não encontrado")


def _ano(v):
    if isinstance(v, float) and not pd.isna(v):
        v = int(v)
    m = RE_ANO.match(str(v))
    return m.group(1) if m else None


def _derreter(bruto, tipo, aba):
    """Acha a linha de cabeçalho (com vários anos de safra) e derrete as colunas de safra.
    A aba é a variável (Área em produção, Produtividade, Produção...)."""
    linhas = []
    for i in range(min(len(bruto), 30)):
        anos = {j: _ano(v) for j, v in enumerate(bruto.iloc[i]) if _ano(v)}
        if len(anos) >= 3:
            unidade = next((str(v).strip() for v in bruto.iloc[:i, 0] if str(v).strip().lower().startswith("em ")), None)
            for _, lin in bruto.iloc[i + 1:].iterrows():
                local = str(lin.iloc[0]).strip()
                if not local or local == "nan" or local.lower().startswith(("fonte", "nota", "obs", "(")):
                    continue
                for j, ano in anos.items():
                    linhas.append({"tipo_cafe": tipo, "variavel": aba.strip(), "unidade": unidade,
                                   "local": local, "safra": ano, "estimativa": "¹" in str(bruto.iloc[i, j]),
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
        except Exception as e:  # noqa: BLE001
            falhas.append(f"Conab {tipo}: {e}")
            print(f"  FALHA Conab {tipo}: {e}")
    if tudo:
        df = pd.DataFrame(tudo).dropna(subset=["valor"])
        salvar("T4_CONAB_safra_cafe_area_producao_produtividade", df,
               ["tipo_cafe", "variavel", "local", "safra"], substituir=True)
    return falhas
