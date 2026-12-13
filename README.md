# Planificador de menú semanal económico

Proyecto de Estructura de Datos y Algoritmos. Dado un presupuesto semanal y un
catálogo de platos (`platos.csv`), genera un menú de 7 días (comida y cena) que
maximiza la puntuación nutricional sin pasarse del presupuesto.

## Reglas del menú
1. Dos franjas seguidas no pueden tener el mismo ingrediente principal.
2. En un mismo día, comida y cena son de categoría distinta (así hay variedad:
   no se puede comer pollo al curry y cenar pavo al curry).
3. Las calorías de cada día están entre 1000 y 1900.

## Algoritmos
| Fase | Algoritmo | Función | Coste |
|---|---|---|---|
| 0 | Greedy (puntos/precio), línea base | `greedy` | O(n log n) |
| 1 | Mochila 0/1 con exactamente k platos (prog. dinámica) | `mochila` | O(n·k·B) |
| 2 | Backtracking con poda | `planificar` | O(m!) en el peor caso, m = 14 |

## Uso
```bash
python main.py        # menú interactivo
python benchmark.py   # tablas de eficiencia (y gráficas en docs/ si hay matplotlib)
```
Necesita Python 3.8+. `matplotlib` solo hace falta para las gráficas.

## Archivos
- `main.py`: programa principal (menú por consola)
- `algoritmos.py`: carga del CSV, greedy, mochila y backtracking
- `benchmark.py`: experimentos de eficiencia
- `platos.csv`: catálogo de 55 platos
