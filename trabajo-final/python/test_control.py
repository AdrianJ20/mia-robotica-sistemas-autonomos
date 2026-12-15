"""Pruebas del control dinamico (PD + gravedad y par calculado) sobre la tarea pick and place.

Correr desde la raiz del repositorio:
    python -m unittest discover -s trabajo-final/python -v

Oraculos independientes: la carga se contrasta con M + m J^T J y G + m g J[2,:]
(masa puntual en la punta, via el jacobiano de cinematica.py), no con la formula de Steiner
que usa con_carga.
"""

import unittest

import numpy as np

import cinematica as ci
import control as ct
import dinamica as dn

P = dn.parametros()
TAREA = ct.tarea_pick_and_place(P)
RNG = np.random.default_rng(11)
Q_ALEATORIAS = RNG.uniform(-1.5, 1.5, size=(6, 3))
S9_GRADOS = np.array([[0, 90, -90], [29.4, 61.4, -79.4], [29.4, 43.8, -92.7], [29.4, 61.4, -79.4],
                      [-29.4, 61.4, -79.4], [-29.4, 43.8, -92.7], [-29.4, 61.4, -79.4], [0, 90, -90]])


def _tarea_constante(q, tf):
    """Tarea de referencia fija en q: sirve para probar regulacion."""
    return dict(TAREA, puntos=np.tile(q, (8, 1)), tf=tf)


class TestConCarga(unittest.TestCase):
    def test_masa_cero_equivale_al_nominal(self):
        pc = ct.con_carga(P, 0.0)
        for q in Q_ALEATORIAS:
            np.testing.assert_allclose(dn.masa(q, pc), dn.masa(q, P), atol=1e-14)
            np.testing.assert_allclose(dn.gravedad(q, pc), dn.gravedad(q, P), atol=1e-14)

    def test_no_modifica_los_parametros(self):
        m3 = P["m3"]
        ct.con_carga(P, 0.04)
        self.assertEqual(P["m3"], m3)

    def test_masa_puntual_en_la_punta(self):
        m = 0.04
        pc = ct.con_carga(P, m)
        for q in Q_ALEATORIAS:
            j = ci.jacobiano(q, P)
            np.testing.assert_allclose(dn.masa(q, pc), dn.masa(q, P) + m * j.T @ j, atol=1e-12)
            np.testing.assert_allclose(dn.gravedad(q, pc), dn.gravedad(q, P) + m * P["g"] * j[2, :], atol=1e-12)


class TestTarea(unittest.TestCase):
    def test_puntos_de_paso_s9(self):
        np.testing.assert_allclose(np.rad2deg(TAREA["puntos"]), S9_GRADOS, atol=0.1)
        lim = P["limites"]
        self.assertTrue(np.all(TAREA["puntos"] >= lim[:, 0]) and np.all(TAREA["puntos"] <= lim[:, 1]))

    def test_tiempos(self):
        self.assertAlmostEqual(TAREA["tf"], 8.5)
        np.testing.assert_allclose(TAREA["t_tramos"], [0, 1.5, 2.5, 3.5, 5.0, 6.0, 7.0, 8.5])
        self.assertAlmostEqual(TAREA["t_agarre"], 2.5)
        self.assertAlmostEqual(TAREA["t_suelta"], 6.0)

    def test_referencia_continua_y_en_reposo_en_los_puntos(self):
        eps = 1e-9
        for i, tb in enumerate(TAREA["t_tramos"]):
            q, qd, qdd = ct.referencia(tb, TAREA)
            np.testing.assert_allclose(q, TAREA["puntos"][i], atol=1e-12)
            np.testing.assert_allclose(qd, 0.0, atol=1e-12)
            qa, _, _ = ct.referencia(tb - eps, TAREA)
            qb, _, _ = ct.referencia(tb + eps, TAREA)
            np.testing.assert_allclose(qa, qb, atol=1e-7)
        q, qd, qdd = ct.referencia(20.0, TAREA)
        np.testing.assert_allclose(q, TAREA["puntos"][-1], atol=1e-12)
        np.testing.assert_allclose(qd, 0.0, atol=1e-12)

    def test_la_punta_no_entra_al_obstaculo(self):
        ob = TAREA["obstaculo"]
        for t in np.arange(0.0, 8.5 + 1e-9, 0.005):
            x, y, z = dn.punta(ct.referencia(t, TAREA)[0], P)
            dentro = (ob["x"][0] <= x <= ob["x"][1] and ob["y"][0] <= y <= ob["y"][1]
                      and z <= ob["z"][1])
            self.assertFalse(dentro, f"t={t:.3f} punta=({x:.3f},{y:.3f},{z:.3f})")


class TestParamsPlanta(unittest.TestCase):
    def test_carga_solo_entre_agarre_y_suelta(self):
        p = dict(P, friccion_coulomb=0.05)
        self.assertIs(ct.params_planta(2.4, TAREA, p), p)
        self.assertGreater(ct.params_planta(2.5, TAREA, p)["m3"], P["m3"])
        self.assertIs(ct.params_planta(6.0, TAREA, p), p)
        self.assertEqual(ct.params_planta(3.0, TAREA, p)["friccion_coulomb"], 0.05)


class TestLazo(unittest.TestCase):
    def test_par_calculado_exacto_sigue_la_referencia(self):
        # Con el modelo exacto el unico error es el del retenedor de orden cero (1 kHz):
        # es de primer orden en dt, asi que al bajar dt a la mitad tiene que bajar casi a la mitad.
        corta = dict(TAREA, tf=1.0)
        g = ct.ganancias(P, corta)
        ley = lambda t, x: ct.ley_par_calculado(t, x, corta, P, g)
        err = []
        for dt in (1e-3, 5e-4):
            res = ct.simular_lazo(ley, corta, P, dt=dt, p_planta=lambda t: P)
            err.append(np.max(np.abs(res["q"] - res["q_ref"])))
        self.assertLess(err[0], 5e-3)
        self.assertLess(err[1], 0.65 * err[0])

    def test_pd_g_regula_a_una_posicion(self):
        # El amortiguamiento c = 1.3 N m s/rad no se compensa y es mucho mayor que Kd3: la
        # articulacion 3 converge lento (constante ~ c/Kp3), por eso el horizonte es de 12 s (dt 2 ms).
        q_d = np.array([0.5, 0.8, -1.0])
        fija = _tarea_constante(q_d, 12.0)
        g = ct.ganancias(P, fija)
        ley = lambda t, x: ct.ley_pd_g(t, x, fija, P, g)
        res = ct.simular_lazo(ley, fija, P, dt=2e-3, p_planta=lambda t: P,
                              x0=np.concatenate([q_d + [0.1, -0.1, 0.08], np.zeros(3)]))
        self.assertLess(np.max(np.abs(res["q"][-1] - q_d)), 1e-3)

    def test_el_par_aplicado_respeta_la_saturacion(self):
        corta = dict(TAREA, tf=1.0)
        g = ct.ganancias(P, corta)
        ley = lambda t, x: ct.ley_pd_g(t, x, corta, P, g)
        res = ct.simular_lazo(ley, corta, P, tau_max=0.5, x0=np.concatenate([corta["puntos"][0] + 0.3, np.zeros(3)]))
        self.assertLessEqual(np.max(np.abs(res["tau"])), 0.5 + 1e-12)
        self.assertGreater(np.max(np.abs(res["tau"])), 0.5 - 1e-12)  # si saturo de verdad
        np.testing.assert_allclose(ct.saturar(np.array([9.0, -9.0, 1.0]), 5.0), [5.0, -5.0, 1.0])

    def test_ganancias_de_diseno_en_la_tarea_con_carga(self):
        # Criterio de diseno S12: con las ganancias por defecto el par calculado nominal
        # (sin conocer la carga) deja la punta a menos de 5 mm de la referencia en toda la
        # tarea S9, sin saturar, y el muestreo es al menos 100 veces el ancho de banda.
        g = ct.ganancias(P, TAREA)
        self.assertGreaterEqual((2 * np.pi / 1e-3) / g["wn"], 100)
        ley = lambda t, x: ct.ley_par_calculado(t, x, TAREA, P, g)
        m = ct.metricas(ct.simular_lazo(ley, TAREA, P), TAREA, P)
        self.assertLess(m["max_punta_mm"], 5.0)
        self.assertEqual(m["frac_saturacion"], 0.0)

    def test_compensacion_reduce_el_error_con_carga(self):
        carga = dict(TAREA, tf=1.5, t_agarre=0.0, t_suelta=99.0)
        g = ct.ganancias(P, carga)

        def hook(t, q, qd, qdd):
            return dn.par(q, qd, qdd, ct.params_planta(t, carga, P)) - dn.par(q, qd, qdd, P)

        def rmse(comp):
            ley = lambda t, x: ct.ley_par_calculado(t, x, carga, P, g, compensacion=comp)
            res = ct.simular_lazo(ley, carga, P, tau_max=100.0)
            return np.sqrt(np.mean((res["q"] - res["q_ref"]) ** 2))

        sin, con = rmse(None), rmse(hook)
        self.assertGreater(sin, 1e-5)
        self.assertLess(con, sin / 10)

    def test_metricas(self):
        corta = dict(TAREA, tf=1.0)
        g = ct.ganancias(P, corta)
        ley = lambda t, x: ct.ley_par_calculado(t, x, corta, P, g)
        res = ct.simular_lazo(ley, corta, P)
        m = ct.metricas(res, corta, P)
        for k in ("rmse_q_deg", "max_q_deg", "rmse_punta_mm", "max_punta_mm", "error_suelta_mm",
                  "max_tau", "frac_saturacion", "energia_J"):
            self.assertIn(k, m)
        self.assertEqual(len(m["max_tau"]), 3)
        self.assertLessEqual(m["rmse_q_deg"], m["max_q_deg"])
        self.assertLessEqual(m["rmse_punta_mm"], m["max_punta_mm"] + 1e-12)


class TestParCalculadoIntegral(unittest.TestCase):
    def test_polos_triples_en_menos_wn(self):
        g = ct.ganancias(P, TAREA, wn=10.0)
        # (s + wn)^3 = s^3 + 3 wn s^2 + 3 wn^2 s + wn^3
        np.testing.assert_allclose(g["kd_pid"], 30.0)
        np.testing.assert_allclose(g["kp_pid"], 300.0)
        np.testing.assert_allclose(g["ki_pid"], 1000.0)

    def test_anula_el_error_de_un_resorte_mal_conocido(self):
        # Planta con k x 0.7: el par calculado deja un error permanente; con la integral se anula.
        q_d = np.array([0.3, 0.6, -0.9])
        fija = _tarea_constante(q_d, 3.0)
        g = ct.ganancias(P, fija)
        pk = dict(P, k=0.7 * P["k"])
        x0 = np.concatenate([q_d, np.zeros(3)])
        sin = ct.simular_lazo(lambda t, x: ct.ley_par_calculado(t, x, fija, P, g), fija, P,
                              p_planta=lambda t: pk, x0=x0)
        con = ct.simular_lazo(ct.ley_par_calculado_pid(fija, P, g), fija, P,
                              p_planta=lambda t: pk, x0=x0)
        self.assertGreater(np.max(np.abs(sin["q"][-1] - q_d)), 1e-2)
        self.assertLess(np.max(np.abs(con["q"][-1] - q_d)), 1e-5)

    def test_no_integra_mientras_satura(self):
        fija = _tarea_constante(np.array([0.3, 0.6, -0.9]), 1.0)
        ley = ct.ley_par_calculado_pid(fija, P, ct.ganancias(P, fija), tau_max=0.01)
        ley(0.0, np.zeros(6))  # error grande: el par satura
        np.testing.assert_array_equal(ley.integral, np.zeros(3))
        ley2 = ct.ley_par_calculado_pid(fija, P, ct.ganancias(P, fija))
        ley2(0.0, np.concatenate([[0.29, 0.6, -0.9], np.zeros(3)]))
        np.testing.assert_allclose(ley2.integral, [0.01 * 1e-3, 0, 0], atol=1e-15)

    def test_compensacion_se_suma(self):
        ley = ct.ley_par_calculado_pid(TAREA, P, ct.ganancias(P, TAREA),
                                       compensacion=lambda t, q, qd, qdd: np.array([1.0, 2.0, 3.0]))
        base = ct.ley_par_calculado_pid(TAREA, P, ct.ganancias(P, TAREA))
        x = np.concatenate([TAREA["puntos"][0], np.zeros(3)])
        np.testing.assert_allclose(ley(0.0, x) - base(0.0, x), [1.0, 2.0, 3.0])


if __name__ == "__main__":
    unittest.main()
