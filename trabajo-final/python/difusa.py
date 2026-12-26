"""Sistema de inferencia difusa de Mamdani, sin toolbox.

Cada variable tiene conjuntos triangulares definidos por sus picos: el conjunto i vale 1 en
picos[i] y baja a 0 en los picos vecinos; los extremos saturan. Asi las pertenencias siempre
suman 1. La tabla de inferencia guarda, para cada combinacion de conjuntos de entrada, el
indice del conjunto de salida. Inferencia: minimo para el "y" y para recortar la salida,
maximo para agregar las reglas y centroide para obtener un numero. Una celda con -1 es una regla
que falta; si ninguna regla se activa la salida es 0.
"""

import numpy as np


def pertenencias(x, picos):
    """Grado de pertenencia de x a cada conjunto triangular de la particion."""
    if np.ndim(x):
        return np.array([np.interp(x, picos, fila) for fila in np.eye(len(picos))])
    w = np.zeros(len(picos))
    i = int(np.searchsorted(picos, x))
    if i == 0 or i == len(picos):
        w[min(i, len(picos) - 1)] = 1.0
    else:   # x cae entre dos picos: solo esos dos conjuntos se activan
        w[i] = (x - picos[i - 1]) / (picos[i] - picos[i - 1])
        w[i - 1] = 1.0 - w[i]
    return w


class SistemaMamdani:
    """entradas: picos de cada variable de entrada; tabla: indices de salida; n: puntos de la
    malla con la que se calcula el centroide sobre el universo de salida."""

    def __init__(self, entradas, tabla, salida, n=241):
        self.entradas = [np.asarray(p, dtype=float) for p in entradas]
        self.tabla = np.asarray(tabla, dtype=int)
        self.salida = np.asarray(salida, dtype=float)
        if self.tabla.shape != tuple(len(p) for p in self.entradas):
            raise ValueError("la tabla no tiene una celda por combinacion de conjuntos de entrada")
        self.u = np.linspace(self.salida[0], self.salida[-1], n)
        self.mu_salida = pertenencias(self.u, self.salida)

    def activaciones(self, *x):
        """Fuerza de cada regla: el minimo de las pertenencias de sus antecedentes."""
        w = pertenencias(x[0], self.entradas[0])
        for xi, picos in zip(x[1:], self.entradas[1:]):
            w = np.minimum(w[..., None], pertenencias(xi, picos))
        return w

    def salida_agregada(self, *x):
        """Conjunto difuso de salida sobre la malla u, antes del centroide."""
        w = self.activaciones(*x)
        alfa = np.zeros(len(self.salida))
        hay = self.tabla >= 0
        np.maximum.at(alfa, self.tabla[hay], w[hay])
        return np.max(np.minimum(alfa[:, None], self.mu_salida), axis=0)

    def inferir(self, *x):
        mu = self.salida_agregada(*x)
        area = np.sum(mu)
        return float(np.sum(self.u * mu) / area) if area > 0 else 0.0
