import tkinter as tk
import numpy as np
import threading
from MCTS import Nodo, MCTSmet
from Damas import Damas, D, movimientos_posibles, moverse, ganador

CELL_SIZE = 56
ITERACIONES_IA = 1000

tablero = None
jugador_turno = 1
seleccionado = None
movimientos_pieza = []
pensando = False
juego_terminado = False


def init_tablero():
    global tablero, jugador_turno, seleccionado, movimientos_pieza, pensando, juego_terminado
    tablero = Damas.tablero.copy()
    jugador_turno = 1
    seleccionado = None
    movimientos_pieza = []
    pensando = False
    juego_terminado = False


def actualizar():
    canvas.delete("all")
    movs_validos = movimientos_posibles(tablero, 1) if jugador_turno == 1 else []
    destinos = {tuple(m[-1]) for m in movimientos_pieza}

    for i in range(D):
        for j in range(D):
            x0 = j * CELL_SIZE
            y0 = (D - 1 - i) * CELL_SIZE
            x1 = x0 + CELL_SIZE
            y1 = y0 + CELL_SIZE

            if (i, j) == seleccionado:
                color = "#ffbb00"
            elif (i, j) in destinos:
                color = "#00ff73"
            elif (i + j) % 2 == 0:
                color = "#e1e1e1"
            else:
                color = "#000000"

            canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="")

            val = tablero[i, j]
            if val != 0:
                m = 6
                es_reina = abs(val) == 2
                fill = "#f0f0f0" if val > 0 else "#ff1900"
                if es_reina:
                    fill = "#c2c2c2" if val > 0 else "#940000"
                canvas.create_oval(
                    x0 + m, y0 + m, x1 - m, y1 - m,
                    fill=fill, outline="#cccccc", width=1
                )
                if es_reina:
                    canvas.create_text(
                        x0 + CELL_SIZE // 2, y0 + CELL_SIZE // 2,
                        text="Reina", font=("Courier", 11, "bold"),
                        fill="#1a1a2e" if val > 0 else "#ffe0e0"
                    )


def click(event):
    global seleccionado, movimientos_pieza, jugador_turno

    if pensando or juego_terminado or jugador_turno != 1:
        return

    j = event.x // CELL_SIZE
    i = D - 1 - event.y // CELL_SIZE

    if not (0 <= i < D and 0 <= j < D):
        return

    movs_validos = movimientos_posibles(tablero, 1)

    if seleccionado:
        destinos = {tuple(m[-1]): m for m in movimientos_pieza}
        if (i, j) in destinos:
            realizar_movimiento(destinos[(i, j)])
            return

    if tablero[i, j] > 0:
        seleccionado = (i, j)
        movimientos_pieza = [m for m in movs_validos if tuple(m[0]) == (i, j)]
    else:
        seleccionado = None
        movimientos_pieza = []

    actualizar()


def realizar_movimiento(movimiento):
    global tablero, jugador_turno, seleccionado, movimientos_pieza, pensando

    tablero = moverse(tablero, movimiento, 1)
    seleccionado = None
    movimientos_pieza = []
    actualizar()

    res = ganador(tablero)
    if res is not None:
        fin(res)
        return
    if len(movimientos_posibles(tablero, -1)) == 0:
        fin(1)
        return

    jugador_turno = -1
    mensaje["text"] = "IA pensando..."
    pensando = True
    threading.Thread(target=turno_ia, daemon=True).start()


def turno_ia():
    raiz = Nodo(tablero.copy(), -1, Damas)
    mejor = MCTSmet(raiz, ITERACIONES_IA)
    root.after(0, aplicar_ia, mejor)


def aplicar_ia(mejor):
    global tablero, jugador_turno, pensando

    pensando = False

    if mejor is None:
        fin(1)
        return

    tablero = mejor.estado.copy()
    actualizar()

    res = ganador(tablero)
    if res is not None:
        fin(res)
        return
    if len(movimientos_posibles(tablero, 1)) == 0:
        fin(-1)
        return

    jugador_turno = 1
    mensaje["text"] = "Tu turno"


def fin(resultado):
    global juego_terminado
    juego_terminado = True
    if resultado == 1:
        mensaje["text"] = "GANASTE"
    elif resultado == -1:
        mensaje["text"] = "GANO LA IA"
    else:
        mensaje["text"] = "EMPATE"
    frame_fin.grid(row=2, column=0, pady=8)


def reiniciar():
    init_tablero()
    mensaje["text"] = ""
    frame_fin.grid_forget()
    frame_tablero.grid_forget()
    frame_eleccion.grid(row=1, column=0, pady=20)


def elegir_jugador(eleccion):
    global jugador_turno
    init_tablero()
    jugador_turno = eleccion
    mensaje["text"] = "Tu turno" if eleccion == 1 else "IA pensando..."
    frame_eleccion.grid_forget()
    frame_tablero.grid(row=1, column=0)
    actualizar()
    if eleccion == -1:
        root.after(300, lambda: threading.Thread(target=turno_ia, daemon=True).start())


# -- Ventana --
root = tk.Tk()
root.title("Damas MCTS")

mensaje = tk.Label(root, text="", font=("Arial", 14))
mensaje.grid(row=0, column=0, pady=(10, 0))

# Pantalla de eleccion
frame_eleccion = tk.Frame(root)
frame_eleccion.grid(row=1, column=0, pady=20)

tk.Label(frame_eleccion, text="Con que color quieres jugar?",
         font=("Arial", 13)).pack(pady=(0, 10))

frame_botones_eleccion = tk.Frame(frame_eleccion)
frame_botones_eleccion.pack()

tk.Button(frame_botones_eleccion, text="Blanco  (primero)", font=("Arial", 12),
          width=16, command=lambda: elegir_jugador(1)).pack(side="left", padx=10)
tk.Button(frame_botones_eleccion, text="Rojo  (segundo)", font=("Arial", 12),
          width=16, command=lambda: elegir_jugador(-1)).pack(side="left", padx=10)

# Tablero
frame_tablero = tk.Frame(root)

canvas = tk.Canvas(frame_tablero, width=D * CELL_SIZE, height=D * CELL_SIZE)
canvas.pack()
canvas.bind("<Button-1>", click)

# Botones fin
frame_fin = tk.Frame(root)

tk.Button(frame_fin, text="Repetir", command=reiniciar).pack(side="left", padx=10)
tk.Button(frame_fin, text="Salir", command=root.quit).pack(side="left", padx=10)

root.mainloop()