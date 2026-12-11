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

Cotações (T1, T2, T3, T8, T9) se acumulam a cada dia; séries oficiais (T4, T5, T7) são regravadas inteiras.

## Ligar as praças e bolsas (T1 a T3)

O Notícias Agrícolas recusa os servidores do GitHub (erro 403), então essa parte roda no seu notebook:

1. No GitHub: *Settings* > *Actions* > *Runners* > *New self-hosted runner* (Windows) e siga os comandos
   (instale como serviço para rodar mesmo sem login). Precisa de Python 3 e Git no PATH.
2. *Settings* > *Secrets and variables* > *Actions* > aba *Variables*: crie `RUNNER_LOCAL` = `true`.

Teste local: `pip install -r requirements.txt` e `python -m coletor pracas`.
