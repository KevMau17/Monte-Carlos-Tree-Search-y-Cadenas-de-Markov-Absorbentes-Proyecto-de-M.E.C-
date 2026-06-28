import numpy as np

class Juego:
    """
    Clase usada para identificar el juego que se quiere implementar

    ...

    Attributes
    ----------
    tablero : array
        Estructura de datos que representa el tablero
    ganador : funcion
        Funcion que determina el resultado de un estado de juego (ganar, perder, empate, seguir jugando)
    movimientos_posibles : funcion
        Funcion que determina los movimientos posibles de un dado estado de juego
    moverse: funcion
        Funcion que genera el tablero despues de realizar un movimiento
    imprimir: funcion
        Imprime el estado de juego

    """

    def __init__(self, tablero, ganador, movimientos_posibles, moverse, imprimir):
        self.tablero=tablero
        self.ganador=ganador
        self.movimientos_posibles=movimientos_posibles
        self.moverse=moverse
        self.imprimir=imprimir

#-- MCTS --
class Nodo:
    """
    Clase usada para representar un nodo en el arbol de juego

    ...

    Attributes
    ----------
    estado : array
        Estructura de datos que representa como se ve tablero en el nodo
    jugador : int
        Entero que indica en el turno de cual jugador estamos (1 o -1)
    Juego : Clase
        El juego en el que se aplica MCTS

    """
    def __init__(self, estado, jugador, Juego):
        self.Juego=Juego
        self.estado=estado.copy() #Estado de juego
        self.jugador=jugador
        self.W=0 #Recompensa total
        self.N=0 #Numero de visitas
        self.movimientos=Juego.movimientos_posibles(self.estado, self.jugador)
        self.padre=None #Nodo padre
        self.hijos=[]

    def expandir(self):
        movimiento=self.movimientos[0]
        estado_hijo=self.Juego.moverse(self.estado,movimiento, self.jugador)
        self.movimientos.remove(movimiento)
        hijo=Nodo(estado_hijo, -self.jugador, self.Juego)
        self.hijos.append(hijo)
        hijo.padre=self
        return hijo
    
    def expandido(self):
        return len(self.movimientos)==0
    
    def terminal(self):

        if self.Juego.ganador(self.estado) is not None:
            return True

        if len(self.Juego.movimientos_posibles(self.estado,self.jugador)) == 0:
            return True

        return False
    
def UCT(nodo, c):
    if nodo.N == 0:
        return float('inf')
    explotacion = nodo.W / nodo.N
    if nodo.padre is None or nodo.padre.N == 0:
        return explotacion
    exploracion = c * np.sqrt(np.log(nodo.padre.N) / nodo.N)
    return explotacion + exploracion



def explorar(nodo,c):
    nodo_actual = nodo
    
    # Selección: bajar mientras sea expandido y no terminal
    while nodo_actual.expandido() and not nodo_actual.terminal():
        mejor_valor = -float('inf')
        mejor_hijo = None
        for hijo in nodo_actual.hijos:
            valor = UCT(hijo,c)
            if valor > mejor_valor:
                mejor_valor = valor
                mejor_hijo = hijo
        nodo_actual = mejor_hijo
    
    # Expansión: si no es terminal y no está completamente expandido
    if not nodo_actual.terminal():
        if not nodo_actual.expandido():
            nodo_actual = nodo_actual.expandir()
    
    return nodo_actual

def rollout_policy(nodo, max_pasos=500):
    estado = nodo.estado.copy()
    jugador = nodo.jugador
    juego = nodo.Juego

    for _ in range(max_pasos):

        # ¿Alguien ganó?
        resultado = juego.ganador(estado)
        if resultado is not None:
            return resultado

        # ¿El jugador actual no tiene movimientos?
        movs = juego.movimientos_posibles(estado, jugador)
        if len(movs) == 0:
            return -jugador

        # Elegir un movimiento aleatorio
        movimiento = movs[np.random.randint(len(movs))]
        estado = juego.moverse(estado, movimiento, jugador)

        # Cambiar de turno
        jugador *= -1

    # Si se alcanzó el límite de pasos, declarar empate
    return 0

def backpropagation(nodo, resultado):
    actual = nodo
    while actual is not None:
        actual.N += 1
        if resultado != 0:
            
            if actual.padre is not None:
                if resultado == actual.padre.jugador:
                    actual.W += 1
                else:
                    actual.W -= 1
            else:
                if resultado == actual.jugador:
                    actual.W += 1
                else:
                    actual.W -= 1
        actual = actual.padre

def MCTSmet(raiz, iteraciones, c=1.5):
    for _ in range(iteraciones):
        nodo = explorar(raiz, c)      # explorar se queda igual (maximiza)
        resultado = rollout_policy(nodo)
        backpropagation(nodo, resultado)
    
    # Ahora siempre elegimos el hijo con mayor N
    mejor_hijo = None
    max_N = -1
    for opcion in raiz.hijos:
        if opcion.N > max_N:
            max_N = opcion.N
            mejor_hijo = opcion
    return mejor_hijo

