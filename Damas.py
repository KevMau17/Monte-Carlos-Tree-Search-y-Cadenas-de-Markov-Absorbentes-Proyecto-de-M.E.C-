import numpy as np
from MCTS import *


#-- Damas



def capturas_desde(tablero, i, j, jugador, D, visitados=None):
    if visitados is None:
        visitados = set()

    visitados = visitados | {(i, j)}

    es_reina = abs(tablero[i, j]) == 2

    direcciones = (
        [(-1,-1),(-1,1),(1,-1),(1,1)]
        if es_reina else
        ([(1,-1),(1,1)] if jugador == 1 else [(-1,-1),(-1,1)])
    )

    secuencias = []
    hubo_captura = False

    for di, dj in direcciones:

        if es_reina:
            ni, nj = i + di, j + dj
            enemigo_encontrado = None

            while 0 <= ni < D and 0 <= nj < D:

                if tablero[ni, nj] == jugador or tablero[ni, nj] == 2*jugador:
                    break

                if tablero[ni, nj] == -jugador or tablero[ni, nj] == -2*np.sign(jugador):
                    enemigo_encontrado = (ni, nj)
                    break

                ni += di
                nj += dj

            if enemigo_encontrado is None:
                continue

            ei, ej = enemigo_encontrado

            ci, cj = ei + di, ej + dj

            while 0 <= ci < D and 0 <= cj < D:

                if tablero[ci, cj] != 0:
                    break

                if (ci, cj) in visitados:
                    ci += di
                    cj += dj
                    continue

                nuevo = tablero.copy()
                nuevo[i, j] = 0
                nuevo[ei, ej] = 0
                nuevo[ci, cj] = 2 * jugador

                siguientes = capturas_desde(
                    nuevo, ci, cj, jugador, D, visitados | {(i, j)}
                )

                if siguientes:
                    for seq in siguientes:
                        secuencias.append([(i, j), (ci, cj)] + seq[1:])
                else:
                    secuencias.append([(i, j), (ci, cj)])

                hubo_captura = True
                ci += di
                cj += dj

        else:
            ni, nj = i + di, j + dj
            ci, cj = i + 2*di, j + 2*dj

            if (
                0 <= ci < D and 0 <= cj < D and
                0 <= ni < D and 0 <= nj < D and
                tablero[ni, nj] * jugador < 0 and
                tablero[ci, cj] == 0
            ):

                if (ci, cj) not in visitados:

                    nuevo = tablero.copy()
                    nuevo[i, j] = 0
                    nuevo[ni, nj] = 0
                    nuevo[ci, cj] = jugador

                    siguientes = capturas_desde(
                        nuevo, ci, cj, jugador, D, visitados
                    )

                    if siguientes:
                        for seq in siguientes:
                            secuencias.append([(i, j), (ci, cj)] + seq[1:])
                    else:
                        secuencias.append([(i, j), (ci, cj)])

                    hubo_captura = True

    return secuencias


def movimientos_posibles(tablero, jugador):

    D = tablero.shape[0]
    movimientos = []
    capturas = []

    for i in range(D):
        for j in range(D):

            pieza = tablero[i,j]
            if pieza == 0:
                continue

            es_propia = (jugador == 1 and pieza > 0) or (jugador == -1 and pieza < 0)
            if not es_propia:
                continue

            es_reina = abs(pieza) == 2

            # Capturas
            seqs = capturas_desde(tablero, i, j, jugador, D)
            capturas.extend(seqs)

            # Movimientos normales
            if not seqs:
                if es_reina:
                    direcciones = [(-1,-1),(-1,1),(1,-1),(1,1)]
                    for di, dj in direcciones:
                        pasos = 1
                        while True:
                            ni, nj = i + pasos*di, j + pasos*dj
                            if not (0 <= ni < D and 0 <= nj < D):
                                break
                            if tablero[ni,nj] != 0:
                                break
                            movimientos.append([(i,j),(ni,nj)])
                            pasos += 1
                else:
                    direcciones = [(1,-1),(1,1)] if jugador == 1 else [(-1,-1),(-1,1)]
                    for di, dj in direcciones:
                        ni, nj = i + di, j + dj
                        if 0 <= ni < D and 0 <= nj < D and tablero[ni,nj] == 0:
                            movimientos.append([(i,j),(ni,nj)])

    return capturas if capturas else movimientos

def moverse(tablero, movimiento, jugador):
    nuevo = tablero.copy()

    for k in range(len(movimiento) - 1):
        i0, j0 = movimiento[k]
        i1, j1 = movimiento[k+1]

        # Guardar si la pieza ya era reina antes de moverla
        era_reina = abs(nuevo[i0, j0]) == 2

        nuevo[i0, j0] = 0

        di = np.sign(i1 - i0)
        dj = np.sign(j1 - j0)
        pasos = abs(i1 - i0)
        if pasos > 1:
            for p in range(1, pasos):
                mi, mj = i0 + p*di, j0 + p*dj
                if nuevo[mi, mj] != 0:
                    nuevo[mi, mj] = 0
                    break

        # Coronar si llega al extremo, o mantener corona si ya era reina
        if jugador == 1 and (i1 == nuevo.shape[0] - 1 or era_reina):
            nuevo[i1, j1] = 2
            if i1 == nuevo.shape[0] - 1:
                break
        elif jugador == -1 and (i1 == 0 or era_reina):
            nuevo[i1, j1] = -2
            if i1 == 0:
                break
        else:
            nuevo[i1, j1] = jugador

    return nuevo

def ganador(tablero):
    if not np.any(tablero > 0):
        return -1
    if not np.any(tablero < 0):
        return 1
    return None

def imprimir_tablero(tablero):
    simbolos = {1: "x", -1: "o", 2: "X", -2: "O", 0: " "}
    filas, cols = tablero.shape
    print("\n")
    for i in range(filas):
        print("|", end="")
        for j in range(cols):
            print(f" {simbolos[tablero[i,j]]} |", end="")
        print()
    print(" " + "---+" * (cols-1) + "---")
    print("  " + "   ".join(str(i+1) for i in range(cols)))

D=10 #tamaño de tablero
tablero=np.zeros((D,D), dtype=int)

nfilas = D//2 - 1

tablero = np.zeros((D, D), dtype=int)
i, j = np.indices((D, D))


tablero[(i < nfilas) & ((i+j)%2 == 1)] = 1  
tablero[(i >= D-nfilas) & ((i+j)%2 == 1)] =-1 


Damas=Juego(tablero, ganador, movimientos_posibles, moverse, imprimir_tablero)


        
