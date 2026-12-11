# Robô do café

Coleta todo dia, sozinho (GitHub Actions), cotações e dados de safra de café e grava em `dados/`
um CSV por tabela, pronto para puxar no Gaio (`gaio/carregar_no_gaio.py`).

**Quando roda:** dias úteis às 18h30 (Brasília) e sábado às 9h. Para rodar na hora:
aba *Actions* > *Coleta diária de café* > *Run workflow*.

| Tabela | Fonte | Conteúdo | Onde roda |
|---|---|---|---|
| T1_NA_cotacao_cafe_fisico_pracas | Notícias Agrícolas | Arábica tipo 6/7, tipo 6 duro, cereja descascado e conilon Vitória, por praça/cooperativa (R$/saca) | notebook |
| T2_CEPEA_indicador_cafe_arabica_conilon | CEPEA via Notícias Agrícolas | Indicadores arábica e conilon | notebook |
| T3_ICE_B3_cotacao_cafe_futuros | Notícias Agrícolas | ICE Nova York (arábica), ICE Londres (robusta) e B3 arábica 4/5, por vencimento | notebook |
| T4_CONAB_safra_cafe_area_producao_produtividade | Conab | Arábica, conilon e total por UF, safras 2001 em diante: área em produção e em formação, produtividade, produção, pés (parque cafeeiro). Safra atual marcada `estimativa=True` | GitHub |
| T5_USDA_psd_cafe_oferta_demanda_paises | USDA FAS PSD | Todos os países desde 1960: produção arábica/robusta, consumo, exportação, importação, estoques | GitHub |
| T6_IBGE_lspa_previsao_safra_cafe | IBGE LSPA | Previsão mensal da safra (últimos 36 meses): área plantada/colhida, produção e rendimento, Brasil e UFs | GitHub |
| T7_IBGE_pam_historico_cafe | IBGE PAM | Histórico anual desde 1974: área, produção, rendimento e valor, Brasil e UFs | GitHub |
| T8_BCB_dolar_ptax | Banco Central | Dólar PTAX venda diário (10 anos) | GitHub |
| T9_CEPEA_indicador_cafe_direto | CEPEA | Indicadores arábica e robusta direto da fonte (R$ e US$/saca) | GitHub |
| T10_COMEX_exportacao_cafe_destino | Comex Stat (MDIC) | Exportação mensal de café verde, torrado e solúvel por país de destino e NCM, desde 1997 (US$ FOB e kg) | GitHub |
| T11_ICE_estoque_certificado_cafe_diario | ICE Futures US | Estoque certificado diário de arábica por origem e porto (sacas) | GitHub |
| T12_ICE_estoque_certificado_cafe_mensal | ICE Futures US | Estoque certificado de fim de mês por porto, desde nov/1996 | GitHub |
| T13_ICO_precos_indicativos_cafe | OIC (ICO) | Preços indicativos diários: composto, suaves colombianos, outros suaves, naturais brasileiros e robustas (US cents/lb) | GitHub |
| T14_COTACAODOCAFE_cotacao_cafe_pracas_cidades | Cotação do Café | Arábica, conilon e robusta em cerca de 180 cidades e estados (R$/saca). Em muitas cidades o site repete um valor de referência regional | GitHub |
| T15_COTACAODOCAFE_cotacao_cafe_bolsas_ny_londres_b3 | Cotação do Café | Fechamento de Nova York (¢/lb), Londres (US$/t) e B3 ICF 4/5 (US$/saca) por vencimento, com R$/saca | GitHub |
| T16_USDA_resumo_cafe_paises | USDA (resumo da T5) | Mundo e 20 maiores países desde 2000: produção (total, arábica, robusta), consumo, exportação, estoque final (mil sacas) | GitHub |
| T17_COMEX_resumo_exportacao_cafe_pais_ano | Comex (resumo da T10) | Exportação anual por país de destino, todos os cafés somados (sacas de 60 kg e US$ FOB) | GitHub |
| T18_COMEX_resumo_exportacao_cafe_mensal | Comex (resumo da T10) | Exportação mensal total, verde/torrado e solúvel (sacas e US$ FOB) | GitHub |

Cotações (T1, T2, T3, T8, T9, T11, T13, T14, T15) se acumulam a cada dia; séries oficiais (T4, T5, T7, T12) são regravadas inteiras.

Praças e bolsas já rodam no GitHub pelo T14 e T15. O runner local (T1 a T3, Notícias Agrícolas) é opcional e serve só para ter os padrões de qualidade por cooperativa.

## Opcional: ligar o Notícias Agrícolas (T1 a T3)

O Notícias Agrícolas recusa os servidores do GitHub (erro 403), então essa parte roda no seu notebook:

1. No GitHub: *Settings* > *Actions* > *Runners* > *New self-hosted runner* (Windows) e siga os comandos
   (instale como serviço para rodar mesmo sem login). Precisa de Python 3 e Git no PATH.
2. *Settings* > *Secrets and variables* > *Actions* > aba *Variables*: crie `RUNNER_LOCAL` = `true`.

Teste local: `pip install -r requirements.txt` e `python -m coletor pracas`.

## Carregar no Gaio

Cole o conteúdo de `gaio/carregar_no_gaio.py` num script Python do Gaio DataOS e rode (ou agende para
depois das 18h30). Ele baixa cada CSV, grava as colunas como texto numa tabela `_tmp` e troca pela
tabela final, assim o painel nunca fica vazio. Confira se o número de linhas bate com o log; se der o
dobro, tire a linha do `insert_df`.
