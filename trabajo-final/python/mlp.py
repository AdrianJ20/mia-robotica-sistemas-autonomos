"""Perceptron multicapa en numpy (solo numpy, sin librerias de aprendizaje).

Capas densas, tanh en las ocultas, salida lineal, perdida MSE, retropropagacion
y Adam. La normalizacion de entradas y salidas se hace dentro del modelo (se
ajusta con los datos de entrenamiento), asi que predecir() recibe y devuelve
unidades fisicas.

Uso tipico:
    red = MLP([3, 64, 64, 3], semilla=0)
    hist = red.entrenar(X, Y, Xv, Yv, epocas=100, lote=128)
    Yh = red.predecir(X)
    red.guardar("red.npz");  red2 = MLP.cargar("red.npz")
"""

import numpy as np


class Normalizador:
    """Normalizacion por columna: z = (x - media) / desviacion."""

    def __init__(self, media=None, desviacion=None):
        self.media = media
        self.desviacion = desviacion

    def ajustar(self, X):
        X = np.asarray(X, dtype=float)
        self.media = X.mean(axis=0)
        d = X.std(axis=0)
        self.desviacion = np.where(d > 1e-12, d, 1.0)  # columna constante: no dividir por 0
        return self

    def transformar(self, X):
        return (np.asarray(X, dtype=float) - self.media) / self.desviacion

    def inversa(self, Z):
        return np.asarray(Z, dtype=float) * self.desviacion + self.media


class MLP:
    """Red densa con tamanos = [entradas, ocultas..., salidas]."""

    def __init__(self, tamanos, semilla=0):
        self.tamanos = [int(t) for t in tamanos]
        rng = np.random.default_rng(semilla)
        self.W, self.b = [], []
        for n_ent, n_sal in zip(self.tamanos[:-1], self.tamanos[1:]):
            limite = np.sqrt(6.0 / (n_ent + n_sal))  # Xavier/Glorot uniforme
            self.W.append(rng.uniform(-limite, limite, size=(n_ent, n_sal)))
            self.b.append(np.zeros(n_sal))
        self.norm_x = Normalizador(np.zeros(self.tamanos[0]), np.ones(self.tamanos[0]))
        self.norm_y = Normalizador(np.zeros(self.tamanos[-1]), np.ones(self.tamanos[-1]))

    # ---- nucleo en el espacio normalizado ----
    def parametros(self):
        """Lista [W1, b1, W2, b2, ...] de arreglos modificables in situ."""
        return [a for par in zip(self.W, self.b) for a in par]

    def _adelante(self, Z):
        activaciones = [Z]
        for i, (W, b) in enumerate(zip(self.W, self.b)):
            Z = Z @ W + b
            if i < len(self.W) - 1:
                Z = np.tanh(Z)
            activaciones.append(Z)
        return activaciones

    def perdida(self, X, Y):
        """MSE (promedio sobre muestras y salidas) entre datos YA normalizados."""
        return float(np.mean((self._adelante(X)[-1] - Y) ** 2))

    def gradientes(self, X, Y):
        """Gradiente de la perdida MSE respecto de [W1, b1, W2, b2, ...] (datos normalizados)."""
        act = self._adelante(X)
        n, m = Y.shape
        delta = 2.0 * (act[-1] - Y) / (n * m)
        grads = [None] * (2 * len(self.W))
        for i in range(len(self.W) - 1, -1, -1):
            grads[2 * i] = act[i].T @ delta
            grads[2 * i + 1] = delta.sum(axis=0)
            if i > 0:
                delta = (delta @ self.W[i].T) * (1.0 - act[i] ** 2)
        return grads

    # ---- unidades fisicas ----
    def predecir(self, X):
        """Prediccion en unidades fisicas; acepta un vector o una matriz (n, entradas)."""
        X = np.asarray(X, dtype=float)
        una = X.ndim == 1
        Y = self.norm_y.inversa(self._adelante(self.norm_x.transformar(np.atleast_2d(X)))[-1])
        return Y[0] if una else Y

    def entrenar(self, X, Y, X_val, Y_val, epocas, lote, tasa=1e-3, semilla=0,
                 beta1=0.9, beta2=0.999, eps=1e-8):
        """Adam con minilotes barajados por la semilla. Conserva los pesos de mejor
        validacion. Devuelve {'perdida_entrenamiento': [...], 'perdida_validacion': [...]}
        (MSE normalizado por epoca)."""
        self.norm_x.ajustar(X)
        self.norm_y.ajustar(Y)
        Zx, Zy = self.norm_x.transformar(X), self.norm_y.transformar(Y)
        Vx, Vy = self.norm_x.transformar(X_val), self.norm_y.transformar(Y_val)
        rng = np.random.default_rng(semilla)
        params = self.parametros()
        m = [np.zeros_like(a) for a in params]
        v = [np.zeros_like(a) for a in params]
        paso = 0
        hist = {"perdida_entrenamiento": [], "perdida_validacion": []}
        mejor, mejores = np.inf, [a.copy() for a in params]
        n = len(Zx)
        for _ in range(epocas):
            orden = rng.permutation(n)
            for ini in range(0, n, lote):
                idx = orden[ini:ini + lote]
                g = self.gradientes(Zx[idx], Zy[idx])
                paso += 1
                for a, ga, ma, va in zip(params, g, m, v):
                    ma *= beta1
                    ma += (1 - beta1) * ga
                    va *= beta2
                    va += (1 - beta2) * ga**2
                    a -= tasa * (ma / (1 - beta1**paso)) / (np.sqrt(va / (1 - beta2**paso)) + eps)
            hist["perdida_entrenamiento"].append(self.perdida(Zx, Zy))
            pv = self.perdida(Vx, Vy)
            hist["perdida_validacion"].append(pv)
            if pv < mejor:
                mejor, mejores = pv, [a.copy() for a in params]
        for a, mejor_a in zip(params, mejores):
            a[...] = mejor_a
        return hist

    # ---- persistencia ----
    def guardar(self, ruta):
        """Guarda tamanos, pesos y normalizadores en un .npz."""
        datos = {"tamanos": np.array(self.tamanos),
                 "x_media": self.norm_x.media, "x_desv": self.norm_x.desviacion,
                 "y_media": self.norm_y.media, "y_desv": self.norm_y.desviacion}
        for i, (W, b) in enumerate(zip(self.W, self.b)):
            datos[f"W{i}"], datos[f"b{i}"] = W, b
        np.savez(ruta, **datos)

    @classmethod
    def cargar(cls, ruta):
        """Reconstruye un MLP guardado con guardar()."""
        d = np.load(ruta)
        red = cls(d["tamanos"].tolist())
        red.W = [d[f"W{i}"].copy() for i in range(len(red.W))]
        red.b = [d[f"b{i}"].copy() for i in range(len(red.b))]
        red.norm_x = Normalizador(d["x_media"], d["x_desv"])
        red.norm_y = Normalizador(d["y_media"], d["y_desv"])
        return red
