"""Cinematica del brazo de 3 GDL: jacobiano, inversa geometrica y minimos cuadrados amortiguados.

Misma convencion que el parcial (trabajo-parcial-desarrollo/matlab/cinematica_inversa.m):
- codo: signo de sin(q3), +1 o -1;
- cintura: +1 usa atan2(y, x); -1 le suma pi.
La directa es dinamica.punta, ecuaciones (6)-(8) del paper.
"""

import numpy as np

from dinamica import punta


def jacobiano(q, p):
    """Jacobiano lineal 3x3 de la punta: v = J(q) qd."""
    s1, c1 = np.sin(q[0]), np.cos(q[0])
    c2, s2 = np.cos(q[1]), np.sin(q[1])
    c23, s23 = np.cos(q[1] + q[2]), np.sin(q[1] + q[2])
    a = p["l2"] * c2 + p["l3"] * c23   # alcance horizontal del brazo, m
    b = p["l2"] * s2 + p["l3"] * s23   # alcance vertical sobre la articulacion 2, m
    return np.array([[-s1 * a, -c1 * b, -c1 * p["l3"] * s23],
                     [c1 * a, -s1 * b, -s1 * p["l3"] * s23],
                     [0.0, a, p["l3"] * c23]])


def inversa(xyz, p, codo=-1, cintura=1):
    """Inversa geometrica. Lanza ValueError fuera de alcance o sobre el eje de q1."""
    x, y, z = xyz
    rho = np.hypot(x, y)
    if rho < 1e-9:
        raise ValueError("La punta esta en el eje de q1: q1 no queda determinado.")
    q1 = np.arctan2(y, x) + (0.0 if cintura > 0 else np.pi)
    a = x * np.cos(q1) + y * np.sin(q1)
    zp = z - p["l1"]
    c3 = (a**2 + zp**2 - p["l2"] ** 2 - p["l3"] ** 2) / (2 * p["l2"] * p["l3"])
    if abs(c3) > 1 + 1e-9:
        raise ValueError("Fuera de alcance: el codo no cierra para ese punto.")
    c3 = np.clip(c3, -1.0, 1.0)
    s3 = codo * np.sqrt(1 - c3**2)
    q3 = np.arctan2(s3, c3)
    q2 = np.arctan2(zp, a) - np.arctan2(p["l3"] * s3, p["l2"] + p["l3"] * c3)
    return np.array([np.arctan2(np.sin(q1), np.cos(q1)), q2, q3])


def inversa_dls(xyz, q0, p, amortiguamiento=0.01, tol=1e-12, max_iter=200):
    """Minimos cuadrados amortiguados (semana 3):
    dq = J^T (J J^T + lambda^2 I)^-1 e. Devuelve (q, iteraciones)."""
    q = np.array(q0, dtype=float)
    lam2 = amortiguamiento**2
    for it in range(1, max_iter + 1):
        e = np.asarray(xyz) - punta(q, p)
        if np.linalg.norm(e) < tol:
            return q, it - 1
        j = jacobiano(q, p)
        q = q + j.T @ np.linalg.solve(j @ j.T + lam2 * np.eye(3), e)
    return q, max_iter
