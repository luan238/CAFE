"""Roda todos os coletores. Uso: python -m coletor  (ou python -m coletor cotacoes|safra)"""
import sys
from . import noticias_agricolas, bcb, usda, ibge, conab

GRUPOS = {"cotacoes": [noticias_agricolas, bcb], "safra": [conab, usda, ibge]}


def main():
    pedido = sys.argv[1:] or list(GRUPOS)
    falhas = []
    for g in pedido:
        for mod in GRUPOS[g]:
            print(f"== {mod.__name__}")
            try:
                falhas += mod.coletar() or []
            except Exception as e:  # noqa: BLE001
                falhas.append(f"{mod.__name__}: {e}")
                print(f"  FALHA {mod.__name__}: {e}")
    print("\nResumo:", "tudo ok" if not falhas else f"{len(falhas)} falha(s)")
    for f in falhas:
        print(" -", f)
    # uma fonte fora do ar não derruba as outras; o resumo acima mostra o que falhou


if __name__ == "__main__":
    main()
