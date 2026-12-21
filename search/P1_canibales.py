from searchEina import *

MOVIMIENTOS = {'1C': (1, 0),
               '2C': (2, 0),
               '1C1M': (1, 1),
               '1M': (0, 1),
               '2M': (0, 2)}


class Canibals(Problem):
    def __init__(self, initial=(3, 3, 0, 0, 0), goal=(0, 0, 1, 3, 3)):
        super().__init__(initial, goal)

    def result(self, state, action):
        """Devuelve el estado que resulta de mover el bote con action."""
        c_izq, m_izq, bote, c_der, m_der = state
        c, m = MOVIMIENTOS[action]
        if bote == 0:
            return (c_izq - c, m_izq - m, 1, c_der + c, m_der + m)
        else:
            return (c_izq + c, m_izq + m, 0, c_der - c, m_der - m)

    def es_valido(self, state):
        """Comprueba que no haya numeros negativos y que nadie se coma a nadie."""
        c_izq, m_izq, bote, c_der, m_der = state
        # No se puede llevar a gente que no esta en esa orilla
        if c_izq < 0 or m_izq < 0 or c_der < 0 or m_der < 0:
            return False
        # Si hay misioneros en una orilla, no puede haber mas canibales que ellos
        if m_izq > 0 and c_izq > m_izq:
            return False
        if m_der > 0 and c_der > m_der:
            return False
        return True

    def actions(self, state):
        """Devuelve las acciones que llevan a un estado valido."""
        acciones = []
        for accion in MOVIMIENTOS:
            nuevo = self.result(state, accion)
            if self.es_valido(nuevo):
                acciones.append(accion)
        return acciones


def print_estado(state):
    """Imprime un estado como en el enunciado."""
    c_izq, m_izq, bote, c_der, m_der = state
    izquierda = "M " * m_izq + "C " * c_izq
    derecha = "M " * m_der + "C " * c_der
    if bote == 0:
        print("RIBERA-IZQ " + izquierda + "BOTE --RIO-- " + derecha + "RIBERA-DCH")
    else:
        print("RIBERA-IZQ " + izquierda + "--RIO-- BOTE " + derecha + "RIBERA-DCH")


# Programa principal

problema = Canibals()
nodo, metricas = breadth_first_graph_search(problema)

if nodo is None:
    print("No se ha encontrado solucion")
else:
    for n in nodo.path():
        if n.action is None:
            accion = "INICIO"
        else:
            accion = n.action
        print(accion.rjust(6) + " |", end="")
        print_estado(n.state)

