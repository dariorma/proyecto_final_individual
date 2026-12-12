"""Funcion de puntuacion nutricional (un unico sitio para cambiarla)."""


def puntuacion(calorias: int, proteinas: int, fibra: int) -> int:
    """Puntuacion entera de un plato.

    Premia proteina y fibra y penaliza los platos de mas de 900 kcal.
    Se devuelve como entero (x10) porque la programacion dinamica de la
    mochila trabaja con valores enteros.
    """
    bruto = 2 * proteinas + 1.5 * fibra
    bruto -= max(0, calorias - 900) / 50
    return max(0, round(bruto * 10))
