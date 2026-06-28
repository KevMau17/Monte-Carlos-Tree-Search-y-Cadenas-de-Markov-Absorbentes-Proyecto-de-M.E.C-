import numpy as np
from MCTS import *

def jugar_automatico(Juego, iter1, iter2, inicia=1):
    """
    Juega una partida completa entre dos instancias de MCTS.
    iter1: iteraciones del jugador 1
    iter2: iteraciones del jugador -1
    inicia: jugador que empieza (1 o -1)
    Retorna el resultado: 1, -1 o 0
    """
    tablero = Juego.tablero.copy()
    jugador = inicia

    while True:
        resultado = Juego.ganador(tablero)
        if resultado is not None:
            return resultado

        movs = Juego.movimientos_posibles(tablero, jugador)
        if len(movs) == 0:
            return -jugador

        iteraciones = iter1 if jugador == 1 else iter2
        raiz = Nodo(tablero.copy(), jugador, Juego)
        mejor = MCTSmet(raiz, iteraciones)
        tablero = mejor.estado.copy()
        jugador *= -1


def torneo(Juego, iter1, iter2, partidas=100, progreso=False):
    """
    Enfrenta dos agentes MCTS con distintas iteraciones.
    Alterna quien empieza para eliminar ventaja de primer turno.
    Retorna (victorias1, victorias2, empates)
    """
    victorias1 = 0
    victorias2 = 0
    empates = 0

    for i in range(partidas):
        # alternar quien empieza
        inicia = 1 if i % 2 == 0 else -1
        resultado = jugar_automatico(Juego, iter1, iter2, inicia)

        if resultado == 1:
            victorias1 += 1
        elif resultado == -1:
            victorias2 += 1
        else:
            empates += 1

        if progreso: #and (i + 1) % 10 == 0:
            print(f"  Partida {i+1}/{partidas} — "
                  f"J1({iter1}): {victorias1}  "
                  f"J2({iter2}): {victorias2}  "
                  f"Empates: {empates}")

    return victorias1, victorias2, empates



