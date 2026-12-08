import tkinter as tk
import threading
import numpy as np
from MCTS import *
from Conecta4 import *


tablero = np.zeros((6, 7), dtype=int)
ia_pensando = False
juego_terminado = False
humano = 1  # 1 = rojo, -1 = amarillo
angulo = 0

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


# ---------- Spinner de carga ----------
def animar_spinner():
    global angulo
    if not ia_pensando:
        return

    spinner.delete("all")
    spinner.create_arc(5, 5, 35, 35, start=angulo, extent=270,
                       style="arc", width=4, outline="blue")
    angulo = (angulo - 20) % 360
    root.after(40, animar_spinner)


def turno_ia():
    global ia_pensando

    ia_pensando = True
    mensaje["text"] = "La máquina está pensando..."
    spinner.grid(row=2, column=0, columnspan=7, pady=5)
    animar_spinner()

    resultado = {}
    copia = tablero.copy()

    def trabajo():
        raiz = Nodo(copia, -humano, Cone4)
        resultado["nodo"] = MCTSmet(raiz, int(1500))

    hilo = threading.Thread(target=trabajo, daemon=True)
    hilo.start()
    esperar_ia(hilo, resultado)


def esperar_ia(hilo, resultado):
    global ia_pensando

    if hilo.is_alive():
        root.after(50, esperar_ia, hilo, resultado)
        return

    # El hilo terminó: aplicamos la jugada en el hilo principal
    tablero[:] = resultado["nodo"].estado.copy()

    ia_pensando = False
    spinner.grid_forget()
    mensaje["text"] = ""

    actualizar()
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

# Spinner (se muestra solo cuando la IA piensa)
spinner = tk.Canvas(root, width=40, height=40, highlightthickness=0)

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
