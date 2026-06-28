import sys
import os

sys.path.insert(0, os.getcwd())

import matplotlib.pyplot as plt
import numpy as np

iteraciones=np.load("./Analisis_CMA/iteraciones.npy")
tau_vals=np.load("./Analisis_CMA/tau_vals.npy")
B_gana1_vals=np.load("./Analisis_CMA/B_gana1_vals.npy")
B_gana2_vals=np.load("./Analisis_CMA/B_gana2_vals.npy")
B_empate_vals=np.load("./Analisis_CMA/B_empate_vals.npy")


plt.plot(iteraciones, tau_vals, marker='o')
plt.title("Tiempo de absorción desde la raíz contra n° de iteraciones")
plt.ylabel(r"Tiempo de absorción ($\tau_0$)")
plt.xlabel("Número de iteraciones")
'''

plt.plot(iteraciones, B_gana1_vals, 'o-', label='Gana 1')
plt.plot(iteraciones, B_gana2_vals,  's-', label='Gana 2')
plt.plot(iteraciones, B_empate_vals,   '^-', label='Empate')

plt.title("Probabilidades de absorción desde la raíz contra n° de iteraciones")
plt.ylabel(r"Probabilidad de absorción ($B_N$)")
plt.xlabel("Número de iteraciones")
plt.legend()
'''

plt.show()