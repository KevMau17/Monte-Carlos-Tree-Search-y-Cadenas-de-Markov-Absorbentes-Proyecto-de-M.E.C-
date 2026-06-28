import numpy as np
from MCTS import *


#-- Conecta 4 --


def movimientos_posibles(tablero,jugador):
    lista=[]
    filas, cols = tablero.shape
    for i in range(cols):
        if np.any(tablero[:, i] == 0):
            lista.append(i)
    return lista

def moverse(tablero, movimiento, simbolo):
    n_tablero=tablero.copy()
    if not isinstance(movimiento, int):        
        print("La jugada no es  válida")     
        return None
    if movimiento < 0 or movimiento > 6:
        print("La jugada debe estar entre 1 y 7")     
        return None
    if not np.any(tablero[:, movimiento] == 0):
        print("Columna ocupada")
        return None
    else:  
        filas_con_cero = np.where(n_tablero[:, movimiento] == 0)[0]
        fila=filas_con_cero[-1]
        n_tablero[fila,movimiento]=simbolo
    return n_tablero

def ganador(tablero):
    filas, cols = tablero.shape
    # Horizontal
    for i in range(filas):
        for j in range(cols - 3):
            ventana = tablero[i, j:j+4]
            if abs(sum(ventana)) == 4:
                return ventana[0]

    # Vertical
    for i in range(filas - 3):
        for j in range(cols):
            ventana = tablero[i:i+4, j]
            if abs(sum(ventana)) == 4 :
                return ventana[0]

    # Diagonal ↘
    for i in range(filas - 3):
        for j in range(cols - 3):
            ventana = [tablero[i+k, j+k] for k in range(4)]
            if abs(sum(ventana)) == 4 and all(v == ventana[0] for v in ventana) and ventana[0] != 0:
                return ventana[0]

    # Diagonal ↗
    for i in range(3, filas):
        for j in range(cols - 3):
            ventana = [tablero[i-k, j+k] for k in range(4)]
            if abs(sum(ventana)) == 4:
                return ventana[0]

    # Empate o sigue
    if np.all(tablero != 0):
        return 0  # empate

    return None  # sigue jugando


def imprimir_tablero(tablero):

    simbolos = {
        1: "X",
        -1: "O",
        0: " "
    }

    filas, cols = tablero.shape

    print("\n")

    # imprimir de arriba hacia abajo (IMPORTANTE)
    for i in range(filas):
        fila = tablero[i]

        print("|", end="")

        for j in range(cols):
            print(f" {simbolos[fila[j]]} |", end="")

        print()

    # línea inferior
    print(" " + "---+" * (cols - 1) + "---")

    # índices de columnas
    print("  " + "   ".join(str(i+1) for i in range(cols)))


tablero=np.zeros((6,7), dtype=int)
Cone4=Juego(tablero, ganador, movimientos_posibles, moverse, imprimir_tablero)


        
