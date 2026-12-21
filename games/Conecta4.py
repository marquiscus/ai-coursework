import time
from games import *


# Tarea 1: Minimax con corte de profundidad

def minimax_cutoff_search(state, game, d=4, f_eval=None):
    """Minimax que solo mira d jugadas hacia delante.
    Al llegar a profundidad d (o a un estado final) usa f_eval para puntuar.
    Devuelve (mejor_accion, mejor_valor, nodos_visitados)."""

    player = game.to_move(state)                  # MAX es quien mueve ahora
    if f_eval is None:                            # por defecto: utilidad real
        f_eval = lambda s: game.utility(s, player)
    contador = {"nodos": 0}                       # nodos visitados

    def corte(s, depth):
        """Se para al llegar a profundidad d o si la partida ha terminado."""
        return depth >= d or game.terminal_test(s)

    def max_value(s, depth):
        contador["nodos"] += 1
        if corte(s, depth):
            return f_eval(s)
        v = -np.inf
        for a in game.actions(s):
            v = max(v, min_value(game.result(s, a), depth + 1))
        return v

    def min_value(s, depth):
        contador["nodos"] += 1
        if corte(s, depth):
            return f_eval(s)
        v = np.inf
        for a in game.actions(s):
            v = min(v, max_value(game.result(s, a), depth + 1))
        return v

    # Raiz: MAX prueba cada accion y se queda con la de mayor valor
    mejor_accion = None
    mejor_valor = -np.inf
    for a in game.actions(state):
        v = min_value(game.result(state, a), 1)   # tras mover MAX, le toca a MIN
        if v > mejor_valor:
            mejor_valor = v
            mejor_accion = a
    return mejor_accion, mejor_valor, contador["nodos"]


# Tarea 2: Poda alfa-beta instrumentada

def alpha_beta_cutoff_search_instrumented(state, game, d=4, cutoff_test=None, eval_fn=None):
    player = game.to_move(state)
    contador = {"nodos": 0, "podas": 0}                           

    def max_value(state, alpha, beta, depth):
        contador["nodos"] += 1                                    
        if cutoff_test(state, depth):
            return eval_fn(state)
        v = -np.inf
        for a in game.actions(state):
            v = max(v, min_value(game.result(state, a), alpha, beta, depth + 1))
            if v >= beta:
                contador["podas"] += 1                            
                return v
            alpha = max(alpha, v)
        return v

    def min_value(state, alpha, beta, depth):
        contador["nodos"] += 1                                    
        if cutoff_test(state, depth):
            return eval_fn(state)
        v = np.inf
        for a in game.actions(state):
            v = min(v, max_value(game.result(state, a), alpha, beta, depth + 1))
            if v <= alpha:
                contador["podas"] += 1                            
                return v
            beta = min(beta, v)
        return v

    # Corte por defecto: profundidad d o estado final
    cutoff_test = (cutoff_test or (lambda state, depth: depth >= d or game.terminal_test(state)))
    eval_fn = eval_fn or (lambda state: game.utility(state, player))
    best_score = -np.inf
    beta = np.inf
    best_action = None
    for a in game.actions(state):
        v = min_value(game.result(state, a), best_score, beta, 1)
        if v > best_score:
            best_score = v
            best_action = a
    return best_action, best_score, contador["nodos"], contador["podas"]  


# Tarea 3: funcion de evaluacion heuristica

# Peso de cada columna (1..6): las centrales (3 y 4) valen mas porque forman
# parte de mas lineas ganadoras. Por ejemplo, en horizontal una ficha de la
# columna 1 solo cabe en 1 grupo de 4, y una de la columna 3 en 3 grupos.
PESOS_COLUMNA = [1, 2, 3, 3, 2, 1]


def eval_conecta4_basica(state, player):
    """Valora un tablero desde el punto de vista de 'player'.
    - Si alguien ya ha ganado: +1000 (gana player) o -1000 (pierde).
    - Si no: suma los pesos de las columnas donde player tiene fichas
      y resta los del rival. Positivo = player controla mejor el centro."""
    if state.utility != 0:                         # partida ganada por alguien
        return 1000 * (state.utility if player == 'X' else -state.utility)
    total = 0
    for (x, y), ficha in state.board.items():      # recorre las fichas puestas
        peso = PESOS_COLUMNA[y - 1]                # y = columna (1..6)
        if ficha == player:
            total += peso
        else:
            total -= peso
    return total


# Tarea 4: experimento comparativo

def experimento_comparativo(d_max=7):
    """Ejecuta Minimax y Alfa-Beta (con corte) sobre el estado inicial de
    ConnectFour para d = 1..d_max y muestra la tabla comparativa."""
    juego = ConnectFour()
    estado = juego.initial
    jugador = juego.to_move(estado)
    f_eval = lambda s: eval_conecta4_basica(s, jugador)

    print("=" * 111)
    print("COMPARATIVA DE RENDIMIENTO: MINIMAX CUTOFF vs PODA ALFA-BETA CUTOFF")
    print("=" * 111)
    print("Profundidad (d) | MM Nodos | MM Tiempo (s) | AB Nodos | AB Podas | AB Tiempo (s) | Ahorro Nodos (%)")
    print("-" * 111)

    for d in range(1, d_max + 1):
        # Minimax
        inicio = time.time()
        accion_mm, valor_mm, nodos_mm = minimax_cutoff_search(estado, juego, d, f_eval)
        tiempo_mm = time.time() - inicio

        # Alfa-Beta
        inicio = time.time()
        accion_ab, valor_ab, nodos_ab, podas_ab = alpha_beta_cutoff_search_instrumented(
            estado, juego, d, eval_fn=f_eval)
        tiempo_ab = time.time() - inicio

        # Porcentaje de nodos que se ahorra Alfa-Beta respecto a Minimax
        ahorro = 100 * (1 - nodos_ab / nodos_mm)

        print(f"{d:<15} | {nodos_mm:<8} | {tiempo_mm:<13.4f} | {nodos_ab:<8} | "
              f"{podas_ab:<8} | {tiempo_ab:<13.4f} | {ahorro:.1f}%")

    print("=" * 111)


# Tarea 5: juego interactivo por consola

def dibujar_tablero(juego, estado):
    """Dibuja el tablero con 'X', 'O' y '.' y los numeros de columna debajo."""
    print("=" * 25)
    for x in range(1, juego.h + 1):                # filas (1 = arriba)
        linea = "|"
        for y in range(1, juego.v + 1):            # columnas
            linea += " " + estado.board.get((x, y), ".") + " |"
        print(linea)
    print("=" * 25)
    print("  " + "   ".join(str(y) for y in range(1, juego.v + 1)))


def play_console_game(d=4):
    """Partida Humano (X) contra IA con Alfa-Beta de profundidad d (O)."""
    juego = ConnectFour()
    estado = juego.initial
    print(f"Iniciando partida interactiva: Humano (X) vs IA Alfa-Beta d={d} (O)...")
    dibujar_tablero(juego, estado)

    while not juego.terminal_test(estado):
        if estado.to_move == 'X':
            # Turno del humano
            acciones = juego.actions(estado)
            columnas = sorted(y for (x, y) in acciones)      # columnas no llenas, ordenadas
            texto = input(f"Turno de X. Elige columna {columnas}: ")
            if not texto.isdigit() or int(texto) not in columnas:
                print("Columna no valida, prueba otra vez.")
                continue                                     # vuelve a preguntar
            columna = int(texto)
            accion = [a for a in acciones if a[1] == columna][0]
        else:
            # Turno de la IA
            print(f"Turno de IA (O) calculando a profundidad d={d}...")
            f_eval = lambda s: eval_conecta4_basica(s, 'O')
            inicio = time.time()
            accion, valor, nodos, podas = alpha_beta_cutoff_search_instrumented(
                estado, juego, d, eval_fn=f_eval)
            tiempo = time.time() - inicio
            print(f">> IA colocó ficha en la columna {accion[1]} "
                  f"(Nodos: {nodos}, Podas: {podas}, Tiempo: {tiempo:.3f}s)")

        estado = juego.result(estado, accion)
        dibujar_tablero(juego, estado)

    # Fin de la partida
    if estado.utility == 1:
        print("¡Has ganado! (X)")
    elif estado.utility == -1:
        print("Gana la IA (O).")
    else:
        print("Empate: el tablero está lleno.")


# PROGRAMA PRINCIPAL

experimento_comparativo(7)

print()
play_console_game(4)
