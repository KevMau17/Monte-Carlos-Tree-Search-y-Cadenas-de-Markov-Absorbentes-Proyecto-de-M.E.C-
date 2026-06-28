import sys
import os

sys.path.insert(0, os.getcwd())

import numpy as np
from MCTS_analisis import *
from Conecta4 import Cone4

iteraciones= np.logspace(0, 3, num=5)
#iteraciones= np.linspace(0, 50, num=50)

np.save("./Analisis_CMA/iteraciones.npy", iteraciones)

tau_vals=np.zeros_like(iteraciones)
B_gana1_vals=np.zeros_like(iteraciones)
B_gana2_vals=np.zeros_like(iteraciones)
B_empate_vals=np.zeros_like(iteraciones)
id=0

print(f"Expandiendo Arbol")

todos_arbol = expandir_arbol_completo(Cone4)

for it in iteraciones:

    it=int(it)

    todos=todos_arbol

    print(f"{it} iteraciones: Algoritmo MCTS")
    todos = MCTSmet(todos, iteraciones=it, c=1.5)

    P, trans, absorb = construir_P(todos)

    print(f"{it} iteraciones: Construyendo Canonica")
    P_can, Q, R, orden = construir_canonica(P, trans, absorb)

    tau_0, B_0 = analizar_CMA(Q, R, j0=0)

    idx_g1, idx_g2, idx_e = particion_resultados(todos, absorb)

    B_gana1  = B_0[idx_g1].sum()
    B_gana2 = B_0[idx_g2].sum()
    B_empate = B_0[idx_e].sum()

    print(B_gana1, B_gana2, B_empate, B_gana1+B_gana2+B_empate)
    print(tau_0)
    
    tau_vals[id]=tau_0
    B_gana1_vals[id]=B_gana1
    B_gana2_vals[id]=B_gana2
    B_empate_vals[id]=B_empate
    id+=1

np.save("./Analisis_CMA/tau_vals.npy",tau_vals)
np.save("./Analisis_CMA/B_gana1_vals.npy",B_gana1_vals)
np.save("./Analisis_CMA/B_gana2_vals.npy",B_gana2_vals)
np.save("./Analisis_CMA/B_empate_vals.npy",B_empate_vals)

