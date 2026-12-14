"""Pruebas de la cinematica compartida por el control y la IA.

Correr desde la raiz del repositorio:
    python -m unittest discover -s trabajo-final/python -v
"""

import unittest

import numpy as np

import cinematica as cin
import dinamica as dn

RNG = np.random.default_rng(11)


def _posturas_en_limites(n, p):
    lim = p["limites"]
    return RNG.uniform(lim[:, 0], lim[:, 1], size=(n, 3))


class TestJacobiano(unittest.TestCase):
    def setUp(self):
        self.p = dn.parametros()

    def test_jacobiano_por_diferencias_centrales(self):
        h = 1e-6
        for q in _posturas_en_limites(10, self.p):
            num = np.column_stack([(dn.punta(q + h * e, self.p) - dn.punta(q - h * e, self.p)) / (2 * h)
                                   for e in np.eye(3)])
            np.testing.assert_allclose(cin.jacobiano(q, self.p), num, atol=1e-9)

    def test_determinante_cerrado_del_parcial(self):
        # det J = -A l2 l3 sin(q3), con A = l2 c2 + l3 c23 (jacobiano_posicion.m del parcial)
        for q in _posturas_en_limites(10, self.p):
            a = self.p["l2"] * np.cos(q[1]) + self.p["l3"] * np.cos(q[1] + q[2])
            esperado = -a * self.p["l2"] * self.p["l3"] * np.sin(q[2])
            self.assertAlmostEqual(np.linalg.det(cin.jacobiano(q, self.p)), esperado, places=12)


class TestInversa(unittest.TestCase):
    def setUp(self):
        self.p = dn.parametros()

    def test_inversa_recupera_la_postura_del_parcial(self):
        # salida.md del parcial: cintura +, codo - devuelve q = (0.4, 0.7, -0.8)
        q = np.array([0.4, 0.7, -0.8])
        np.testing.assert_allclose(cin.inversa(dn.punta(q, self.p), self.p, codo=-1, cintura=1), q, atol=1e-12)

    def test_inversa_ida_y_vuelta_en_las_cuatro_ramas(self):
        for q in _posturas_en_limites(20, self.p):
            xyz = dn.punta(q, self.p)
            for codo in (1, -1):
                for cintura in (1, -1):
                    qs = cin.inversa(xyz, self.p, codo=codo, cintura=cintura)
                    np.testing.assert_allclose(dn.punta(qs, self.p), xyz, atol=1e-12)

    def test_inversa_rechaza_un_punto_fuera_de_alcance(self):
        with self.assertRaises(ValueError):
            cin.inversa(np.array([0.6, 0.0, 0.04]), self.p)

    def test_inversa_rechaza_un_punto_en_el_eje_de_q1(self):
        with self.assertRaises(ValueError):
            cin.inversa(np.array([0.0, 0.0, 0.3]), self.p)


class TestMinimosCuadradosAmortiguados(unittest.TestCase):
    def setUp(self):
        self.p = dn.parametros()

    def test_dls_converge_desde_una_semilla_cercana(self):
        q = np.array([0.3, 0.6, -1.0])
        xyz = dn.punta(q, self.p)
        qs, iters = cin.inversa_dls(xyz, q + 0.2, self.p)
        np.testing.assert_allclose(dn.punta(qs, self.p), xyz, atol=1e-10)
        self.assertLess(iters, 50)

    def test_dls_no_diverge_en_una_singularidad(self):
        # codo estirado: q3 = 0, J singular. Con amortiguamiento el paso queda acotado.
        q0 = np.array([0.2, 0.4, 0.0])
        objetivo = dn.punta(np.array([0.2, 0.5, -0.3]), self.p)
        qs, _ = cin.inversa_dls(objetivo, q0, self.p)
        self.assertTrue(np.all(np.isfinite(qs)))
        np.testing.assert_allclose(dn.punta(qs, self.p), objetivo, atol=1e-8)


if __name__ == "__main__":
    unittest.main()
