from searchEina import *

threeSteps = (1, 2, 5, 3, 4, 0, 6, 7, 8)
nineSteps = (1, 4, 2, 7, 5, 8, 3, 0, 6)
thirtySteps = (0, 8, 7, 6, 5, 4, 3, 2, 1)


# DLS necesita el limite como segundo parametro, asi que hacemos dos funciones pequeñas con el limite ya puesto
def dls_3(problema):
    return depth_limited_search(problema, 3)


def dls_9(problema):
    return depth_limited_search(problema, 9)


# Lista de (nombre del estado, estado inicial)
problemas = [("3", threeSteps), ("9", nineSteps), ("30", thirtySteps)]

# Lista de (nombre del algoritmo, funcion de busqueda)
algoritmos = [("BFS-G", breadth_first_graph_search),
              ("BFS-T", breadth_first_tree_search),
              ("DFS-G", depth_first_graph_search),
              ("DFS-T", depth_first_tree_search),
              ("DLS-3", dls_3),
              ("DLS-9", dls_9),
              ("IDS", iterative_deepening_search),
              ("UCS", uniform_cost_search)]

# Cabecera de la tabla
print(f"{'Problema':>10}|{'Profundidad':>12}|{'Expand':>9}|{'Q.size':>8}|{'MaxQS':>8}|{'Tiempo':>10}|{'Generados':>10}")

for pasos, estado in problemas:
    for nombre, algoritmo in algoritmos:
        nodo, m = algoritmo(EightPuzzle(estado))
        fila = nombre + "-" + pasos

        if m["Error"] == 0:
            print(f"{fila:>10}|{m['Profundidad']:>12}|{m['Expandidos']:>9}|{m['Q.size']:>8}|"
                  f"{m['MaxQS']:>8}|{m['Tiempo']:>10.4f}|{m['Generados']:>10}")
        else:
            error = "(" + str(m["Error"]) + ")"
            print(f"{fila:>10}|{'---':>12}|{'---':>9}|{'---':>8}|{'---':>8}|{'---':>10}|{error:>10}")

print()
print("NOTAS:")
print(" (1) Supera el tiempo maximo (" + str(TIEMPO_MAX) + " s)")
print(" (2) Supera la memoria: mas de " + str(FRONTERA_MAX) + " nodos en la frontera")
print(" (3) No encuentra la solucion dentro del limite de profundidad")
