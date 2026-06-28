import numpy as np
from MCTS import *

def jugar_juego(Juego, inicia, iteraciones=1000):
    tablero=Juego.tablero
    raiz=Nodo(tablero,inicia,Juego)
    Juego.imprimir(tablero)
    i=1
    while not raiz.terminal():
        if raiz.jugador==1:
            print(f"Turno {i}: Jugador")
            movimiento_hecho=False 
            while not movimiento_hecho:
                try:
                    movimiento = int(input("jugada: "))-1
                    n_tablero=Juego.moverse(tablero, movimiento, 1)
                    if n_tablero is not None:
                        tablero=n_tablero
                        movimiento_hecho=True 

                except ValueError:
                    print("Ingrese un número válido")

            Juego.imprimir(tablero)
            raiz=Nodo(tablero,-1,Juego)
            
        elif raiz.jugador==-1:
            print(f"Turno {i}: Máquina")
            nodo_ganador=MCTSmet(raiz, iteraciones)
            tablero=nodo_ganador.estado
            Juego.imprimir(tablero)
            raiz=Nodo(tablero, 1,Juego)
        i+=1
    print("Fin del juego")

    resultado=Juego.ganador(tablero)

    if resultado==0:
        print("EMPATE")
    elif resultado==-1:
        print("GANA O (Máquina)")
    elif resultado==1:
        print("GANA X (Jugador)")