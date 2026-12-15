"""Pruebas de la demo animada (fase 3, S18).

Correr desde la raiz del repositorio:
    python -m unittest discover -s trabajo-final/python -v
"""

import os
import tempfile
import unittest

import numpy as np

import control as ct
import demo
import dinamica as dn

P = dn.parametros()
TAREA = ct.tarea_pick_and_place(P)


class TestGeometria(unittest.TestCase):
    def test_articulaciones_y_largos(self):
        for q in np.random.default_rng(2).uniform(-1.5, 1.5, (5, 3)):
            pos = demo.posiciones(q, P)
            self.assertEqual(pos.shape, (4, 3))
            np.testing.assert_allclose(pos[0], 0.0)
            np.testing.assert_allclose(pos[-1], dn.punta(q, P), atol=1e-15)
            largos = np.linalg.norm(np.diff(pos, axis=0), axis=1)
            np.testing.assert_allclose(largos, [P["l1"], P["l2"], P["l3"]], atol=1e-15)


class TestPieza(unittest.TestCase):
    def test_reposa_en_a_viaja_con_la_pinza_y_queda_donde_se_solto(self):
        punta = np.array([0.1, 0.2, 0.3])
        soltada = np.array([0.31, -0.17, 0.07])
        np.testing.assert_allclose(demo.pieza(1.0, punta, TAREA, soltada), TAREA["xyz"]["A"])
        np.testing.assert_allclose(demo.pieza(3.0, punta, TAREA, soltada), punta)
        np.testing.assert_allclose(demo.pieza(7.0, punta, TAREA, soltada), soltada)


class TestAnimacion(unittest.TestCase):
    def test_escribe_un_gif(self):
        corta = dict(TAREA, tf=0.2)
        res = ct.simular_lazo(lambda t, x: ct.ley_par_calculado(t, x, corta, P, ct.ganancias(P, corta)),
                              corta, P, dt=1e-3, p_planta=lambda t: P)
        with tempfile.TemporaryDirectory() as d:
            ruta = os.path.join(d, "demo.gif")
            demo.animar([("A", res), ("B", res)], corta, P, ruta, fps=10)
            self.assertGreater(os.path.getsize(ruta), 1000)


if __name__ == "__main__":
    unittest.main()
