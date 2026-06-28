import tkinter as tk
import numpy as np
from MCTS import *
from Gato import *

tablero = np.zeros(9, dtype=int)
ia_pensando = False
juego_terminado = False
humano = 1      # 1 = X, -1 = O
turno_actual = 1  # siempre empieza X

def ia_turno():
    global tablero, ia_pensando, turno_actual

    ia_pensando = True
    raiz = Nodo(tablero.copy(), -humano, Gato)
    nodo_ganador = MCTSmet(raiz, int(1e3))
    tablero[:] = nodo_ganador.estado.copy()
    turno_actual = humano  # ← devolver turno al humano
    actualizar()
    ia_pensando = False
    revisar_fin()



def click(i):
    global tablero, turno_actual, ia_pensando, juego_terminado

    if ia_pensando or juego_terminado:
        return
    if turno_actual != humano:
        return
    if tablero[i] != 0:
        return

    tablero[i] = humano
    turno_actual *= -1
    actualizar()

    if revisar_fin():
        return

    root.after(100, ia_turno)

def revisar_fin():
    global juego_terminado

    resultado = Gato.ganador(tablero)
    if resultado is None:  # la partida sigue
        return False

    juego_terminado = True

    if resultado == humano:
        mensaje["text"] = "GANA EL JUGADOR"
    elif resultado == -humano:
        mensaje["text"] = "GANA LA MÁQUINA"
    else:  # resultado == 0, empate
        mensaje["text"] = "EMPATE"

    mostrar_botones_fin()
    return True

def actualizar():
    simbolos = {1: "X", -1: "O", 0: ""}
    for i in range(9):
        botones[i]["text"] = simbolos[tablero[i]]

def mostrar_botones_fin():
    frame_fin.grid(row=4, column=0, columnspan=3)

def ocultar_botones_fin():
    frame_fin.grid_forget()

def elegir_jugador(eleccion):
    global humano, turno_actual, tablero, juego_terminado

    humano = eleccion
    turno_actual = 1
    tablero[:] = 0
    juego_terminado = False
    mensaje["text"] = ""
    ocultar_botones_fin()
    actualizar()

    frame_eleccion.grid_forget()
    frame_tablero.grid(row=1, column=0)

    # Si la IA empieza (humano eligió O), jugar primer turno
    if humano == -1:
        root.after(300, ia_turno)

def reiniciar():
    global tablero, juego_terminado, turno_actual

    tablero[:] = 0
    juego_terminado = False
    turno_actual = 1
    mensaje["text"] = ""
    ocultar_botones_fin()
    actualizar()

    frame_tablero.grid_forget()
    frame_eleccion.grid(row=1, column=0)

# ── ventana ──────────────────────────────────────────────
root = tk.Tk()
root.title("Gato MCTS")

mensaje = tk.Label(root, text="", font=("Arial", 16))
mensaje.grid(row=0, column=0, pady=(10, 0))

# Pantalla de elección
frame_eleccion = tk.Frame(root)
frame_eleccion.grid(row=1, column=0, pady=20)

tk.Label(frame_eleccion, text="¿Con qué símbolo quieres jugar?",
         font=("Arial", 13)).pack(pady=(0, 10))

frame_botones_eleccion = tk.Frame(frame_eleccion)
frame_botones_eleccion.pack()

tk.Button(frame_botones_eleccion, text="X  (primero)", font=("Arial", 14),
          width=12, command=lambda: elegir_jugador(1)).pack(side="left", padx=10)
tk.Button(frame_botones_eleccion, text="O  (segundo)", font=("Arial", 14),
          width=12, command=lambda: elegir_jugador(-1)).pack(side="left", padx=10)

# Tablero
frame_tablero = tk.Frame(root)

botones = []
for i in range(9):
    b = tk.Button(frame_tablero, text="", font=("Arial", 24), width=5, height=2,
                  command=lambda i=i: click(i))
    b.grid(row=i // 3, column=i % 3)
    botones.append(b)

# Botones de fin
frame_fin = tk.Frame(root)

btn_reiniciar = tk.Button(frame_fin, text="Repetir", command=reiniciar)
btn_salir = tk.Button(frame_fin, text="Salir", command=root.quit)
btn_reiniciar.pack(side="left", padx=10)
btn_salir.pack(side="left", padx=10)

root.mainloop()