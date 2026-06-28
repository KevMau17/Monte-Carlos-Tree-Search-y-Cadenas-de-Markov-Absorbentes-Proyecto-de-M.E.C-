import sys
import os

sys.path.insert(0, os.getcwd())

import matplotlib.pyplot as plt
from Torneo import*
from Gato import *
from Damas import *
from Conecta4 import *

j2=5000
partidas=20
juego=Cone4
iteraciones   = [1, 10, 100, 500, 1000, 5000]
victorias=[]
derrotas=[]
empates=[]

for it in iteraciones:
    v, d, e = torneo(juego, it,j2,  partidas=partidas, progreso=True)
    victorias.append(100*v/partidas)
    derrotas.append(100*d/partidas)
    empates.append(100*e/partidas)

plt.figure(figsize=(8,5))

plt.plot(iteraciones, victorias, 'o-', label='Victorias')
plt.plot(iteraciones, derrotas,  's-', label='Derrotas')
plt.plot(iteraciones, empates,   '^-', label='Empates')

plt.xscale("log")
plt.xlabel("Iteraciones de J1")
plt.ylabel("Porcentaje (%)")
plt.title(f"Visualización de desempeño para el juego Conecta 4: \n J1 vs J2 = {j2} iteraciones")
plt.legend()
plt.grid(True)

plt.savefig(f"./Desempeño_MCTS/Cone4_vs{j2}.png")
plt.show()

