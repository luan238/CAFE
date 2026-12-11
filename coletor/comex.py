"""Comex Stat (MDIC): exportações brasileiras de café por mês, país de destino e NCM
(verde arábica/robusta não separados pela NCM; torrado; solúvel), em US$ FOB e kg."""
import json
from datetime import date
import pandas as pd
from .comum import _sessao, salvar

URL = "https://api-comexstat.mdic.gov.br/general"
NCMS = ["09011110", "09011190", "09011200", "09012100", "09012200", "09019000",
        "21011110", "21011190", "21011200"]


def _consulta(ano_ini, ano_fim):
    corpo = {"flow": "export", "monthDetail": True,
             "period": {"from": f"{ano_ini}-01", "to": f"{ano_fim}-12"},
             "filters": [{"filter": "ncm", "values": NCMS}],
             "details": ["country", "ncm"], "metrics": ["metricFOB", "metricKG"]}
    r = _sessao.post(URL, json=corpo, timeout=180, verify=True)
    r.raise_for_status()
    js = r.json()
    lista = js.get("data", {}).get("list", js.get("data")) if isinstance(js, dict) else js
    return pd.DataFrame(lista)


def coletar():
    hoje = date.today().year
    # histórico completo só quando a tabela ainda não existe; depois, ano atual e anterior
    import os
    from .comum import PASTA_DADOS
    nome = "T10_COMEX_exportacao_cafe_destino"
    ini = hoje - 1 if os.path.exists(os.path.join(PASTA_DADOS, nome + ".csv")) else 1997
    partes = [_consulta(a, min(a + 4, hoje)) for a in range(ini, hoje + 1, 5)]
    df = pd.concat(partes, ignore_index=True)
    if df.empty:
        raise ValueError("API não devolveu linhas")
    df.columns = [c.strip() for c in df.columns]
    print("  colunas:", list(df.columns))
    chaves = [c for c in df.columns if c not in ("metricFOB", "metricKG")]
    salvar(nome, df, chaves)
    return []
