"""Pruebas de la evaluacion de robustez (fase 3, S17).

Correr desde la raiz del repositorio:
    python -m unittest discover -s trabajo-final/python -v
"""

import unittest

import numpy as np

import control as ct
import dinamica as dn
import identificacion as idn
import robustez as rb

P = dn.parametros()
TAREA = ct.tarea_pick_and_place(P)


class TestPlantaPerturbada(unittest.TestCase):
    def test_queda_dentro_de_las_tolerancias_alrededor_de_la_planta_real(self):
        pr = idn.planta_real(P)
        tol = rb.TOLERANCIAS
        for semilla in range(20):
            pp, masa = rb.planta_perturbada(P, np.random.default_rng(semilla))
            for m in ("m1", "m2", "m3"):
                self.assertLessEqual(abs(pp[m] / pr[m] - 1), tol["masa"] + 1e-12)
            for i in ("I1", "I2", "I3"):
                r = np.diag(pp[i]) / np.diag(pr[i])
                self.assertTrue(np.all(np.abs(r - 1) <= tol["masa"] + 1e-12))
                self.assertTrue(np.allclose(r, r[0]))  # escala la matriz entera
            self.assertTrue(np.all(np.abs(pp["k"] / pr["k"] - 1) <= tol["k"] + 1e-12))
            self.assertTrue(np.all(np.abs(pp["c"] / pr["c"] - 1) <= tol["c"] + 1e-12))
            lo, hi = tol["coulomb"]
            self.assertTrue(np.all((pp["friccion_coulomb"] >= lo) & (pp["friccion_coulomb"] <= hi)))
            self.assertTrue(tol["carga"][0] <= masa <= tol["carga"][1])

    def test_reproducible_y_no_modifica_los_nominales(self):
        a, ma = rb.planta_perturbada(P, np.random.default_rng(7))
        b, mb = rb.planta_perturbada(P, np.random.default_rng(7))
        self.assertEqual(ma, mb)
        np.testing.assert_array_equal(a["k"], b["k"])
        self.assertNotIn("friccion_coulomb", P)
        self.assertEqual(P["m3"], 0.14752)


class TestSensor(unittest.TestCase):
    def test_sin_ruido_ni_retardo_mide_la_posicion_exacta(self):
        vistos = []
        ley = rb.con_sensor(lambda t, x: vistos.append(x.copy()) or np.zeros(3), 1e-3,
                            np.random.default_rng(0), sigma_q=0.0, retardo=0)
        x = np.array([0.1, 0.2, 0.3, 0.0, 0.0, 0.0])
        ley(0.0, x)
        np.testing.assert_array_equal(vistos[0][:3], x[:3])

    def test_la_velocidad_filtrada_converge_en_una_rampa(self):
        dt, v = 1e-3, np.array([0.5, -1.0, 2.0])
        vistos = []
        ley = rb.con_sensor(lambda t, x: vistos.append(x.copy()) or np.zeros(3), dt,
                            np.random.default_rng(0), sigma_q=0.0, retardo=0)
        for n in range(300):
            ley(n * dt, np.concatenate([v * n * dt, v if n else np.zeros(3)]))
        np.testing.assert_allclose(vistos[-1][3:], v, rtol=1e-6)

    def test_retardo_de_un_paso(self):
        ley = rb.con_sensor(lambda t, x: np.full(3, t), 1e-3, np.random.default_rng(0),
                            sigma_q=0.0, retardo=1)
        x = np.zeros(6)
        salidas = [ley(t, x)[0] for t in (0.0, 0.001, 0.002)]
        self.assertEqual(salidas, [0.0, 0.0, 0.001])

    def test_ruido_de_posicion(self):
        vistos = []
        ley = rb.con_sensor(lambda t, x: vistos.append(x.copy()) or np.zeros(3), 1e-3,
                            np.random.default_rng(1), sigma_q=1e-3, retardo=0)
        for n in range(4000):
            ley(n * 1e-3, np.zeros(6))
        self.assertAlmostEqual(np.std(np.array(vistos)[:, :3]), 1e-3, delta=1e-4)


class TestMetricas(unittest.TestCase):
    def test_obstaculo(self):
        q_ref = np.array([ct.referencia(t, TAREA)[0] for t in np.arange(0, TAREA["tf"], 0.01)])
        self.assertFalse(rb.dentro_obstaculo(q_ref, TAREA, P))
        q_abajo = ci_inversa((0.32, 0.0, 0.10))
        self.assertTrue(rb.dentro_obstaculo(np.vstack([q_ref, q_abajo]), TAREA, P))

    def test_variacion_del_par(self):
        self.assertEqual(rb.variacion_par(np.ones((50, 3))), 0.0)
        tau = np.zeros((4, 3))
        tau[:, 1] = [0.0, 1.0, 0.0, 1.0]
        self.assertAlmostEqual(rb.variacion_par(tau), 1.0)

    def test_corrida_ideal_tiene_exito(self):
        # Par calculado (con y sin integral) con el modelo exacto, sin carga ni ruido: exito.
        for c in ("ct", "ct_pid"):
            m = rb.evaluar_corrida(c, P, TAREA, P, 0.0, ct.ganancias(P, TAREA), None,
                                   np.random.default_rng(0), ruido=False)
            self.assertTrue(m["exito"], c)
            self.assertLess(m["error_suelta_mm"], 1.0, c)
        with self.assertRaises(ValueError):
            rb.evaluar_corrida("otro", P, TAREA, P, 0.0, ct.ganancias(P, TAREA), None,
                               np.random.default_rng(0))
        for k in ("max_punta_mm", "variacion_par", "frac_saturacion", "obstaculo"):
            self.assertIn(k, m)


def ci_inversa(xyz):
    import cinematica as ci
    return ci.inversa(np.array(xyz), P, codo=-1, cintura=1)


if __name__ == "__main__":
    unittest.main()
