"""IBGE/SIDRA: LSPA (previsão mensal da safra de café: área, produção, rendimento, Brasil e UFs)
e PAM (histórico anual desde 1974). Os códigos dos produtos café são buscados nos metadados."""
import pandas as pd
from .comum import baixar, salvar

META = "https://servicodados.ibge.gov.br/api/v3/agregados/{t}/metadados"
SIDRA = "https://apisidra.ibge.gov.br/values/t/{t}/n1/all/n3/all/v/allxp/p/{p}/c{c}/{ids}"


def _ids_cafe(tabela):
    meta = baixar(META.format(t=tabela)).json()
    for cl in meta["classificacoes"]:
        ids = [str(cat["id"]) for cat in cl["categorias"] if "café" in cat["nome"].lower() or "cafe" in cat["nome"].lower()]
        if ids:
            return cl["id"], ids
    raise ValueError(f"produto café não achado na tabela {tabela}")


def _sidra(tabela, periodo):
    c, ids = _ids_cafe(tabela)
    url = SIDRA.format(t=tabela, p=periodo, c=c, ids=",".join(ids))
    js = baixar(url, timeout=240).json()
    cab, dados = js[0], js[1:]
    df = pd.DataFrame(dados).rename(columns=cab)
    df = df.rename(columns={"Valor": "valor"})
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    return df


def coletar():
    falhas = []
    for nome, tabela, periodo in [("T6_IBGE_lspa_previsao_safra_cafe", 6588, "last%2036"),
                                  ("T7_IBGE_pam_historico_cafe", 1613, "all")]:
        try:
            df = _sidra(tabela, periodo)
            chaves = [c for c in df.columns if c.endswith("(Código)")]
            salvar(nome, df, chaves, substituir=(tabela == 1613))
        except Exception as e:  # noqa: BLE001
            falhas.append(f"IBGE {tabela}: {e}")
            print(f"  FALHA IBGE {tabela}: {e}")
    return falhas
