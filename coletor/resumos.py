"""Tabelas resumidas para o painel HTML do Gaio (as completas passam do limite de linhas da consulta).
Leem os CSVs já gravados em dados/, então rodam depois do USDA e do Comex."""
import os
import pandas as pd
from .comum import PASTA_DADOS, salvar

ATRIB = {"Production": "producao", "Arabica Production": "producao_arabica",
         "Robusta Production": "producao_robusta", "Exports": "exportacao",
         "Domestic Consumption": "consumo", "Ending Stocks": "estoque_final"}


def usda():
    d = pd.read_csv(os.path.join(PASTA_DADOS, "T5_USDA_psd_cafe_oferta_demanda_paises.csv"), low_memory=False)
    d = d[d.attribute_description.isin(ATRIB) & (d.market_year >= 2000)]
    d = d.assign(variavel=d.attribute_description.map(ATRIB))
    mundo = d.groupby(["market_year", "variavel"], as_index=False)["value"].sum().assign(country_name="Mundo")
    ult = d.market_year.max()
    top = (d[(d.variavel.isin(["producao", "consumo"])) & (d.market_year == ult)]
           .groupby("country_name")["value"].sum().nlargest(20).index)
    paises = d[d.country_name.isin(top)].groupby(["market_year", "variavel", "country_name"], as_index=False)["value"].sum()
    out = pd.concat([mundo, paises]).rename(columns={"market_year": "ano", "country_name": "pais", "value": "mil_sacas"})
    salvar("T16_USDA_resumo_cafe_paises", out[["ano", "pais", "variavel", "mil_sacas"]], ["ano", "pais", "variavel"], substituir=True)


def comex():
    d = pd.read_csv(os.path.join(PASTA_DADOS, "T10_COMEX_exportacao_cafe_destino.csv"), dtype={"coNcm": str})
    d["grupo"] = d.coNcm.str[:4].map({"0901": "verde_torrado", "2101": "soluvel"}).fillna("outros")
    d["sacas"] = d.metricKG / 60
    ano = d.groupby(["year", "country"], as_index=False)[["sacas", "metricFOB"]].sum()
    ano = ano.rename(columns={"year": "ano", "country": "pais", "metricFOB": "fob_usd"})
    salvar("T17_COMEX_resumo_exportacao_cafe_pais_ano", ano, ["ano", "pais"], substituir=True)
    mes = d.groupby(["year", "monthNumber", "grupo"], as_index=False)[["sacas", "metricFOB"]].sum()
    mes = mes.rename(columns={"year": "ano", "monthNumber": "mes", "metricFOB": "fob_usd"})
    salvar("T18_COMEX_resumo_exportacao_cafe_mensal", mes, ["ano", "mes", "grupo"], substituir=True)


def coletar():
    falhas = []
    for f in (usda, comex):
        try:
            f()
        except Exception as e:  # noqa: BLE001
            falhas.append(f"resumos.{f.__name__}: {e}")
            print("  FALHA", f.__name__, e)
    return falhas
