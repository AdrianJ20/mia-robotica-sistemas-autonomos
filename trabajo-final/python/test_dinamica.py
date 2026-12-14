"""Pruebas del modelo dinamico de 3 GDL de Ramzy et al. (2024).

Correr desde la raiz del repositorio:
    python -m unittest discover -s trabajo-final/python -v

Los oraculos son independientes de la forma cerrada de dinamica.py:
- los numeros que imprime trabajo-clase/modelo-3gdl/modelar_3gdl.m (simbolico),
- una cadena DH con jacobianos por diferencias centrales,
- la punta que imprime el parcial en trabajo-parcial-desarrollo/matlab/salida.md.
"""

import unittest

import numpy as np

import dinamica as dn

Q_PRUEBA = np.array([0.4, 0.7, -0.8])  # postura de comprobacion del parcial, rad
RNG = np.random.default_rng(7)
Q_ALEATORIAS = RNG.uniform(-np.pi, np.pi, size=(8, 3))


# ---------------------------------------------------------------------------
# Oraculo independiente: la misma cadena DH que modelar_3gdl.m, con jacobianos
# numericos en lugar de la forma cerrada.
# ---------------------------------------------------------------------------
def _dhl(theta, d, a, alpha):
    ct, st, ca, sa = np.cos(theta), np.sin(theta), np.cos(alpha), np.sin(alpha)
    rz = np.array([[ct, -st, 0, 0], [st, ct, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    tr = np.array([[1, 0, 0, a], [0, 1, 0, 0], [0, 0, 1, d], [0, 0, 0, 1]])
    rx = np.array([[1, 0, 0, 0], [0, ca, -sa, 0], [0, sa, ca, 0], [0, 0, 0, 1]])
    return rz @ tr @ rx


def _rotz(a):
    return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])


_P = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]])


def _cadena(q, p):
    t01 = _dhl(q[0], p["l1"], 0, np.pi / 2)
    t02 = t01 @ _dhl(q[1], 0, p["l2"], 0)
    r1 = _rotz(q[0]) @ _P
    p1 = r1 @ p["cm1"]
    t2c = t01 @ _dhl(q[1], 0, p["cm2"][0], 0)
    t3c = t02 @ _dhl(q[2], 0, p["cm3"][0], 0)
    ejes = [np.array([0.0, 0.0, 1.0]), t01[:3, 2], t02[:3, 2]]
    return [p1, t2c[:3, 3], t3c[:3, 3]], [r1, t2c[:3, :3], t3c[:3, :3]], ejes


def _masa_oraculo(q, p, h=1e-6):
    pos, rot, ejes = _cadena(q, p)
    masas = [p["m1"], p["m2"], p["m3"]]
    inercias = [p["I1"], p["I2"], p["I3"]]
    d = np.zeros((3, 3))
    for i in range(3):
        jv = np.zeros((3, 3))
        for j in range(3):
            dq = np.zeros(3)
            dq[j] = h
            jv[:, j] = (_cadena(q + dq, p)[0][i] - _cadena(q - dq, p)[0][i]) / (2 * h)
        jw = np.zeros((3, 3))
        for j in range(i + 1):
            jw[:, j] = ejes[j]
        d += masas[i] * jv.T @ jv + jw.T @ rot[i] @ inercias[i] @ rot[i].T @ jw
    return d


def _potencial_oraculo(q, p):
    pos = _cadena(q, p)[0]
    masas = [p["m1"], p["m2"], p["m3"]]
    return sum(masas[i] * p["g"] * pos[i][2] for i in range(3))


class TestContraMatlabSimbolico(unittest.TestCase):
    """Numeros de modelar_3gdl.m (guia del video) en q = (0.4, 0.7, -0.8)."""

    def setUp(self):
        self.p = dn.parametros()

    def test_masa_coincide_con_matlab(self):
        d = dn.masa(Q_PRUEBA, self.p)
        esperado = np.array([[0.0248, 0, 0], [0, 0.0298, 0.0068], [0, 0.0068, 0.0030]])
        np.testing.assert_allclose(d, esperado, atol=5e-5)

    def test_gravedad_coincide_con_matlab(self):
        np.testing.assert_allclose(dn.gravedad(Q_PRUEBA, self.p), [0, 0.754, 0.180], atol=5e-4)

    def test_par_en_reposo_coincide_con_matlab(self):
        cero = np.zeros(3)
        tau = dn.par(Q_PRUEBA, cero, cero, self.p)
        np.testing.assert_allclose(tau, [0.664, 1.916, -1.148], atol=1e-3)


class TestContraOraculoIndependiente(unittest.TestCase):
    def setUp(self):
        self.p = dn.parametros()

    def test_masa_igual_a_cadena_dh_numerica(self):
        for q in Q_ALEATORIAS:
            np.testing.assert_allclose(dn.masa(q, self.p), _masa_oraculo(q, self.p), atol=1e-8)

    def test_gravedad_es_gradiente_de_la_potencial(self):
        h = 1e-6
        for q in Q_ALEATORIAS:
            grad = [(_potencial_oraculo(q + h * e, self.p) - _potencial_oraculo(q - h * e, self.p)) / (2 * h)
                    for e in np.eye(3)]
            np.testing.assert_allclose(dn.gravedad(q, self.p), grad, atol=1e-7)

    def test_punta_coincide_con_salida_del_parcial(self):
        # salida.md del parcial: punta en q de prueba = (0.4242, 0.1794, 0.2029) m
        np.testing.assert_allclose(dn.punta(Q_PRUEBA, self.p), [0.4242, 0.1794, 0.2029], atol=5e-5)


class TestPropiedadesDelModelo(unittest.TestCase):
    def setUp(self):
        self.p = dn.parametros()

    def test_masa_simetrica_y_definida_positiva(self):
        for q in Q_ALEATORIAS:
            d = dn.masa(q, self.p)
            np.testing.assert_allclose(d, d.T, atol=1e-15)
            self.assertGreater(np.linalg.eigvalsh(d).min(), 0.0)

    def test_derivadas_de_masa_por_diferencias_finitas(self):
        h = 1e-6
        for q in Q_ALEATORIAS:
            dd = dn.derivadas_masa(q, self.p)
            for i, e in enumerate(np.eye(3)):
                num = (dn.masa(q + h * e, self.p) - dn.masa(q - h * e, self.p)) / (2 * h)
                np.testing.assert_allclose(dd[i], num, atol=1e-8)

    def test_dpunto_menos_2c_es_antisimetrica(self):
        for q in Q_ALEATORIAS:
            qd = RNG.uniform(-2, 2, 3)
            dpunto = np.tensordot(qd, dn.derivadas_masa(q, self.p), axes=1)
            n = dpunto - 2 * dn.coriolis(q, qd, self.p)
            np.testing.assert_allclose(n, -n.T, atol=1e-12)

    def test_aceleracion_invierte_al_par(self):
        for q in Q_ALEATORIAS:
            qd = RNG.uniform(-2, 2, 3)
            tau = RNG.uniform(-1, 1, 3)
            qdd = dn.aceleracion(q, qd, tau, self.p)
            np.testing.assert_allclose(dn.par(q, qd, qdd, self.p), tau, atol=1e-12)


class TestContraElPaper(unittest.TestCase):
    """El modelo tal como lo imprime el paper es la misma algebra con otro centro de masa."""

    def setUp(self):
        self.p = dn.parametros()

    def test_masa_del_paper_es_la_forma_cerrada_con_cm_en_l_mas_x(self):
        # Apendice A: la M del paper ubica el centro de masa a l + X de la articulacion.
        p_m = dict(self.p, cm2=np.array([self.p["l2"] + self.p["cm2"][0], 0.0, 0.0]),
                   cm3=np.array([self.p["l3"] + self.p["cm3"][0], 0.0, 0.0]))
        for q in Q_ALEATORIAS:
            np.testing.assert_allclose(dn.masa_paper(q, self.p), dn.masa(q, p_m), atol=1e-15)

    def test_gravedad_del_paper_es_la_forma_cerrada_con_cm_en_la_punta(self):
        # Ecuacion (22): la G del paper ubica el centro de masa en la punta del eslabon.
        p_g = dict(self.p, cm2=np.array([self.p["l2"], 0.0, 0.0]),
                   cm3=np.array([self.p["l3"], 0.0, 0.0]))
        for q in Q_ALEATORIAS:
            np.testing.assert_allclose(dn.gravedad_paper(q, self.p), dn.gravedad(q, p_g), atol=1e-15)

    def test_par_del_paper_usa_su_m_su_g_y_los_mismos_resortes(self):
        q, qd, qdd = Q_PRUEBA, np.array([0.2, -0.1, 0.3]), np.array([0.5, -0.4, 0.2])
        p_m = dict(self.p, cm2=np.array([self.p["l2"] + self.p["cm2"][0], 0.0, 0.0]),
                   cm3=np.array([self.p["l3"] + self.p["cm3"][0], 0.0, 0.0]))
        esperado = (dn.masa_paper(q, self.p) @ qdd + dn.coriolis(q, qd, p_m) @ qd
                    + dn.gravedad_paper(q, self.p) + self.p["k"] * q + self.p["c"] * qd)
        np.testing.assert_allclose(dn.par_paper(q, qd, qdd, self.p), esperado, atol=1e-15)

    def test_el_paper_ubica_el_cm_de_m_fuera_del_eslabon(self):
        self.assertGreater(self.p["l2"] + self.p["cm2"][0], self.p["l2"])
        self.assertGreater(self.p["l3"] + self.p["cm3"][0], self.p["l3"])


class TestFriccionOpcional(unittest.TestCase):
    """Friccion de Coulomb suave para la planta 'real' de la identificacion (S16)."""

    def setUp(self):
        self.p = dn.parametros()

    def test_sin_la_clave_el_par_no_cambia(self):
        q, qd, qdd = Q_PRUEBA, np.array([0.2, -0.1, 0.3]), np.array([0.5, -0.4, 0.2])
        p0 = dict(self.p, friccion_coulomb=np.zeros(3))
        np.testing.assert_allclose(dn.par(q, qd, qdd, self.p), dn.par(q, qd, qdd, p0), atol=0)

    def test_par_suma_la_friccion_suave(self):
        q, qd, qdd = Q_PRUEBA, np.array([0.2, -0.1, 0.0]), np.zeros(3)
        pf = dict(self.p, friccion_coulomb=0.05 * np.ones(3), vel_friccion=0.01)
        esperado = dn.par(q, qd, qdd, self.p) + 0.05 * np.tanh(qd / 0.01)
        np.testing.assert_allclose(dn.par(q, qd, qdd, pf), esperado, atol=1e-15)

    def test_aceleracion_sigue_invirtiendo_al_par_con_friccion(self):
        pf = dict(self.p, friccion_coulomb=0.05 * np.ones(3), vel_friccion=0.01)
        for q in Q_ALEATORIAS:
            qd = RNG.uniform(-2, 2, 3)
            tau = RNG.uniform(-1, 1, 3)
            qdd = dn.aceleracion(q, qd, tau, pf)
            np.testing.assert_allclose(dn.par(q, qd, qdd, pf), tau, atol=1e-12)


class TestSimulacion(unittest.TestCase):
    def setUp(self):
        self.p = dn.parametros()

    def test_energia_se_conserva_sin_amortiguamiento_ni_par(self):
        p = dict(self.p, c=np.zeros(3))
        x0 = np.array([0.3, 1.2, -0.5, 0.5, -0.3, 0.8])
        t = np.linspace(0.0, 2.0, 2001)
        x = dn.simular(x0, t, lambda ti, xi: np.zeros(3), p)
        e = np.array([dn.energia(xi[:3], xi[3:], p) for xi in x])
        self.assertLess(np.max(np.abs(e - e[0])) / abs(e[0]), 1e-6)

    def test_energia_no_crece_con_amortiguamiento(self):
        x0 = np.array([0.3, 1.2, -0.5, 0.5, -0.3, 0.8])
        t = np.linspace(0.0, 2.0, 2001)
        x = dn.simular(x0, t, lambda ti, xi: np.zeros(3), self.p)
        e = np.array([dn.energia(xi[:3], xi[3:], self.p) for xi in x])
        self.assertLessEqual(np.max(np.diff(e)), 1e-12)
        self.assertLess(e[-1], e[0])

    def test_quintica_cumple_condiciones_de_borde(self):
        qi, qf = np.array([0.0, 1.0, -0.5]), np.array([0.5, 0.2, 0.3])
        q, qd, qdd = dn.quintica(qi, qf, 2.0, np.array([0.0, 2.0]))
        np.testing.assert_allclose(q[:, 0], qi, atol=1e-15)
        np.testing.assert_allclose(q[:, 1], qf, atol=1e-12)
        np.testing.assert_allclose(qd, 0.0, atol=1e-12)
        np.testing.assert_allclose(qdd, 0.0, atol=1e-12)

    def test_par_inverso_reproduce_el_movimiento_del_paper(self):
        # Ensayo dinamico del paper: q1 0 -> -43, q2 90 -> 16, q3 0 -> -45 grados.
        qi, qf = dn.MOVIMIENTO_PAPER
        tf = 2.0
        t = np.linspace(0.0, tf, 2001)

        def tau(ti, xi):
            q, qd, qdd = dn.quintica(qi, qf, tf, np.array([ti]))
            return dn.par(q[:, 0], qd[:, 0], qdd[:, 0], self.p)

        x = dn.simular(np.concatenate([qi, np.zeros(3)]), t, tau, self.p)
        q_ref = dn.quintica(qi, qf, tf, t)[0].T
        self.assertLess(np.max(np.abs(x[:, :3] - q_ref)), 1e-6)


if __name__ == "__main__":
    unittest.main()
