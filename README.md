# Planificador de menu semanal economico

Proyecto de Estructura de Datos y Algoritmos. Dado un presupuesto semanal y un
catalogo de platos (`platos.csv`), genera un menu de 7 dias (comida y cena)
que maximiza la puntuacion nutricional sin pasarse del presupuesto y sin
repetir ingrediente principal en franjas consecutivas.

## Algoritmos
| Fase | Algoritmo | Fichero | Coste |
|---|---|---|---|
| 0 | Greedy (puntuacion/precio) - linea base | `greedy.py` | O(n log n) |
| 1 | Mochila 0/1 con exactamente k objetos (prog. dinamica) | `knapsack.py` | O(n·k·B) |
| 2 | Backtracking con poda | `scheduler.py` | O(m!) peor caso, m = 14 |

## Uso
```bash
python main.py --presupuesto 40     # genera el menu semanal
python benchmark.py                 # tablas de eficiencia y graficas en docs/
```
Requisitos: Python 3.10+ (matplotlib solo para las graficas: `pip install matplotlib`).

## Archivos
| Archivo | Contenido |
|---|---|
| `main.py` | Programa principal (linea de comandos) |
| `dataset.py` | Carga del CSV y clase `Plato` |
| `scoring.py` | Funcion de puntuacion nutricional |
| `greedy.py` | Algoritmo voraz (linea base) |
| `knapsack.py` | Mochila con programacion dinamica |
| `scheduler.py` | Backtracking con poda |
| `benchmark.py` | Experimentos de eficiencia |
| `platos.csv` | Catalogo de 55 platos |
| `docs/` | Graficas para la memoria |
