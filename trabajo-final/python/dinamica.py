"""Modelo dinamico del brazo de 3 GDL de Ramzy, Hammad y Maged (2024).

Es el mismo modelo que trabajo-clase/modelo-3gdl/modelar_3gdl.m (Lagrange,
Tabla 2 del paper), escrito en forma cerrada para poder simularlo rapido y
generar datos para la parte de IA sin Symbolic Math Toolbox.

    tau = D(q) qdd + C(q, qd) qd + G(q) + k q + c qd

Convenciones:
- q1 gira alrededor de z0 (vertical); q2 y q3 tienen ejes horizontales paralelos.
- Los centros de masa de los eslabones 2 y 3 estan sobre el eslabon, a X2 y X3
  de la articulacion anterior (solo la componente X de la Tabla 2 es distinta de cero).
- El eslabon 1 tiene su centro de masa a una altura Y1 y desplazado sqrt(X1^2 + Z1^2)
  del eje vertical; su momento respecto de ese eje es I1yy.
- Supuesto: k en N m/rad y c en N m s/rad. El paper no imprime las unidades.
"""

import numpy as np

# Ensayo dinamico del paper: q1 0 -> -43, q2 90 -> 16, q3 0 -> -45 grados.
MOVIMIENTO_PAPER = (np.deg2rad([0.0, 90.0, 0.0]), np.deg2rad([-43.0, 16.0, -45.0]))


def parametros():
    """Parametros de la Tabla 2 del paper. Largos en m, masas en kg, inercias en kg m^2."""
    return {
        "l1": 0.04, "l2": 0.29, "l3": 0.240,
        "m1": 0.77189, "m2": 0.215, "m3": 0.14752,
        "cm1": np.array([0.0, 0.04, 0.0245]),   # (X1, Y1, Z1): Y1 es la altura
        "cm2": np.array([0.157, 0.0, 0.0]),
        "cm3": np.array([0.125, 0.0, 0.0]),
        "I1": np.diag([2.47e-4, 1.83e-3, 1.86e-3]),
        "I2": np.diag([3.82e-5, 1.60e-3, 1.59e-3]),
        "I3": np.diag([4.26e-5, 7.45e-4, 7.25e-4]),
        "k": 1.66 * np.ones(3),
        "c": 1.30 * np.ones(3),
        "g": 9.81,
        # Limites supuestos en el parcial (el paper no los publica), rad.
        "limites": np.deg2rad([[-180.0, 180.0], [-30.0, 90.0], [-120.0, 120.0]]),
    }


def _trig(q):
    s2, c2 = np.sin(q[1]), np.cos(q[1])
    s3, c3 = np.sin(q[2]), np.cos(q[2])
    s23, c23 = np.sin(q[1] + q[2]), np.cos(q[1] + q[2])
    return s2, c2, s3, c3, s23, c23


def punta(q, p):
    """Posicion de la punta, ecuaciones (6)-(8) del paper, m."""
    r = p["l2"] * np.cos(q[1]) + p["l3"] * np.cos(q[1] + q[2])
    return np.array([np.cos(q[0]) * r, np.sin(q[0]) * r,
                     p["l1"] + p["l2"] * np.sin(q[1]) + p["l3"] * np.sin(q[1] + q[2])])


def masa(q, p):
    """Matriz de inercia D(q), 3x3, kg m^2."""
    s2, c2, s3, c3, s23, c23 = _trig(q)
    l2, x1, z1, x2, x3 = p["l2"], p["cm1"][0], p["cm1"][2], p["cm2"][0], p["cm3"][0]
    m1, m2, m3 = p["m1"], p["m2"], p["m3"]
    i1, i2, i3 = np.diag(p["I1"]), np.diag(p["I2"]), np.diag(p["I3"])
    r3 = l2 * c2 + x3 * c23  # radio del centro de masa 3 respecto del eje z0

    d11 = (i1[1] + m1 * (x1**2 + z1**2)
           + i2[0] * s2**2 + i2[1] * c2**2 + m2 * x2**2 * c2**2
           + i3[0] * s23**2 + i3[1] * c23**2 + m3 * r3**2)
    d22 = i2[2] + m2 * x2**2 + i3[2] + m3 * (l2**2 + x3**2 + 2 * l2 * x3 * c3)
    d23 = i3[2] + m3 * (x3**2 + l2 * x3 * c3)
    d33 = i3[2] + m3 * x3**2
    return np.array([[d11, 0.0, 0.0], [0.0, d22, d23], [0.0, d23, d33]])


def derivadas_masa(q, p):
    """dD[i] = dD/dq_i, arreglo 3x3x3."""
    s2, c2, s3, c3, s23, c23 = _trig(q)
    l2, x2, x3 = p["l2"], p["cm2"][0], p["cm3"][0]
    m2, m3 = p["m2"], p["m3"]
    i2, i3 = np.diag(p["I2"]), np.diag(p["I3"])
    r3 = l2 * c2 + x3 * c23

    dd = np.zeros((3, 3, 3))
    giro3 = 2 * s23 * c23 * (i3[0] - i3[1])
    dd[1, 0, 0] = (2 * s2 * c2 * (i2[0] - i2[1]) - 2 * m2 * x2**2 * s2 * c2
                   + giro3 - 2 * m3 * r3 * (l2 * s2 + x3 * s23))
    dd[2, 0, 0] = giro3 - 2 * m3 * r3 * x3 * s23
    dd[2, 1, 1] = -2 * m3 * l2 * x3 * s3
    dd[2, 1, 2] = dd[2, 2, 1] = -m3 * l2 * x3 * s3
    return dd


def coriolis(q, qd, p):
    """C(q, qd) por simbolos de Christoffel:
    C[k, j] = sum_i 1/2 (dD[i][k, j] + dD[j][k, i] - dD[k][i, j]) qd[i]."""
    dd = derivadas_masa(q, p)
    c = np.zeros((3, 3))
    for kk in range(3):
        for j in range(3):
            c[kk, j] = sum(0.5 * (dd[i, kk, j] + dd[j, kk, i] - dd[kk, i, j]) * qd[i] for i in range(3))
    return c


def gravedad(q, p):
    """G(q) = dV/dq, N m. q1 es vertical, asi que G[0] = 0."""
    s2, c2, s3, c3, s23, c23 = _trig(q)
    l2, x2, x3, g = p["l2"], p["cm2"][0], p["cm3"][0], p["g"]
    return np.array([0.0,
                     g * (p["m2"] * x2 * c2 + p["m3"] * (l2 * c2 + x3 * c23)),
                     g * p["m3"] * x3 * c23])


def potencial_gravedad(q, p):
    """Energia potencial gravitatoria, J."""
    s2, c2, s3, c3, s23, c23 = _trig(q)
    l1, l2 = p["l1"], p["l2"]
    alturas = np.array([p["cm1"][1], l1 + p["cm2"][0] * s2, l1 + l2 * s2 + p["cm3"][0] * s23])
    return p["g"] * np.dot([p["m1"], p["m2"], p["m3"]], alturas)


def energia(q, qd, p):
    """Energia total: cinetica + gravitatoria + resortes, J."""
    return 0.5 * qd @ masa(q, p) @ qd + potencial_gravedad(q, p) + 0.5 * np.sum(p["k"] * q**2)


def friccion(qd, p):
    """Friccion de Coulomb suave, opcional: fc tanh(qd / v), N m.

    Solo existe si p trae 'friccion_coulomb' (3 valores, N m); 'vel_friccion' (rad/s,
    por defecto 0.01) suaviza el signo. Sin la clave vale cero: el modelo nominal no la
    tiene. La usa la planta 'real' de la identificacion.
    """
    fc = p.get("friccion_coulomb")
    if fc is None:
        return np.zeros(3)
    return np.asarray(fc) * np.tanh(qd / p.get("vel_friccion", 0.01))


def par(q, qd, qdd, p):
    """Dinamica inversa: par que tiene que hacer el motor, N m."""
    return (masa(q, p) @ qdd + coriolis(q, qd, p) @ qd + gravedad(q, p)
            + p["k"] * q + p["c"] * qd + friccion(qd, p))


def aceleracion(q, qd, tau, p):
    """Dinamica directa: qdd = D^-1 (tau - C qd - G - k q - c qd - friccion), rad/s^2."""
    resto = (tau - coriolis(q, qd, p) @ qd - gravedad(q, p) - p["k"] * q - p["c"] * qd
             - friccion(qd, p))
    return np.linalg.solve(masa(q, p), resto)


# ---------------------------------------------------------------------------
# Modelo tal como lo imprime el paper, para contrastar. No es el que se usa.
# ---------------------------------------------------------------------------
def masa_paper(q, p):
    """M del Apendice A, (A1), (A5), (A6) y (A9), con Y2 = Y3 = Z2 = Z3 = 0 (Tabla 2).

    Transcripcion directa, no reutiliza masa(). Lecturas de erratas:
    - (A1) empieza con I2yy, que ya aparece con C2^2: se lee I1yy, el momento del
      eslabon 1 respecto del eje vertical. Su termino m1 Z3^2 se lee m1 Z1^2.
    - (A8) M32 no es dimensionalmente correcta (masa por largo): se usa M32 = M23.
    En M el paper ubica el centro de masa a l + X de la articulacion anterior.
    """
    s2, c2, s3, c3, s23, c23 = _trig(q)
    l2, l3 = p["l2"], p["l3"]
    x1, z1, x2, x3 = p["cm1"][0], p["cm1"][2], p["cm2"][0], p["cm3"][0]
    m1, m2, m3 = p["m1"], p["m2"], p["m3"]
    i1, i2, i3 = np.diag(p["I1"]), np.diag(p["I2"]), np.diag(p["I3"])

    m11 = (i1[1] + m2 * (l2 * c2 + x2 * c2) ** 2 + m1 * x1**2 + m1 * z1**2
           + i3[1] * c23**2 + i3[0] * s23**2 + i2[1] * c2**2 + i2[0] * s2**2
           + m3 * (l3 * c23 + x3 * c23 + l2 * c2) ** 2)                      # (A1)
    m22 = i2[2] + i3[2] + m3 * ((l3 + x3 + l2 * c3) ** 2 + (l2 * s3) ** 2) + m2 * (l2 + x2) ** 2  # (A5)
    m23 = i3[2] + m3 * (l3 + x3) * (l3 + x3 + l2 * c3)                     # (A6)
    m33 = i3[2] + m3 * (l3 + x3) ** 2                                       # (A9)
    return np.array([[m11, 0.0, 0.0], [0.0, m22, m23], [0.0, m23, m33]])


def gravedad_paper(q, p):
    """G de la ecuacion (22): el paper ubica el centro de masa en la punta del eslabon."""
    s2, c2, s3, c3, s23, c23 = _trig(q)
    l2, l3, g = p["l2"], p["l3"], p["g"]
    return np.array([0.0,
                     g * p["m3"] * (l3 * c23 + l2 * c2) + g * l2 * p["m2"] * c2,
                     g * l3 * p["m3"] * c23])


def par_paper(q, qd, qdd, p):
    """Par con la M y la G del paper. C sale de Christoffel sobre esa M (el (A10)-(A12)
    impreso sale partido en el PDF); resortes y amortiguadores iguales."""
    p_m = dict(p, cm2=np.array([p["l2"] + p["cm2"][0], 0.0, 0.0]),
               cm3=np.array([p["l3"] + p["cm3"][0], 0.0, 0.0]))
    return (masa_paper(q, p) @ qdd + coriolis(q, qd, p_m) @ qd + gravedad_paper(q, p)
            + p["k"] * q + p["c"] * qd)


def simular(x0, t, ley_par, p):
    """Integra x = [q; qd] con Runge-Kutta 4 sobre la grilla t.

    ley_par(ti, xi) devuelve el par aplicado, 3 componentes. Devuelve x, len(t) x 6.
    """
    def f(ti, xi):
        return np.concatenate([xi[3:], aceleracion(xi[:3], xi[3:], ley_par(ti, xi), p)])

    x = np.zeros((len(t), 6))
    x[0] = x0
    for n in range(len(t) - 1):
        h, tn, xn = t[n + 1] - t[n], t[n], x[n]
        k1 = f(tn, xn)
        k2 = f(tn + h / 2, xn + h / 2 * k1)
        k3 = f(tn + h / 2, xn + h / 2 * k2)
        k4 = f(tn + h, xn + h * k3)
        x[n + 1] = xn + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return x


def quintica(qi, qf, tf, t):
    """Quintica articular con velocidad y aceleracion nulas en los extremos.

    Devuelve q, qd, qdd de forma 3 x len(t). Fuera de [0, tf] se mantiene en el extremo.
    """
    s = np.clip(np.asarray(t, dtype=float) / tf, 0.0, 1.0)
    dq = (np.asarray(qf) - np.asarray(qi))[:, None]
    q = np.asarray(qi)[:, None] + dq * (10 * s**3 - 15 * s**4 + 6 * s**5)
    qd = dq * (30 * s**2 - 60 * s**3 + 30 * s**4) / tf
    qdd = dq * (60 * s - 180 * s**2 + 120 * s**3) / tf**2
    return q, qd, qdd
