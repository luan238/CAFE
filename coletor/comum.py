"""Funções comuns: sessão HTTP e gravação das tabelas (CSV acumulado, sem duplicatas)."""
import os
import time
import requests
import pandas as pd

PASTA_DADOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dados")
UA = "cafe-bot/1.0 (+https://github.com/luan238/cafe)"

_sessao = requests.Session()
_sessao.headers.update({"User-Agent": UA, "Accept-Language": "pt-BR,pt;q=0.9"})


def baixar(url, tentativas=3, **kw):
    """GET com novas tentativas. Devolve o Response ou levanta erro."""
    kw.setdefault("timeout", 60)
    erro = None
    for i in range(tentativas):
        try:
            r = _sessao.get(url, **kw)
            r.raise_for_status()
            return r
        except Exception as e:  # noqa: BLE001
            erro = e
            if i < tentativas - 1:
                time.sleep(3 * (i + 1))
    raise erro


def num_br(txt):
    """'1.703,00' -> 1703.0 ; '+1,27' -> 1.27 ; '-' ou vazio -> None"""
    if txt is None:
        return None
    s = str(txt).strip().replace("%", "").replace("\xa0", "")
    if s in ("", "-", "--", "s/c", "s/ cot"):
        return None
    s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def salvar(nome, df, chaves, substituir=False):
    """Grava dados/<nome>.csv. Por padrão acumula com o que já existe e tira duplicatas pelas chaves
    (a versão mais nova vence). substituir=True regrava a tabela inteira (séries oficiais completas)."""
    os.makedirs(PASTA_DADOS, exist_ok=True)
    caminho = os.path.join(PASTA_DADOS, f"{nome}.csv")
    df = df.copy()
    if not substituir and os.path.exists(caminho):
        antigo = pd.read_csv(caminho, dtype=str)
        df = pd.concat([antigo, df.astype(str)], ignore_index=True)
        df = df.drop_duplicates(subset=chaves, keep="last")
    df = df.sort_values(chaves).reset_index(drop=True)
    df.to_csv(caminho, index=False, encoding="utf-8")
    print(f"  {nome}: {len(df)} linhas")
    return df
