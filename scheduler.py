"""Fase 2: backtracking para colocar los platos en el calendario."""
from dataclasses import dataclass

from dataset import Plato


class LimiteNodos(Exception):
    pass


@dataclass
class Resultado:
    horario: list[Plato] | None   # lista ordenada por franja (dia0-comida, dia0-cena, ...)
    nodos: int                    # nodos explorados (para el analisis de eficiencia)


def es_valido(horario, turnos=2, cal_min=1000, cal_max=1900) -> bool:
    """Comprueba un calendario completo (se usa en la version SIN poda)."""
    for i in range(1, len(horario)):
        if horario[i].ingrediente == horario[i - 1].ingrediente:
            return False
    for d in range(0, len(horario), turnos):
        total = sum(p.calorias for p in horario[d:d + turnos])
        if not cal_min <= total <= cal_max:
            return False
    return True


def planificar(platos: list[Plato], turnos=2, cal_min=1000, cal_max=1900,
               poda=True, limite_nodos=None) -> Resultado:
    """Asigna cada plato a una franja (dia, turno) cumpliendo:

      R1. Dos franjas consecutivas no comparten ingrediente principal.
      R2. Las calorias de cada dia estan entre cal_min y cal_max.

    poda=True : las restricciones se comprueban al colocar cada plato y se
                descartan ramas enteras antes de explorarlas.
    poda=False: se generan permutaciones y se valida solo al final
                (version ingenua, para comparar en el analisis).
    limite_nodos: corta la busqueda (util para la version sin poda).
    """
    n = len(platos)
    usado = [False] * n
    asign: list[Plato | None] = [None] * n
    nodos = 0

    def compatible(pos: int, p: Plato) -> bool:
        if pos > 0 and asign[pos - 1].ingrediente == p.ingrediente:      # R1
            return False
        inicio_dia = pos - pos % turnos
        parcial = sum(asign[q].calorias for q in range(inicio_dia, pos)) + p.calorias
        if parcial > cal_max:                                            # R2 (parcial)
            return False
        if pos % turnos == turnos - 1 and parcial < cal_min:             # R2 (dia completo)
            return False
        return True

    def bt(pos: int) -> bool:
        nonlocal nodos
        if pos == n:
            return True if poda else es_valido(asign, turnos, cal_min, cal_max)
        for idx in range(n):
            if usado[idx]:
                continue
            nodos += 1
            if limite_nodos and nodos > limite_nodos:
                raise LimiteNodos
            if poda and not compatible(pos, platos[idx]):
                continue                      # PODA: no se explora esta rama
            usado[idx], asign[pos] = True, platos[idx]
            if bt(pos + 1):
                return True
            usado[idx], asign[pos] = False, None   # backtrack
        return False

    try:
        ok = bt(0)
    except LimiteNodos:
        return Resultado(None, nodos)
    return Resultado(list(asign) if ok else None, nodos)
