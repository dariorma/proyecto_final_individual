"""Planificador de menú semanal económico.  Uso: python main.py"""
import os
import time

from algoritmos import cargar_platos, greedy, mochila, planificar

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
K = 14                      # platos a elegir: 7 días x (comida + cena)
LIMITE_NODOS = 200_000      # corta el backtracking si tarda demasiado
CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "platos.csv")


def mostrar_menu(menu):
    print(f"\n{'Día':<11}{'Comida':<36}{'Cena':<36}{'€':>6}{'kcal':>7}")
    print("-" * 96)
    for d in range(7):
        comida, cena = menu[2 * d], menu[2 * d + 1]
        print(f"{DIAS[d]:<11}{comida['nombre']:<36}{cena['nombre']:<36}"
              f"{comida['precio'] + cena['precio']:>6.2f}{comida['calorias'] + cena['calorias']:>7}")
    print("-" * 96)
    print(f"{'TOTAL':<83}{sum(p['precio'] for p in menu):>6.2f}{sum(p['calorias'] for p in menu):>7}")


def generar(platos, presupuesto):
    candidatos = list(platos)
    while len(candidatos) >= K:
        elegidos = mochila(candidatos, presupuesto, K)
        if elegidos is None:
            print("Con ese presupuesto no se puede completar el menú. Prueba a subirlo.")
            return
        menu, nodos = planificar(elegidos, limite=LIMITE_NODOS)
        if menu:
            print(f"Menú encontrado ({nodos} nodos explorados)")
            mostrar_menu(menu)
            return
        # No hay forma de ordenar estos platos: quitamos el de menos puntos
        # de la categoría más repetida y volvemos a lanzar la mochila.
        categorias = [p["categoria"] for p in elegidos]
        repetida = max(set(categorias), key=categorias.count)
        peor = min((p for p in elegidos if p["categoria"] == repetida), key=lambda p: p["puntos"])
        print(f"Sin calendario válido, se descarta '{peor['nombre']}' y se repite la mochila")
        candidatos.remove(peor)
    print("No quedan platos suficientes para completar el menú.")


def comparar(platos, presupuesto):
    t = time.perf_counter()
    g = greedy(platos, presupuesto, K)
    t_greedy = time.perf_counter() - t
    t = time.perf_counter()
    m = mochila(platos, presupuesto, K)
    t_mochila = time.perf_counter() - t

    print(f"\n{'Algoritmo':<12}{'Platos':>8}{'Puntos':>9}{'Gasto (€)':>11}{'Tiempo (ms)':>13}")
    print("-" * 53)
    print(f"{'Greedy':<12}{len(g):>8}{sum(p['puntos'] for p in g):>9}"
          f"{sum(p['precio'] for p in g):>11.2f}{t_greedy * 1000:>13.2f}")
    if m is None:
        print("La mochila no tiene solución con ese presupuesto.")
        return
    print(f"{'Mochila':<12}{len(m):>8}{sum(p['puntos'] for p in m):>9}"
          f"{sum(p['precio'] for p in m):>11.2f}{t_mochila * 1000:>13.2f}")


def main():
    platos = cargar_platos(CSV)
    presupuesto = 40.0

    while True:
        print(f"\n=== Menú semanal económico (presupuesto: {presupuesto:.2f} €) ===")
        print("1. Generar menú semanal")
        print("2. Cambiar presupuesto")
        print("3. Comparar voraz y mochila")
        print("0. Salir")
        opcion = input("Elige una opción: ").strip()

        if opcion == "1":
            generar(platos, presupuesto)
        elif opcion == "2":
            try:
                presupuesto = float(input("Nuevo presupuesto en €: ").replace(",", "."))
            except ValueError:
                print("Escribe un número.")
        elif opcion == "3":
            comparar(platos, presupuesto)
        elif opcion == "0":
            break
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()
