"""Experimentos de eficiencia.  Uso: python benchmark.py  (las gráficas necesitan matplotlib)"""
import random
import time

from algoritmos import cargar_platos, greedy, mochila, planificar

random.seed(1)


def platos_aleatorios(n):
    """Catálogo inventado de n platos para probar con tamaños grandes."""
    platos = []
    for i in range(n):
        precio = round(random.uniform(1.2, 6.0), 1)
        platos.append({"nombre": f"plato{i}", "precio": precio, "coste": round(precio * 10),
                       "puntos": random.randint(40, 200)})
    return platos


def tiempo(funcion, *args, **kwargs):
    t = time.perf_counter()
    resultado = funcion(*args, **kwargs)
    return resultado, (time.perf_counter() - t) * 1000    # milisegundos


def greedy_vs_mochila():
    print("== Greedy vs mochila (presupuesto 40 €, 14 platos) ==")
    print(f"{'n':>5}{'t greedy':>11}{'t mochila':>11}{'pts greedy':>12}{'pts mochila':>13}")
    filas = []
    for n in (30, 60, 120, 240):
        platos = platos_aleatorios(n)
        g, t_g = tiempo(greedy, platos, 40, 14)
        m, t_m = tiempo(mochila, platos, 40, 14)
        p_g = sum(p["puntos"] for p in g)
        p_m = sum(p["puntos"] for p in m) if m else 0
        filas.append((n, t_g, t_m))
        print(f"{n:>5}{t_g:>9.2f}ms{t_m:>9.1f}ms{p_g:>12}{p_m:>13}")
    return filas


def con_y_sin_poda():
    print("\n== Backtracking con y sin poda (nodos hasta la primera solución) ==")
    print("(caso difícil: la mitad de los platos son de carne y están al principio)")
    print(f"{'platos':>7}{'con poda':>12}{'sin poda':>12}")
    platos = cargar_platos("platos.csv")
    carne = [p for p in platos if p["categoria"] == "carne"]
    otros = [p for p in platos if p["categoria"] != "carne" and p["ingrediente"] != "pollo"]
    filas = []
    for n in (4, 6, 8, 10, 12):
        sub = carne[:n // 2] + otros[:n - n // 2]
        _, nodos_con = planificar(sub, cal_min=0, cal_max=10**6, poda=True)
        menu, nodos_sin = planificar(sub, cal_min=0, cal_max=10**6, poda=False, limite=3_000_000)
        filas.append((n, nodos_con, nodos_sin))
        print(f"{n:>7}{nodos_con:>12}{str(nodos_sin) + ('' if menu else '+'):>12}")
    print("('+' = se llegó al límite de nodos sin encontrar solución)")
    return filas


def graficas(f1, f2):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("\n(matplotlib no está instalado: no se generan gráficas)")
        return
    plt.figure()
    plt.plot([f[0] for f in f1], [f[1] for f in f1], "o-", label="Greedy")
    plt.plot([f[0] for f in f1], [f[2] for f in f1], "s-", label="Mochila")
    plt.xlabel("Número de platos (n)"); plt.ylabel("Tiempo (ms)"); plt.legend()
    plt.savefig("docs/grafica_tiempos.png")

    plt.figure()
    plt.semilogy([f[0] for f in f2], [f[1] for f in f2], "o-", label="Con poda")
    plt.semilogy([f[0] for f in f2], [f[2] for f in f2], "s-", label="Sin poda")
    plt.xlabel("Platos a colocar"); plt.ylabel("Nodos explorados"); plt.legend()
    plt.savefig("docs/grafica_poda.png")
    print("\nGráficas guardadas en docs/")


if __name__ == "__main__":
    graficas(greedy_vs_mochila(), con_y_sin_poda())
