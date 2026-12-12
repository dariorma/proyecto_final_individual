"""Fase 0: algoritmo voraz (linea base)."""
from dataset import Plato


def greedy(platos: list[Plato], presupuesto: float, k: int) -> list[Plato]:
    """Ordena por puntuacion/precio y va cogiendo platos mientras quepan.

    Coste: O(n log n) por la ordenacion. Es rapido pero NO garantiza el optimo:
    un plato "muy rentable" puede consumir presupuesto que daria mas
    puntuacion repartido de otra forma.
    """
    orden = sorted(platos, key=lambda p: p.score / p.precio, reverse=True)
    elegidos, gasto = [], 0.0
    for p in orden:
        if len(elegidos) == k:
            break
        if gasto + p.precio <= presupuesto + 1e-9:
            elegidos.append(p)
            gasto += p.precio
    return elegidos
