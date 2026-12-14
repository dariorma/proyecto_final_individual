import csv


def cargar_platos(ruta):
    platos = []
    with open(ruta, encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            platos.append({
                "nombre": fila["nombre"],
                "precio": float(fila["precio"]),
                "coste": round(float(fila["precio"]) * 10),   # precio en décimas de euro (entero)
                "calorias": int(fila["calorias"]),
                "categoria": fila["categoria"],
                "ingrediente": fila["ingrediente_principal"],
                "puntos": 4 * int(fila["proteinas"]) + 3 * int(fila["fibra"]),
            })
    return platos


# Greedy
def greedy(platos, presupuesto, k):
    B = round(presupuesto * 10)
    ordenados = sorted(platos, key=lambda p: p["puntos"] / p["coste"], reverse=True)
    elegidos = []
    gasto = 0
    for p in ordenados:
        if len(elegidos) == k:
            break
        if gasto + p["coste"] <= B:
            elegidos.append(p)
            gasto += p["coste"]
    return elegidos


# Mochila
def mochila(platos, presupuesto, k):
    n = len(platos)
    B = round(presupuesto * 10)
    dp = [[[-1] * (B + 1) for _ in range(k + 1)] for _ in range(n + 1)]
    for b in range(B + 1):
        dp[0][0][b] = 0

    for i in range(1, n + 1):
        coste = platos[i - 1]["coste"]
        puntos = platos[i - 1]["puntos"]
        for j in range(k + 1):
            for b in range(B + 1):
                dp[i][j][b] = dp[i - 1][j][b]                     
                if j > 0 and b >= coste and dp[i - 1][j - 1][b - coste] != -1:
                    cogerlo = dp[i - 1][j - 1][b - coste] + puntos  # sí lo cojo
                    dp[i][j][b] = max(dp[i][j][b], cogerlo)

    if dp[n][k][B] == -1:
        return None

    elegidos = []
    j, b = k, B
    for i in range(n, 0, -1):
        if dp[i][j][b] != dp[i - 1][j][b]:
            elegidos.append(platos[i - 1])
            b -= platos[i - 1]["coste"]
            j -= 1
    return elegidos


# Backtracking
def se_puede_poner(menu, plato, cal_min, cal_max):
    """Comprueba si `plato` puede ir en la siguiente franja del menú.

    Franjas: 0 = comida del día 1, 1 = cena del día 1, 2 = comida del día 2...
    """
    if menu and menu[-1]["ingrediente"] == plato["ingrediente"]:
        return False                                  
    if len(menu) % 2 == 1:                            
        comida = menu[-1]
        if comida["categoria"] == plato["categoria"]:
            return False                              
        total = comida["calorias"] + plato["calorias"]
        if total < cal_min or total > cal_max:
            return False                             
    return True


def menu_valido(menu, cal_min, cal_max):
    """Comprueba un menú completo (solo se usa en la versión sin poda)."""
    return all(se_puede_poner(menu[:i], menu[i], cal_min, cal_max) for i in range(len(menu)))


def planificar(platos, cal_min=1000, cal_max=1900, poda=True, limite=None):
    
    menu = []
    usados = [False] * len(platos)
    nodos = [0]                     
    def colocar():
        if len(menu) == len(platos):
            return poda or menu_valido(menu, cal_min, cal_max)
        for i, plato in enumerate(platos):
            if usados[i]:
                continue
            nodos[0] += 1
            if limite and nodos[0] > limite:
                return False
            if poda and not se_puede_poner(menu, plato, cal_min, cal_max):
                continue             
            usados[i] = True
            menu.append(plato)
            if colocar():
                return True
            usados[i] = False        
            menu.pop()
        return False

    if colocar():
        return list(menu), nodos[0]
    return None, nodos[0]
