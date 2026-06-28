import sys
import os

sys.path.insert(0, os.getcwd())

import numpy as np
from scipy.sparse import eye, csc_matrix, lil_matrix, csr_matrix
from scipy.sparse.linalg import spsolve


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
    def __init__(self, estado, jugador, Juego, indice=0):
        self.Juego=Juego
        self.estado=estado.copy() #Estado de juego
        self.jugador=jugador
        self.W=0 #Recompensa total
        self.N=0 #Numero de visitas
        self.movimientos=Juego.movimientos_posibles(self.estado, self.jugador)
        self.padre=None #Nodo padre
        self.hijos=[]
        self.indice=indice

    def expandir(self, contador):
        movimiento=self.movimientos[0]
        estado_hijo=self.Juego.moverse(self.estado,movimiento, self.jugador)
        self.movimientos.remove(movimiento)
        hijo=Nodo(estado_hijo, -self.jugador, self.Juego, contador)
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

def expandir_arbol_completo(juego):

    raiz  = Nodo(juego.tablero, 1, juego, indice=0)
    todos = [raiz]
    pila  = [raiz]
 
    while pila:
        nodo = pila[-1]
        if nodo.terminal() or nodo.expandido():
            pila.pop()
            continue
        hijo = nodo.expandir(len(todos))
        todos.append(hijo)
        if not hijo.terminal():
            pila.append(hijo)
 
    return todos
    
def UCT(nodo, c):
    if nodo.N == 0:
        return float('inf')
    explotacion = nodo.W / nodo.N
    if nodo.padre is None or nodo.padre.N == 0:
        return explotacion
    exploracion = c * np.sqrt(np.log(nodo.padre.N) / nodo.N)
    return explotacion + exploracion



def explorar(nodo, c):
    nodo_actual = nodo
 
    # Selección: bajar por UCT mientras haya hijos y no sea terminal
    while nodo_actual.hijos and not nodo_actual.terminal():
        mejor_valor = -float('inf')
        mejor_hijo  = None
        for hijo in nodo_actual.hijos:
            valor = UCT(hijo, c)
            if valor > mejor_valor:
                mejor_valor = valor
                mejor_hijo  = hijo
        nodo_actual = mejor_hijo
 
    return nodo_actual

def rollout_policy(nodo):
    estado = nodo.estado.copy()
    jugador = nodo.jugador
    juego = nodo.Juego  # referencia fija

    while True:
        resultado = juego.ganador(estado)
        if resultado is not None:
            return resultado

        movs = juego.movimientos_posibles(estado, jugador)
        if len(movs) == 0:
            return -jugador  # sin movimientos = pierde

        U = movs[np.random.randint(len(movs))]  
        estado = juego.moverse(estado, U, jugador)
        jugador *= -1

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

def MCTSmet(todos, iteraciones, c=1.5):
    """
    Corre MCTS sobre el árbol ya construido.
    """
    raiz = todos[0]
    for _ in range(iteraciones):
        nodo      = explorar(raiz, c)
        resultado = rollout_policy(nodo)
        backpropagation(nodo, resultado)
    return todos 


def generar_arbol(Juego, inicia):
    tablero=Juego.tablero
    raiz=Nodo(tablero,inicia,Juego)
    return MCTSmet(raiz)

def construir_P(todos):

    n = len(todos)
    P = lil_matrix((n, n))
    nodos_absorbentes = []
    nodos_transitorios = []
 
    paso = max(1, n // 10)
    suma_por_columna = {}
 
    # Pasada 1: absorbentes + nodos visitados por MCTS
    for i, nodo in enumerate(todos):
        if i % paso == 0:
            print(f"  Pasada 1: {i}/{n} ({100*i/n:.1f}%)") #Esto es para seguir el progreso del código
        if nodo.terminal():
            nodos_absorbentes.append(nodo.indice)
            P[nodo.indice, nodo.indice] = 1.0
        else:
            nodos_transitorios.append(nodo.indice)
        if nodo.padre is not None and nodo.N > 0 and nodo.padre.N > 0:
            j    = nodo.padre.indice
            prob = nodo.N / nodo.padre.N
            P[nodo.indice, j] = prob
            suma_por_columna[j] = suma_por_columna.get(j, 0) + prob
    print(f"  Pasada 1: {n}/{n} (100.0%)")
 
    # Pasada 2: distribuir faltante entre hijos no visitados
    for i, nodo in enumerate(todos):
        if i % paso == 0:
            print(f"  Pasada 2: {i}/{n} ({100*i/n:.1f}%)")
        if nodo.terminal() or not nodo.hijos:
            continue
        j        = nodo.indice
        faltante = 1.0 - suma_por_columna.get(j, 0)
        if faltante > 1e-9:
            hijos_no_visitados = [h for h in nodo.hijos if h.N == 0]
            if hijos_no_visitados:
                prob = faltante / len(hijos_no_visitados)
                for hijo in hijos_no_visitados:
                    P[hijo.indice, j] = prob
    print(f"  Pasada 2: {n}/{n} (100.0%)")
 
    return csr_matrix(P), nodos_transitorios, nodos_absorbentes

def construir_canonica(P, nodos_transitorios, nodos_absorbentes):
    orden = nodos_transitorios + nodos_absorbentes
    r     = len(nodos_transitorios)
 
    # Reordenar filas y columnas directamente sobre la matriz sparse
    perm  = np.array(orden)
    P_can = P[perm, :][:, perm]
 
    Q = P_can[:r, :r]
    R = P_can[r:, :r]
 
    return P_can, Q, R, orden

def analizar_CMA(Q, R, j0=0):

    r = Q.shape[0]

    A  = (eye(r, format='csc') - csc_matrix(Q)).tocsc() #I_Q
    e0 = np.zeros(r) # (1,0,0,0,...)
    e0[j0] = 1.0

    f0 = spsolve(A, e0) # columna 0 de F

    tau_0 = f0.sum()
    B_0   = np.asarray(R @ f0).ravel() #columna 0 de B

    return tau_0, B_0

def particion_resultados(todos, nodos_absorbentes):
    """
    Clasifica cada estado absorbente segun su resultado:
    gana_1, gana_-1, o empate (0). Retorna los indices (posiciones
    dentro de nodos_absorbentes, es decir filas de R/B) de cada grupo.
    """
    idx_gana1  = []
    idx_gana2 = []
    idx_empate = []
    for k, idx in enumerate(nodos_absorbentes):
        resultado = todos[idx].Juego.ganador(todos[idx].estado)
        if resultado == 1:
            idx_gana1.append(k)
        elif resultado == -1:
            idx_gana2.append(k)
        elif resultado == 0:
            idx_empate.append(k)
        # si resultado is None, no deberia estar en nodos_absorbentes
    return idx_gana1, idx_gana2, idx_empate


import Gato

