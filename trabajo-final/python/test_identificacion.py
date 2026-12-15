"""Pruebas de la identificacion del residuo de dinamica inversa (IA B, S16).

Correr desde la raiz del repositorio:
    python -m unittest discover -s trabajo-final/python -v
"""

import unittest

import numpy as np

import control as ct
import dinamica as dn
import identificacion as idn

P = dn.parametros()


class TestPlantaReal(unittest.TestCase):
    def test_desajuste_de_s16(self):
        pr = idn.planta_real(P)
        np.testing.assert_allclose(pr["k"], 0.7 * P["k"])
        np.testing.assert_allclose(pr["c"], 1.4 * P["c"])
        np.testing.assert_allclose(pr["friccion_coulomb"], [0.05, 0.05, 0.05])
        self.assertEqual(pr["vel_friccion"], 0.01)
        self.assertNotIn("friccion_coulomb", P)  # no modifica los nominales
        np.testing.assert_allclose(P["k"], [1.66, 1.66, 1.66])


class TestExcitacion(unittest.TestCase):
    def test_queda_en_la_region_y_las_derivadas_son_consistentes(self):
        t = np.arange(0.0, 10.0, 1e-3)
        for semilla in range(5):
            q, qd, qdd = idn.excitacion(t, np.random.default_rng(semilla))
            self.assertTrue(np.all(q >= idn.REGION[:, :1]) and np.all(q <= idn.REGION[:, 1:]))
            np.testing.assert_allclose(np.gradient(q, t, axis=1)[:, 1:-1], qd[:, 1:-1], atol=1e-4)
            np.testing.assert_allclose(np.gradient(qd, t, axis=1)[:, 1:-1], qdd[:, 1:-1], atol=1e-3)
            self.assertGreater(np.max(np.abs(qd)), 0.5)  # excita de verdad


class TestDataset(unittest.TestCase):
    def test_el_objetivo_es_el_residuo_real_menos_nominal(self):
        X, Y = idn.generar_dataset(4, P, semilla=1, ruido=0.0)
        self.assertEqual(X.shape[1], 10)
        self.assertEqual(Y.shape, (X.shape[0], 3))
        self.assertEqual(set(np.unique(X[:, 9])), {0.0, 1.0})
        pr = idn.planta_real(P)
        prc = ct.con_carga(pr, 0.04)
        for x, y in zip(X[::97], Y[::97]):
            q, qd, qdd, pinza = x[:3], x[3:6], x[6:9], x[9]
            real = dn.par(q, qd, qdd, prc if pinza else pr)
            np.testing.assert_allclose(y, real - dn.par(q, qd, qdd, P), atol=1e-12)

    def test_ruido_de_medicion(self):
        X, Y0 = idn.generar_dataset(4, P, semilla=1, ruido=0.0)
        _, Y1 = idn.generar_dataset(4, P, semilla=1, ruido=0.01)
        self.assertAlmostEqual(np.std(Y1 - Y0), 0.01, delta=0.001)


class _Eco:
    """Modelo falso: devuelve la entrada pinza en las tres salidas."""

    def predecir(self, x):
        return np.full(3, x[9])


class TestCompensacion(unittest.TestCase):
    def test_la_pinza_se_activa_entre_agarre_y_suelta(self):
        tarea = ct.tarea_pick_and_place(P)
        comp = idn.compensacion_red(_Eco(), tarea)
        z = np.zeros(3)
        self.assertEqual(comp(2.4, z, z, z)[0], 0.0)
        self.assertEqual(comp(2.5, z, z, z)[0], 1.0)
        self.assertEqual(comp(5.9, z, z, z)[0], 1.0)
        self.assertEqual(comp(6.0, z, z, z)[0], 0.0)

    def test_compensacion_deseada_usa_la_referencia(self):
        # La red recibe (q_d, qd_d, qdd_d, pinza), no la medicion con ruido.
        class Copia:
            def predecir(self, x):
                return x[:3].copy()
        tarea = ct.tarea_pick_and_place(P)
        comp = idn.compensacion_deseada(Copia(), tarea)
        t = 1.0
        medida = np.array([9.0, 9.0, 9.0])
        np.testing.assert_allclose(comp(t, medida, medida, medida), ct.referencia(t, tarea)[0])


class TestAprendizaje(unittest.TestCase):
    def test_la_red_aprende_el_residuo(self):
        # Entrenamiento corto: el error de validacion queda muy por debajo de la
        # dispersion del residuo (predecir siempre la media daria un cociente de 1).
        modelo, _ = idn.entrenar_residuo(P, n_tray=12, n_val=4, epocas=40, semilla=0)
        Xv, Yv = idn.generar_dataset(3, P, semilla=99, ruido=0.0)
        rmse = np.sqrt(np.mean((modelo.predecir(Xv) - Yv) ** 2, axis=0))
        self.assertTrue(np.all(rmse < 0.3 * np.std(Yv, axis=0)), rmse / np.std(Yv, axis=0))


if __name__ == "__main__":
    unittest.main()
