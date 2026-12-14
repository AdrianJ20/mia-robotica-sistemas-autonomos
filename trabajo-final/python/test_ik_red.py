"""Pruebas de la cinematica inversa con red neuronal (IA A).

Correr desde la raiz del repositorio:
    python -m unittest discover -s trabajo-final/python -v
"""

import unittest

import numpy as np

import dinamica as dn
import ik_red


class TestDataset(unittest.TestCase):
    def test_dataset_cumple_las_restricciones_de_s15(self):
        p = dn.parametros()
        X, Q = ik_red.generar_dataset(500, p, semilla=3)
        self.assertEqual(X.shape, (500, 3))
        self.assertEqual(Q.shape, (500, 3))
        lim = p["limites"]
        self.assertTrue(np.all(Q >= lim[:, 0]) and np.all(Q <= lim[:, 1]))
        self.assertTrue(np.all(Q[:, 2] < 0))
        self.assertTrue(np.all(np.abs(Q[:, 0]) <= np.pi / 2))
        self.assertTrue(np.all(np.hypot(X[:, 0], X[:, 1]) > 0.05))
        for x, q in zip(X, Q):
            np.testing.assert_allclose(x, dn.punta(q, p), atol=1e-12)

    def test_misma_semilla_mismo_dataset(self):
        p = dn.parametros()
        a = ik_red.generar_dataset(50, p, semilla=1)
        b = ik_red.generar_dataset(50, p, semilla=1)
        np.testing.assert_array_equal(a[0], b[0])


class TestRed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = dn.parametros()
        cls.modelo, _ = ik_red.entrenar_ik(cls.p, n_entrenamiento=3000, n_validacion=500,
                                           epocas=60, semilla=0)
        cls.X, cls.Q = ik_red.generar_dataset(200, cls.p, semilla=99)

    def _error_punta(self, Qh):
        return np.array([np.linalg.norm(dn.punta(q, self.p) - x) for q, x in zip(Qh, self.X)])

    def test_red_supera_con_margen_a_predecir_la_media(self):
        base = self._error_punta(np.tile(self.Q.mean(axis=0), (len(self.X), 1)))
        red = self._error_punta(ik_red.inversa_red(self.X, self.modelo))
        self.assertLess(red.mean(), 0.5 * base.mean())

    def test_inversa_red_acepta_un_punto(self):
        q = ik_red.inversa_red(self.X[0], self.modelo)
        self.assertEqual(q.shape, (3,))

    def test_hibrida_converge_a_menos_de_1e9_m(self):
        for x in self.X[:8]:
            q, it = ik_red.inversa_hibrida(x, self.modelo, self.p)
            self.assertLess(np.linalg.norm(dn.punta(q, self.p) - x), 1e-9)
            self.assertGreaterEqual(it, 0)

    def test_evaluar_devuelve_todas_las_claves_finitas(self):
        r = ik_red.evaluar(self.modelo, self.p, self.X[:30], self.Q[:30])
        claves = ["error_punta_media_mm", "error_punta_p95_mm", "error_punta_max_mm",
                  "error_articular_medio_deg", "error_articular_max_deg",
                  "tiempo_red_us", "tiempo_geometrica_us",
                  "iter_dls_home_media", "iter_hibrida_media",
                  "fallas_dls_home", "fallas_hibrida"]
        for k in claves:
            self.assertIn(k, r)
            self.assertTrue(np.isfinite(r[k]), k)


if __name__ == "__main__":
    unittest.main()
