import random
from searchEina import *
from bissecion import bissecion


# ---------------- Paso 2: generar experimentos ----------------

def estado_inicial_aleatorio():
    """Devuelve una colocacion aleatoria de las fichas 0..8."""
    estado = list(range(9))     # [0, 1, 2, ..., 8]
    random.shuffle(estado)      # las desordena al azar
    return tuple(estado)


def estado_final_aleatorio(inicial, d):
    """Devuelve un estado final cuya solucion optima desde 'inicial'
    cuesta exactamente d movimientos."""
    puzzle = EightPuzzle(inicial)
    while True:
        # 1. Dar d pasos aleatorios sin repetir estados
        estado = inicial
        visitados = {inicial}
        for paso in range(d):
            siguientes = []
            for accion in puzzle.actions(estado):
                nuevo = puzzle.result(estado, accion)
                if nuevo not in visitados:
                    siguientes.append(nuevo)
            if len(siguientes) == 0:    # sin salida: se repite el intento
                break
            estado = random.choice(siguientes)
            visitados.add(estado)

        # 2. Comprobar que la solucion optima cuesta exactamente d
        #    (A* con Manhattan siempre encuentra la optima)
        problema = EightPuzzle(inicial, estado)
        nodo, m = astar_search(problema, problema.h2)
        if m["Profundidad"] == d:
            return estado
        # si no, el bucle vuelve a intentarlo


# ---------------- Configuracion ----------------

N_EXPERIMENTOS = 100
D_INICIAL = 2
D_FINAL = 20

# Profundidad maxima a la que se ejecuta cada algoritmo (a partir de ahi: ---)
MAX_D = {"BFS": 20, "IDS": 10, "A*h1": 24, "A*h2": 24}


# ---------------- Algoritmos ----------------

def bfs(problema):
    return breadth_first_graph_search(problema)


def ids(problema):
    return iterative_deepening_search(problema)


def astar_h1(problema):
    return astar_search(problema, problema.h)


def astar_h2(problema):
    return astar_search(problema, problema.h2)


algoritmos = [("BFS", bfs), ("IDS", ids), ("A*h1", astar_h1), ("A*h2", astar_h2)]


# ---------------- Tabla ----------------

print("-" * 90)
print("||    ||" + "Nodos Generados".center(39) + "||" + "b*".center(39) + "||")
print("-" * 90)
print("||   d||" + "".join(f"{nombre:>9}|" for nombre, f in algoritmos)
      + "|" + "".join(f"{nombre:>9}|" for nombre, f in algoritmos) + "|")
print("-" * 90)

for d in range(D_INICIAL, D_FINAL + 1):
    # 1. Generar los experimentos de esta profundidad
    experimentos = []
    for k in range(N_EXPERIMENTOS):
        inicial = estado_inicial_aleatorio()
        final = estado_final_aleatorio(inicial, d)
        experimentos.append((inicial, final))

    # 2. Ejecutar cada algoritmo en todos los experimentos
    medias = []
    bs = []
    for nombre, algoritmo in algoritmos:
        if d > MAX_D[nombre]:
            medias.append("---")
            bs.append("---")
            continue
        total = 0
        fallo = False
        for inicial, final in experimentos:
            nodo, m = algoritmo(EightPuzzle(inicial, final))
            if m["Error"] != 0:
                fallo = True
            total += m["Generados"]
        if fallo:
            medias.append("---")
            bs.append("---")
        else:
            media = total / N_EXPERIMENTOS
            medias.append(str(round(media)))
            bs.append(f"{bissecion(1.0001, 4, 0.0001, d, media):.2f}")

    # 3. Imprimir la fila
    print(f"||{d:>4}||" + "".join(f"{x:>9}|" for x in medias)
          + "|" + "".join(f"{x:>9}|" for x in bs) + "|", flush=True)

print("-" * 90)
print("NOTAS: A*h1 = fichas descolocadas, A*h2 = Manhattan.")
print("Media de", N_EXPERIMENTOS, "experimentos por profundidad.")
