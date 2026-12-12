"""Carga y validacion del catalogo de platos."""
import csv
from dataclasses import dataclass

from scoring import puntuacion


@dataclass(frozen=True)
class Plato:
    nombre: str
    precio: float          # euros
    calorias: int
    proteinas: int
    fibra: int
    categoria: str
    ingrediente: str       # ingrediente principal
    score: int             # puntuacion nutricional (entero, ver scoring.py)


def cargar_platos(ruta: str) -> list[Plato]:
    platos = []
    with open(ruta, newline="", encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            cal = int(fila["calorias"])
            prot = int(fila["proteinas"])
            fib = int(fila["fibra"])
            platos.append(Plato(
                nombre=fila["nombre"],
                precio=float(fila["precio"]),
                calorias=cal,
                proteinas=prot,
                fibra=fib,
                categoria=fila["categoria"],
                ingrediente=fila["ingrediente_principal"],
                score=puntuacion(cal, prot, fib),
            ))
    if not platos:
        raise ValueError("El CSV no contiene platos")
    return platos
