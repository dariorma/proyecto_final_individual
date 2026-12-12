"""Fase 1: mochila 0/1 con exactamente k objetos (programacion dinamica)."""
from math import ceil

from dataset import Plato

NEG = -10**9  # "imposible"


def mochila(platos: list[Plato], presupuesto: float, k: int, paso: float = 0.10):
    """Elige exactamente k platos que maximicen la puntuacion sin pasar del
    presupuesto.

    dp[i][j][b] = mejor puntuacion usando los i primeros platos, eligiendo
                  exactamente j de ellos, con coste total <= b (en "pasos").

    Recurrencia (plato i con coste c y puntuacion s):
        dp[i][j][b] = max( dp[i-1][j][b],                # no lo cojo
                           dp[i-1][j-1][b-c] + s )       # lo cojo (si b >= c)

    Los precios se redondean HACIA ARRIBA a multiplos de `paso`, asi el
    presupuesto real nunca se supera.

    Coste temporal y espacial: O(n * k * B), con B = presupuesto / paso.
    Devuelve (platos_elegidos, puntuacion_total) o None si no hay solucion.
    """
    n = len(platos)
    B = int(presupuesto / paso + 1e-9)
    costes = [ceil(round(p.precio / paso, 6)) for p in platos]

    dp = [[[NEG] * (B + 1) for _ in range(k + 1)] for _ in range(n + 1)]
    for b in range(B + 1):
        dp[0][0][b] = 0

    for i in range(1, n + 1):
        c, s = costes[i - 1], platos[i - 1].score
        for j in range(k + 1):
            for b in range(B + 1):
                mejor = dp[i - 1][j][b]                       # no lo cojo
                if j > 0 and b >= c and dp[i - 1][j - 1][b - c] > NEG:
                    mejor = max(mejor, dp[i - 1][j - 1][b - c] + s)  # lo cojo
                dp[i][j][b] = mejor

    if dp[n][k][B] <= NEG:
        return None

    # Reconstruccion: si el valor cambia respecto a la fila anterior, el plato i se cogio.
    elegidos, j, b = [], k, B
    for i in range(n, 0, -1):
        if dp[i][j][b] != dp[i - 1][j][b]:
            elegidos.append(platos[i - 1])
            b -= costes[i - 1]
            j -= 1
    elegidos.reverse()
    return elegidos, dp[n][k][B]
