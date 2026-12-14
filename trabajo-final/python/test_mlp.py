"""Pruebas del MLP en numpy.

Correr desde la raiz del repositorio:
    python -m unittest discover -s trabajo-final/python -v
"""

import os
import tempfile
import unittest

import numpy as np

from mlp import MLP, Normalizador


class TestNormalizador(unittest.TestCase):
    def test_inversa_de_transformar_devuelve_los_datos(self):
        X = np.random.default_rng(1).normal(3.0, 5.0, size=(50, 4))
        n = Normalizador().ajustar(X)
        np.testing.assert_allclose(n.inversa(n.transformar(X)), X, rtol=0, atol=1e-12)

    def test_transformar_da_media_cero_y_desviacion_uno(self):
        X = np.random.default_rng(2).normal(-2.0, 7.0, size=(200, 3))
        Z = Normalizador().ajustar(X).transformar(X)
        np.testing.assert_allclose(Z.mean(axis=0), 0.0, atol=1e-12)
        np.testing.assert_allclose(Z.std(axis=0), 1.0, atol=1e-12)


class TestGradiente(unittest.TestCase):
    def test_gradientes_analiticos_contra_diferencias_centrales(self):
        rng = np.random.default_rng(3)
        X, Y = rng.normal(size=(6, 3)), rng.normal(size=(6, 2))
        red = MLP([3, 5, 4, 2], semilla=4)
        analiticos = red.gradientes(X, Y)
        h = 1e-6
        params = red.parametros()
        self.assertEqual(len(analiticos), len(params))
        for g, w in zip(analiticos, params):
            num = np.zeros_like(w)
            for idx in np.ndindex(w.shape):
                w0 = w[idx]
                w[idx] = w0 + h
                lp = red.perdida(X, Y)
                w[idx] = w0 - h
                lm = red.perdida(X, Y)
                w[idx] = w0
                num[idx] = (lp - lm) / (2 * h)
            rel = np.linalg.norm(g - num) / max(np.linalg.norm(g) + np.linalg.norm(num), 1e-12)
            self.assertLess(rel, 1e-6)


class TestEntrenamiento(unittest.TestCase):
    def _datos_seno(self):
        rng = np.random.default_rng(5)
        x = rng.uniform(-np.pi, np.pi, size=(800, 1))
        xv = rng.uniform(-np.pi, np.pi, size=(200, 1))
        return x, np.sin(x), xv, np.sin(xv)

    def test_ajusta_seno_con_mse_de_validacion_menor_a_1e3(self):
        x, y, xv, yv = self._datos_seno()
        red = MLP([1, 16, 16, 1], semilla=0)
        hist = red.entrenar(x, y, xv, yv, epocas=150, lote=64, tasa=3e-3, semilla=0)
        self.assertEqual(len(hist["perdida_entrenamiento"]), 150)
        self.assertEqual(len(hist["perdida_validacion"]), 150)
        mse = np.mean((red.predecir(xv) - yv) ** 2)
        self.assertLess(mse, 1e-3)

    def test_misma_semilla_da_mismos_pesos_y_predicciones(self):
        x, y, xv, yv = self._datos_seno()
        redes = []
        for _ in range(2):
            r = MLP([1, 8, 1], semilla=7)
            r.entrenar(x, y, xv, yv, epocas=5, lote=64, tasa=1e-2, semilla=9)
            redes.append(r)
        for a, b in zip(redes[0].parametros(), redes[1].parametros()):
            np.testing.assert_array_equal(a, b)
        np.testing.assert_array_equal(redes[0].predecir(xv), redes[1].predecir(xv))

    def test_guardar_y_cargar_dan_las_mismas_predicciones(self):
        x, y, xv, yv = self._datos_seno()
        r = MLP([1, 8, 1], semilla=1)
        r.entrenar(x, y, xv, yv, epocas=5, lote=64, tasa=1e-2, semilla=1)
        with tempfile.TemporaryDirectory() as d:
            ruta = os.path.join(d, "red.npz")
            r.guardar(ruta)
            r2 = MLP.cargar(ruta)
        np.testing.assert_array_equal(r.predecir(xv), r2.predecir(xv))
        self.assertEqual(r2.tamanos, r.tamanos)


if __name__ == "__main__":
    unittest.main()
