"""Exemplo para o Gaio: lê as tabelas do robô direto do GitHub (arquivos CSV em dados/).
Cada CSV já tem o nome da tabela no padrão T + número + fonte + conteúdo."""
import pandas as pd

RAW = "https://raw.githubusercontent.com/luan238/cafe/main/dados/{}.csv"
TABELAS = [
    "T1_NA_cotacao_cafe_fisico_pracas",
    "T2_CEPEA_indicador_cafe_arabica_conilon",
    "T3_ICE_B3_cotacao_cafe_futuros",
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
]


def carregar(nome):
    return pd.read_csv(RAW.format(nome))


if __name__ == "__main__":
    for t in TABELAS:
        try:
            print(t, carregar(t).shape)
        except Exception as e:  # tabela ainda não gerada
            print(t, "indisponível:", e)
