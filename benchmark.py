"""Experimentos para el analisis de eficiencia.

Uso:  python benchmark.py
Genera tablas por consola y, si hay matplotlib, graficas PNG en docs/.
"""
import os
import random
import sys
import time

from dataset import Plato, cargar_platos          # noqa: E402
from greedy import greedy                          # noqa: E402
from knapsack import mochila                       # noqa: E402
from scheduler import planificar                   # noqa: E402
from scoring import puntuacion                     # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(AQUI, "docs")
CSV = os.path.join(AQUI, "platos.csv")


def platos_sinteticos(n, semilla=1):
    """Genera n platos aleatorios para probar con catalogos grandes."""
    rnd = random.Random(semilla)
    ingredientes = [f"ing{i}" for i in range(15)]
    res = []
    for i in range(n):
        cal, prot, fib = rnd.randint(300, 900), rnd.randint(10, 45), rnd.randint(1, 16)
        res.append(Plato(f"plato{i}", round(rnd.uniform(1.2, 6.0), 1), cal, prot, fib,
                         "x", rnd.choice(ingredientes), puntuacion(cal, prot, fib)))
    return res


def medir(f, *a, **kw):
    t = time.perf_counter()
    r = f(*a, **kw)
    return r, time.perf_counter() - t


def exp_greedy_vs_dp(presupuesto=40.0, k=14):
    print("\n== Greedy vs Mochila DP ==")
    print("(columna 'platos': cuantos platos consigue meter el greedy; la DP siempre fuerza k)")
    print(f"{'n':>5}{'t greedy (ms)':>16}{'t DP (ms)':>12}{'punt greedy':>13}{'platos':>8}{'punt DP':>10}{'mejora %':>10}")
    filas = []
    for n in (30, 60, 120, 240):
        platos = platos_sinteticos(n)
        g, tg = medir(greedy, platos, presupuesto, k)
        res, td = medir(mochila, platos, presupuesto, k)
        pg = sum(p.score for p in g)
        pd = res[1] if res else 0
        mejora = 100 * (pd - pg) / pg if pg else 0
        filas.append((n, tg * 1000, td * 1000, pg, pd))
        print(f"{n:>5}{tg*1000:>16.3f}{td*1000:>12.1f}{pg:>13}{len(g):>8}{pd:>10}{mejora:>10.1f}")
    return filas


def exp_poda(limite=3_000_000):
    print("\n== Backtracking con y sin poda (nodos hasta la primera solucion) ==")
    print("(caso dificil: la mitad de los platos comparten ingrediente y estan al principio)")
    print(f"{'franjas':>8}{'nodos con poda':>16}{'nodos sin poda':>16}{'t con (ms)':>12}{'t sin (ms)':>12}")
    platos = cargar_platos(CSV)
    repetidos = [p for p in platos if p.ingrediente == "pollo"]
    vistos, distintos = set(), []
    for p in platos:
        if p.ingrediente != "pollo" and p.ingrediente not in vistos:
            vistos.add(p.ingrediente)
            distintos.append(p)
    filas = []
    for franjas in (4, 6, 8, 10):
        sub = repetidos[:franjas // 2] + distintos[:franjas - franjas // 2]
        con, tc = medir(planificar, sub, cal_min=0, cal_max=10**6, poda=True)
        sin, ts = medir(planificar, sub, cal_min=0, cal_max=10**6, poda=False, limite_nodos=limite)
        sin_txt = f"{sin.nodos}" + ("" if sin.horario else "+")
        filas.append((franjas, con.nodos, sin.nodos))
        print(f"{franjas:>8}{con.nodos:>16}{sin_txt:>16}{tc*1000:>12.2f}{ts*1000:>12.1f}")
    return filas


def graficas(f1, f2):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("\n(matplotlib no instalado: se omiten las graficas)")
        return
    os.makedirs(DOCS, exist_ok=True)

    plt.figure(figsize=(6, 4))
    plt.plot([f[0] for f in f1], [f[1] for f in f1], "o-", label="Greedy")
    plt.plot([f[0] for f in f1], [f[2] for f in f1], "s-", label="Mochila DP")
    plt.xlabel("Numero de platos (n)"); plt.ylabel("Tiempo (ms)"); plt.legend()
    plt.title("Tiempo de ejecucion"); plt.tight_layout()
    plt.savefig(os.path.join(DOCS, "grafica_tiempos.png"), dpi=150); plt.close()

    plt.figure(figsize=(6, 4))
    x = range(len(f1))
    plt.bar([i - 0.2 for i in x], [f[3] for f in f1], 0.4, label="Greedy")
    plt.bar([i + 0.2 for i in x], [f[4] for f in f1], 0.4, label="Mochila DP")
    plt.xticks(list(x), [f[0] for f in f1]); plt.xlabel("Numero de platos (n)")
    plt.ylabel("Puntuacion nutricional"); plt.legend()
    plt.title("Calidad de la solucion"); plt.tight_layout()
    plt.savefig(os.path.join(DOCS, "grafica_puntuacion.png"), dpi=150); plt.close()

    plt.figure(figsize=(6, 4))
    plt.semilogy([f[0] for f in f2], [f[1] for f in f2], "o-", label="Con poda")
    plt.semilogy([f[0] for f in f2], [f[2] for f in f2], "s-", label="Sin poda")
    plt.xlabel("Franjas a planificar"); plt.ylabel("Nodos explorados (log)"); plt.legend()
    plt.title("Efecto de la poda"); plt.tight_layout()
    plt.savefig(os.path.join(DOCS, "grafica_poda.png"), dpi=150); plt.close()
    print(f"\nGraficas guardadas en {os.path.abspath(DOCS)}")


if __name__ == "__main__":
    graficas(exp_greedy_vs_dp(), exp_poda())
