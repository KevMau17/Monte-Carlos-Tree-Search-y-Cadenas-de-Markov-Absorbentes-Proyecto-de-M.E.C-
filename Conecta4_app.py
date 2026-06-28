import tkinter as tk
import numpy as np
from MCTS import *
from Conecta4 import *


tablero = np.zeros((6, 7), dtype=int)
ia_pensando = False
juego_terminado = False
humano = 1  # 1 = rojo, -1 = amarillo

ROWS, COLS = 6, 7
CELL_SIZE = 70


def actualizar():
    canvas.delete("all")

    for f in range(ROWS):
        for c in range(COLS):

            x0 = c * CELL_SIZE + 5
            y0 = f * CELL_SIZE + 5
            x1 = x0 + CELL_SIZE - 10
            y1 = y0 + CELL_SIZE - 10

            if tablero[f, c] == 1:
                color = "red"
            elif tablero[f, c] == -1:
                color = "yellow"
            else:
                color = "white"

            canvas.create_oval(x0, y0, x1, y1, fill=color)


def turno_ia():
    global tablero, ia_pensando

    ia_pensando = True

    raiz = Nodo(tablero.copy(), -humano, Cone4)
    nodo_ganador = MCTSmet(raiz, int(1000))

    tablero[:] = nodo_ganador.estado.copy()

    actualizar()

    ia_pensando = False
    revisar_fin()


def click(columna):
    global tablero, ia_pensando, juego_terminado

    if ia_pensando or juego_terminado:
        return

    nuevo = moverse(tablero, columna, humano)
    if nuevo is None:
        return

    tablero[:] = nuevo
    actualizar()

    if revisar_fin():
        return

    root.after(100, turno_ia)


def revisar_fin():
    global juego_terminado

    resultado = Cone4.ganador(tablero)

    if resultado is None:
        return False

    juego_terminado = True

    if resultado == humano:
        mensaje["text"] = "GANA EL JUGADOR"
    elif resultado == -humano:
        mensaje["text"] = "GANA LA MAQUINA"
    else:
        mensaje["text"] = "EMPATE"

    frame_fin.grid(row=3, column=0, columnspan=7)
    return True

def reiniciar():
    global tablero, juego_terminado

    tablero[:] = 0
    juego_terminado = False

    mensaje["text"] = ""
    frame_fin.grid_forget()
    actualizar()

    frame_tablero_contenido.grid_forget()
    frame_eleccion.grid(row=1, column=0, columnspan=7, pady=20)


def elegir_jugador(eleccion):
    global humano, tablero, juego_terminado

    humano = eleccion
    tablero[:] = 0
    juego_terminado = False
    mensaje["text"] = ""

    frame_eleccion.grid_forget()
    frame_tablero_contenido.grid(row=1, column=0, columnspan=7)

    actualizar()

    if humano == -1:
        root.after(500, turno_ia)


root = tk.Tk()
root.title("Conecta 4 MCTS")

mensaje = tk.Label(root, text="", font=("Arial", 14))
mensaje.grid(row=0, column=0, columnspan=7, pady=(10, 0))

# Pantalla de eleccion
frame_eleccion = tk.Frame(root)
frame_eleccion.grid(row=1, column=0, columnspan=7, pady=20)

tk.Label(frame_eleccion, text="Con que color quieres jugar?",
         font=("Arial", 13)).pack(pady=(0, 10))

frame_botones_eleccion = tk.Frame(frame_eleccion)
frame_botones_eleccion.pack()

tk.Button(frame_botones_eleccion, text="Rojo  (primero)", font=("Arial", 14),
          width=14, command=lambda: elegir_jugador(1)).pack(side="left", padx=10)
tk.Button(frame_botones_eleccion, text="Amarillo  (segundo)", font=("Arial", 14),
          width=14, command=lambda: elegir_jugador(-1)).pack(side="left", padx=10)

# Contenedor del tablero y botones de columna
frame_tablero_contenido = tk.Frame(root)

frame_botones = tk.Frame(frame_tablero_contenido)
frame_botones.pack()

for c in range(COLS):
    frame_botones.grid_columnconfigure(c, minsize=CELL_SIZE)

for c in range(COLS):
    tk.Button(
        frame_botones,
        text="v",
        font=("Arial", 14),
        command=lambda c=c: click(c)
    ).grid(row=0, column=c, sticky="nsew")

canvas = tk.Canvas(
    frame_tablero_contenido,
    width=COLS * CELL_SIZE,
    height=ROWS * CELL_SIZE,
    bg="blue"
)
canvas.pack()

# Botones fin
frame_fin = tk.Frame(root)

tk.Button(frame_fin, text="Reiniciar", command=reiniciar).pack(side="left", padx=10)
tk.Button(frame_fin, text="Salir", command=root.quit).pack(side="left", padx=10)

root.mainloop()