# Gaio DataOS - carga do robô de café (github.com/luan238/cafe)
# Recria as tabelas a cada execução, sem deixar o painel vazio.
# Rode dentro do Gaio (o objeto `bucket` vem do próprio Gaio).
# T1 a T3 (Notícias Agrícolas) só existem se o runner do notebook estiver ligado; ver README.
import pandas as pd

BASE = "https://raw.githubusercontent.com/luan238/cafe/main/dados/{}.csv"
TABELAS = [
    "T4_CONAB_safra_cafe_area_producao_produtividade",
    "T5_USDA_psd_cafe_oferta_demanda_paises",
    "T6_IBGE_lspa_previsao_safra_cafe",
    "T7_IBGE_pam_historico_cafe",
    "T8_BCB_dolar_ptax",
    "T9_CEPEA_indicador_cafe_direto",
    "T10_COMEX_exportacao_cafe_destino",
    "T11_ICE_estoque_certificado_cafe_diario",
    "T12_ICE_estoque_certificado_cafe_mensal",
    "T13_ICO_precos_indicativos_cafe",
    "T14_COTACAODOCAFE_cotacao_cafe_pracas_cidades",
    "T15_COTACAODOCAFE_cotacao_cafe_bolsas_ny_londres_b3",
    "T16_USDA_resumo_cafe_paises",
    "T17_COMEX_resumo_exportacao_cafe_pais_ano",
    "T18_COMEX_resumo_exportacao_cafe_mensal",
]


def baixar(nome):
    df = pd.read_csv(BASE.format(nome), dtype=str, keep_default_na=False)
    # o bucket do Gaio só aceita colunas texto
    return df.astype(str).replace({"nan": "", "None": "", "NaN": ""})


def gravar(tabela, df):
    tmp = f"{tabela}_tmp"
    bucket.command(f"DROP TABLE IF EXISTS {tmp}")
    bucket.create_df(tmp, df)
    bucket.insert_df(tmp, df)
    bucket.command(f"DROP TABLE IF EXISTS {tabela}")
    bucket.command(f"RENAME TABLE {tmp} TO {tabela}")


for t in TABELAS:
    try:
        df = baixar(t)
        gravar(t, df)
        print(f"Sucesso: {t} ({len(df)} linhas)")
    except Exception as e:
        print(f"ERRO em {t}: {e}")

print("Fim da carga do café.")
