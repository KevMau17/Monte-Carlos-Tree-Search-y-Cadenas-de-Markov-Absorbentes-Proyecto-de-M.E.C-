import numpy as np
from MCTS import *


#-- Gato --


def movimientos_posibles(tablero, jugador):
    lista=[]
    for i in range(tablero.size):
        if (tablero[i] == 0):
            lista.append(i)
    return lista

def moverse(tablero, movimiento, simbolo):
    n_tablero=tablero.copy()
    if not isinstance(movimiento, int):        
        print("La jugada no es  válida")     
        return None
    if movimiento < 0 or movimiento > 8:
        print("La jugada debe estar entre 1 y 9")     
        return None
    if tablero[movimiento] != 0:
        print("Casilla ocupada")
        return None
    else:  
        n_tablero[movimiento]=simbolo
    return n_tablero

def ganador(tablero):
    resultado=0
    lleno=True
    for i in range(9):
        if not(tablero[i]==0):
            if (i in [0,3,6]) and (tablero[i]==tablero[i+1]==tablero[i+2]): #ganar horizontal
                resultado=tablero[i]
            elif (i<=2) and (tablero[i]==tablero[i+3]==tablero[i+6]): #ganar vertical
                resultado=tablero[i]
            elif (i==0) and (tablero[0]==tablero[4]==tablero[8]): #ganar diagonal izq
                resultado=tablero[i]
            elif (i==2) and (tablero[2]==tablero[4]==tablero[6]): #ganar diagonal der
                resultado=tablero[i]
        
        if tablero[i]==0:
            lleno=False
    if (not lleno) and resultado==0:
        resultado=None #el juego sigue
    return resultado


def imprimir_tablero(tablero):
    
    simbolos = {
        1: 'X',
        -1: 'O',
        0: ' '
    }

    for i in range(3):
        fila = tablero[i*3:(i+1)*3]
        
        print(
            f" {simbolos[fila[0]]} |"
            f" {simbolos[fila[1]]} |"
            f" {simbolos[fila[2]]} "
        )

        if i < 2:
            print("---+---+---")
tablero=np.zeros(9, dtype=int)
Gato=Juego(tablero, ganador, movimientos_posibles, moverse, imprimir_tablero)


        
