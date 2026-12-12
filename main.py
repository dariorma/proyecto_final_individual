"""Planificador de menú semanal económico (menú interactivo).

Uso:  python main.py
"""
import os
import time
from collections import Counter
from dataclasses import dataclass, field

from dataset import cargar_platos
from greedy import greedy
from knapsack import mochila
from scheduler import planificar

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
TURNOS = 2  # comida y cena
LIMITE_NODOS = 2_000_000  # corta el backtracking si tarda demasiado
MAX_REINTENTOS = 8        # veces que se repite la mochila si no hay calendario
RUTA_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "platos.csv")


@dataclass
class Ajustes:
    """Parámetros que el usuario puede cambiar desde el menú."""
    presupuesto: float = 40.0
    dias: int = 7
    cal_min: int = 1000
    cal_max: int = 1900
    excluidos: set = field(default_factory=set)   # ingredientes que no se quieren


# ----------------------------------------------------------------- utilidades
def pedir_numero(texto, tipo=float, minimo=None, maximo=None):
    """Pide un número por teclado. Devuelve None si el usuario pulsa Enter."""
    while True:
        s = input(texto).strip().replace(",", ".")
        if s == "":
            return None
        try:
            v = tipo(s)
        except ValueError:
            print("  Valor no válido, escribe un número.")
            continue
        if (minimo is not None and v < minimo) or (maximo is not None and v > maximo):
            if minimo is not None and maximo is not None:
                print(f"  Tiene que estar entre {minimo} y {maximo}.")
            elif minimo is not None:
                print(f"  Tiene que ser como mínimo {minimo}.")
            else:
                print(f"  Tiene que ser como máximo {maximo}.")
            continue
        return v


def plato_a_excluir(elegidos):
    """Si el backtracking no encuentra calendario: quita el plato de menor
    puntuación del ingrediente más repetido y se repite la mochila."""
    ingrediente, _ = Counter(p.ingrediente for p in elegidos).most_common(1)[0]
    return min((p for p in elegidos if p.ingrediente == ingrediente), key=lambda p: p.score)


def disponibles(platos, aj):
    return [p for p in platos if p.ingrediente not in aj.excluidos]


def mostrar_ajustes(aj):
    excl = ", ".join(sorted(aj.excluidos)) if aj.excluidos else "ninguno"
    print("\n" + "=" * 60)
    print("   PLANIFICADOR DE MENÚ SEMANAL ECONÓMICO")
    print("=" * 60)
    print(f" Presupuesto: {aj.presupuesto:.2f} € | Días: {aj.dias} | "
          f"Calorías/día: {aj.cal_min}-{aj.cal_max}")
    print(f" Ingredientes excluidos: {excl}")


def mostrar_menu(horario):
    print(f"\n{'Día':<11}{'Comida':<36}{'Cena':<36}{'€':>6}{'kcal':>7}")
    print("-" * 96)
    for d in range(len(horario) // TURNOS):
        f = horario[d * TURNOS:(d + 1) * TURNOS]
        print(f"{DIAS[d]:<11}{f[0].nombre:<36}{f[1].nombre:<36}"
              f"{sum(p.precio for p in f):>6.2f}{sum(p.calorias for p in f):>7}")
    print("-" * 96)
    print(f"{'TOTAL':<83}{sum(p.precio for p in horario):>6.2f}"
          f"{sum(p.calorias for p in horario):>7}")


# ------------------------------------------------------------------ opciones
def opcion_generar(platos, aj):
    k = aj.dias * TURNOS
    candidatos = disponibles(platos, aj)
    if len(candidatos) < k:
        print(f"\nSolo hay {len(candidatos)} platos disponibles y se necesitan {k}. "
              "Quita alguna exclusión.")
        return

    for intento in range(MAX_REINTENTOS + 1):
        t = time.perf_counter()
        res = mochila(candidatos, aj.presupuesto, k)
        t_m = time.perf_counter() - t
        if res is None:
            print("\nNo se ha podido construir un menú con esas restricciones "
                  "(prueba a subir el presupuesto o quitar exclusiones).")
            return
        elegidos, valor = res
        print(f"\n[Mochila]   {k} platos | puntuación {valor} | "
              f"{sum(p.precio for p in elegidos):.2f} € | {t_m * 1000:.1f} ms")

        t = time.perf_counter()
        r = planificar(elegidos, turnos=TURNOS, cal_min=aj.cal_min, cal_max=aj.cal_max,
                       limite_nodos=LIMITE_NODOS)
        t_b = time.perf_counter() - t
        if r.horario:
            print(f"[Backtrack] calendario encontrado | {r.nodos} nodos | {t_b * 1000:.2f} ms")
            mostrar_menu(r.horario)
            return
        quitar = plato_a_excluir(elegidos)
        print(f"[Backtrack] sin calendario válido o búsqueda demasiado larga ({r.nodos} nodos); "
              f"se excluye '{quitar.nombre}' y se repite la mochila")
        candidatos.remove(quitar)
        if len(candidatos) < k:
            print("\nNo quedan platos suficientes para completar el menú.")
            return

    print("\nNo se ha encontrado un calendario que cumpla las restricciones. "
          "Prueba a ampliar el rango de calorías diarias.")


def opcion_presupuesto(aj):
    v = pedir_numero(f"Nuevo presupuesto semanal en € (actual {aj.presupuesto:.2f}, "
                     "Enter para no cambiar): ", float, minimo=1)
    if v is not None:
        aj.presupuesto = v


def opcion_dias(aj):
    v = pedir_numero(f"Número de días a planificar, 1-7 (actual {aj.dias}): ", int, 1, 7)
    if v is not None:
        aj.dias = v


def opcion_calorias(aj):
    mn = pedir_numero(f"Calorías mínimas al día (actual {aj.cal_min}): ", int, minimo=0)
    mx = pedir_numero(f"Calorías máximas al día (actual {aj.cal_max}): ", int, minimo=0)
    nuevo_min = mn if mn is not None else aj.cal_min
    nuevo_max = mx if mx is not None else aj.cal_max
    if nuevo_min > nuevo_max:
        print("  El mínimo no puede ser mayor que el máximo; no se ha cambiado nada.")
        return
    aj.cal_min, aj.cal_max = nuevo_min, nuevo_max


def opcion_excluir(platos, aj):
    todos = sorted({p.ingrediente for p in platos})
    print("\nIngredientes principales disponibles:")
    print("  " + ", ".join(todos))
    print(f"Excluidos ahora: {', '.join(sorted(aj.excluidos)) or 'ninguno'}")
    s = input("Escribe los ingredientes a excluir separados por comas "
              "(Enter = quitar todas las exclusiones): ").strip().lower()
    if not s:
        aj.excluidos.clear()
        return
    nuevos = {x.strip() for x in s.split(",") if x.strip()}
    desconocidos = nuevos - set(todos)
    if desconocidos:
        print(f"  Ignorados (no existen): {', '.join(sorted(desconocidos))}")
    aj.excluidos = nuevos & set(todos)


def opcion_comparar(platos, aj):
    k = aj.dias * TURNOS
    candidatos = disponibles(platos, aj)

    t = time.perf_counter()
    g = greedy(candidatos, aj.presupuesto, k)
    t_g = time.perf_counter() - t
    t = time.perf_counter()
    res = mochila(candidatos, aj.presupuesto, k)
    t_m = time.perf_counter() - t

    print(f"\n{'Algoritmo':<12}{'Platos':>8}{'Puntuación':>12}{'Gasto (€)':>11}{'Tiempo (ms)':>13}")
    print("-" * 56)
    print(f"{'Greedy':<12}{len(g):>8}{sum(p.score for p in g):>12}"
          f"{sum(p.precio for p in g):>11.2f}{t_g * 1000:>13.3f}")
    if res is None:
        print(f"{'Mochila DP':<12}  sin solución con {k} platos y este presupuesto")
        return
    elegidos, valor = res
    print(f"{'Mochila DP':<12}{len(elegidos):>8}{valor:>12}"
          f"{sum(p.precio for p in elegidos):>11.2f}{t_m * 1000:>13.3f}")
    pg = sum(p.score for p in g)
    if pg and len(g) == k:
        print(f"\nLa mochila mejora al greedy un {100 * (valor - pg) / pg:.1f} %.")
    elif len(g) < k:
        print(f"\nEl greedy solo ha conseguido meter {len(g)} de {k} platos.")


def opcion_catalogo(platos, aj):
    print(f"\n{'Plato':<36}{'€':>6}{'kcal':>7}{'prot':>6}{'fibra':>7}{'punt.':>7}  Ingrediente")
    print("-" * 85)
    for p in sorted(platos, key=lambda p: p.categoria):
        marca = "  (excluido)" if p.ingrediente in aj.excluidos else ""
        print(f"{p.nombre:<36}{p.precio:>6.2f}{p.calorias:>7}{p.proteinas:>6}"
              f"{p.fibra:>7}{p.score:>7}  {p.ingrediente}{marca}")


# ---------------------------------------------------------------------- main
def main():
    platos = cargar_platos(RUTA_CSV)
    aj = Ajustes()

    while True:
        mostrar_ajustes(aj)
        print("""
  1. Generar menú semanal
  2. Cambiar presupuesto
  3. Cambiar número de días
  4. Cambiar rango de calorías diarias
  5. Excluir ingredientes
  6. Comparar Greedy vs Mochila
  7. Ver catálogo de platos
  0. Salir
""")
        op = input("Elige una opción: ").strip()
        if op == "1":
            opcion_generar(platos, aj)
        elif op == "2":
            opcion_presupuesto(aj)
        elif op == "3":
            opcion_dias(aj)
        elif op == "4":
            opcion_calorias(aj)
        elif op == "5":
            opcion_excluir(platos, aj)
        elif op == "6":
            opcion_comparar(platos, aj)
        elif op == "7":
            opcion_catalogo(platos, aj)
        elif op == "0":
            break
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()
