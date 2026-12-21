import random
from searchEina import *


# Paso 1: el problema para busqueda local

class NQueensLocalSearchProblem(NQueensProblem):
    """N reinas para busqueda local.
    Estado: tupla de N numeros; state[col] = fila de la reina de esa columna.
    El tablero esta siempre completo (una reina en cada columna)."""

    def __init__(self, N=8):
        super().__init__(N)
        # Estado inicial completo: una reina en cada columna, en una fila aleatoria
        self.initial = tuple(random.randrange(N) for col in range(N))
        self.evaluaciones = 0          # contador de llamadas a value()

    def actions(self, state):
        """Los 56 vecinos: mover la reina de una columna a otra fila."""
        acciones = []
        for col in range(self.N):
            for fila in range(self.N):
                if fila != state[col]:
                    acciones.append((col, fila))
        return acciones

    def result(self, state, action):
        """Mueve la reina de la columna col a la fila indicada."""
        col, fila = action
        nuevo = list(state)
        nuevo[col] = fila
        return tuple(nuevo)

    def conflictos(self, state):
        """Numero de parejas de reinas que se atacan (de 0 a 28 con N = 8)."""
        total = 0
        for c1 in range(self.N):
            for c2 in range(c1 + 1, self.N):
                if self.conflict(state[c1], c1, state[c2], c2):
                    total += 1
        return total

    def value(self, state):
        """Funcion de evaluacion: -conflictos (los algoritmos maximizan)."""
        self.evaluaciones += 1
        return -self.conflictos(state)

    def print_board_pretty(self, state):
        """Dibuja el tablero: Q = reina, . = casilla vacia."""
        for fila in range(self.N):
            linea = ""
            for col in range(self.N):
                if state[col] == fila:
                    linea += "Q "
                else:
                    linea += ". "
            print(linea)


# Paso 2: versiones que devuelven el nodo

def hill_climbing_node(problem):
    current = Node(problem.initial)
    while True:
        neighbors = current.expand(problem)
        if not neighbors:
            break
        neighbor = argmax_random_tie(neighbors, key=lambda node: problem.value(node.state))
        if problem.value(neighbor.state) <= problem.value(current.state):
            break
        current = neighbor
    return current                      # antes current.state


def simulated_annealing_node(problem, schedule=exp_schedule()):
    current = Node(problem.initial)
    for t in range(sys.maxsize):
        T = schedule(t)
        if T == 0:
            return current              
        neighbors = current.expand(problem)
        if not neighbors:
            return current              
        next_choice = random.choice(neighbors)
        delta_e = problem.value(next_choice.state) - problem.value(current.state)
        if delta_e > 0 or probability(np.exp(delta_e / T)):
            current = next_choice


# Paso 3: estadisticas de Hill Climbing

def nQueensHillClimbingSearch_Statistics(numExperimentos):
    exitos = 0
    pasos_exito = 0           # suma de pasos de las ejecuciones con exito
    pasos_fallo = 0           # suma de pasos de las ejecuciones fallidas
    evaluaciones = 0          # suma de evaluaciones de todas las ejecuciones

    for i in range(numExperimentos):
        problema = NQueensLocalSearchProblem(8)      # tablero aleatorio nuevo
        nodo = hill_climbing_node(problema)
        evaluaciones += problema.evaluaciones
        if problema.goal_test(nodo.state):
            exitos += 1
            pasos_exito += nodo.path_cost
        else:
            pasos_fallo += nodo.path_cost

    fallos = numExperimentos - exitos
    media_exito = pasos_exito / exitos
    media_fallo = pasos_fallo / fallos
    # Pasos medios hasta encontrar solucion si se repite hasta acertar:
    # en media hay (fallos / exitos) intentos fallidos antes de cada exito
    media_pasos = media_exito + (fallos / exitos) * media_fallo

    print("Resultados de la búsqueda de 8 reinas con Hill Climbing:")
    print("Éxitos:", exitos)
    print("Fallos:", fallos)
    print(f"Porcentaje de éxito: {100 * exitos / numExperimentos:.2f}%")
    print(f"Media de pasos en éxitos: {media_exito:.2f}")
    print(f"Porcentaje de fallos: {100 * fallos / numExperimentos:.2f}%")
    print(f"Media de pasos en fallos: {media_fallo:.2f}")
    print(f"Media de pasos: {media_pasos:.2f}")
    print(f"Evaluaciones promedio: {evaluaciones / numExperimentos:.4f}")


# Paso 4: Random Restart Hill Climbing

def random_restart_hill_climbing(N=8, max_restarts=1000):
    """Repite hill climbing desde tableros aleatorios nuevos hasta encontrar
    una solucion. Devuelve (nodo_solucion, pasos, evaluaciones, intentos),
    sumando los pasos y evaluaciones de TODOS los intentos."""
    pasos = 0
    evaluaciones = 0
    for intento in range(1, max_restarts + 1):
        problema = NQueensLocalSearchProblem(N)      # reinicio: tablero nuevo
        nodo = hill_climbing_node(problema)
        pasos += nodo.path_cost
        evaluaciones += problema.evaluaciones
        if problema.goal_test(nodo.state):
            return nodo, pasos, evaluaciones, intento
    return None, pasos, evaluaciones, max_restarts   # no encontro solucion


def statistics_random_restart(numExperimentos):
    total_pasos = 0
    total_evaluaciones = 0
    total_intentos = 0
    for i in range(numExperimentos):
        nodo, pasos, evaluaciones, intentos = random_restart_hill_climbing()
        total_pasos += pasos
        total_evaluaciones += evaluaciones
        total_intentos += intentos

    media_pasos = total_pasos / numExperimentos
    media_evaluaciones = total_evaluaciones / numExperimentos
    media_intentos = total_intentos / numExperimentos
    # Cada iteracion de hill climbing evalua 58 estados (56 vecinos + 2 el actual).
    # Iteraciones = pasos + 1 iteracion final por intento (la que ve que no mejora).
    esperado = (media_pasos + media_intentos) * 58

    print("Resultados de la búsqueda de 8 reinas con restart Hill Climbing:")
    print(f"Media de pasos: {media_pasos:.2f}")
    print(f"Media de intentos: {media_intentos:.2f}")
    print(f"Media de evaluaciones: {media_evaluaciones:.2f}, debe ser cercano a "
          f"({media_pasos:.3f}+{media_intentos:.2f}) * 58 = {esperado:.2f}.")


# Paso 5: estadisticas de enfriamiento simulado

def statistics_simulated_annealing(numExperimentos, k=20, lam=0.005, limit=1000):
    exitos = 0
    pasos_exito = 0
    pasos_fallo = 0
    evaluaciones = 0
    for i in range(numExperimentos):
        problema = NQueensLocalSearchProblem(8)
        nodo = simulated_annealing_node(problema, exp_schedule(k=k, lam=lam, limit=limit))
        evaluaciones += problema.evaluaciones
        if problema.goal_test(nodo.state):
            exitos += 1
            pasos_exito += nodo.path_cost
        else:
            pasos_fallo += nodo.path_cost

    fallos = numExperimentos - exitos
    media_exito = pasos_exito / exitos
    media_fallo = pasos_fallo / fallos
    media_pasos = media_exito + (fallos / exitos) * media_fallo   # igual que en Hill Climbing

    print(f"=== Estadísticas sobre {numExperimentos} ejecuciones ===")
    print(f"Tasa de éxito (0 conflictos): {100 * exitos / numExperimentos:.2f}%")
    print(f"Media de pasos en éxito: {media_exito:.2f}")
    print(f"Media de pasos en fracaso: {media_fallo:.2f}")
    print(f"Media de pasos: {media_pasos:.2f}")
    print(f"Media de evaluaciones: {evaluaciones / numExperimentos:.2f}")


# Paso 6: algoritmo genetico

def genetic_experiment():
    """Ejecuta una vez el algoritmo genetico con los parametros del enunciado.
    Devuelve (mejor_individuo, evaluaciones, es_solucion)."""
    problem = NQueensLocalSearchProblem(N=8)
    # Maximo de conflictos para N=8 es 28
    max_conflicts = problem.N * (problem.N - 1) // 2
    # Adaptacion del fitness: transforma el valor (-28 a 0) en una escala
    # positiva (0 a 28), requerida por el muestreo por ruleta de select()
    fitness_fn = lambda state: max_conflicts + problem.value(state)
    # Alfabeto de genes posibles [0, 1, 2, 3, 4, 5, 6, 7]
    gene_pool = list(range(problem.N))

    pop = init_population(20, gene_pool, 8)   # 20 individuos de 8 genes
    # f_thres = 28 representa 0 conflictos en 8-Reinas
    result = genetic_algorithm(pop, fitness_fn, gene_pool=gene_pool, f_thres=28,
                               ngen=10000, pmut=0.17)
    return result, problem.evaluaciones, problem.goal_test(result)


def statistics_genetic(numExperimentos):
    total_evaluaciones = 0
    exitos = 0
    for i in range(numExperimentos):
        result, evaluaciones, exito = genetic_experiment()
        total_evaluaciones += evaluaciones
        if exito:
            exitos += 1
        # progreso (se sobrescribe en la misma linea)
        print(f"  experimento {i + 1}/{numExperimentos}...", end="\r", flush=True)
    print(" " * 40, end="\r")      # borra la linea de progreso

    print(f"Media de evaluaciones en {numExperimentos} experimentos: "
          f"{total_evaluaciones / numExperimentos:.2f}")
    print(f"Porcentaje de éxitos en {numExperimentos} experimentos: "
          f"{100 * exitos / numExperimentos:.2f}%")


# PROGRAMA PRINCIPAL

print("===EJEMPLO DE TRAZA. hill_climbing_node con un tablero aleatorio ===")
problema = NQueensLocalSearchProblem(8)
print("Tablero inicial:", problema.initial, "| conflictos:", problema.conflictos(problema.initial))
problema.print_board_pretty(problema.initial)
nodo = hill_climbing_node(problema)
print("Tablero final:", nodo.state, "| conflictos:", problema.conflictos(nodo.state))
problema.print_board_pretty(nodo.state)
print("Es solución:", problema.goal_test(nodo.state), "| Pasos:", nodo.path_cost,
      "| Evaluaciones:", problema.evaluaciones)
print()

print("===EXPERIMENTO 1. nQueens Hill Climbing. Coste medio de pasos en 10000 experimentos ===")
nQueensHillClimbingSearch_Statistics(10000)

print()
print("===EXPERIMENTO 2. Random Restart Hill Climbing. 1 experimento ===")
nodo, pasos, evaluaciones, intentos = random_restart_hill_climbing()
print("Solución encontrada:", nodo.state)
NQueensLocalSearchProblem(8).print_board_pretty(nodo.state)
print("Intentos:", intentos, "| Pasos totales:", pasos, "| Evaluaciones:", evaluaciones)

print()
print("===EXPERIMENTO 3. Random Restart Hill CLimbing. Media de 1000 experimentos ===")
statistics_random_restart(1000)

print()
print("===EXPERIMENTO 4. Mil experimentos enfriamiento simulado ===")
statistics_simulated_annealing(1000, k=20, lam=0.005, limit=1000)

print()
print("===EXPERIMENTO 5. Genéticos 1 experimento ===")
result, evaluaciones, exito = genetic_experiment()
problema = NQueensLocalSearchProblem(8)
problema.print_board_pretty(result)
print("Mejor individuo encontrado:", result)
print("Conflictos del estado:", problema.conflictos(result))
print("Es solución (Is Goal):", exito)
print(f"Algoritmo Genético: {evaluaciones} evaluaciones | Éxito: {exito}")

print()
print("===EXPERIMENTO 6. 100 experimentos GENÉTICOS ===")
statistics_genetic(100)
