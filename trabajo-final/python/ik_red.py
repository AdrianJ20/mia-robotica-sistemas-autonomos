"""IA A: cinematica inversa con un MLP (Duka, 2014) y refinamiento con DLS.

La red aprende xyz -> q en la rama codo -1 (q3 < 0). Se compara contra la
inversa geometrica (cinematica.inversa) en error de la punta y tiempo por
consulta, y como semilla de cinematica.inversa_dls contra arrancar de q_home.
"""

import time

import numpy as np

import cinematica as cin
from dinamica import punta
from mlp import MLP

Q_HOME = np.deg2rad([0.0, 90.0, -90.0])
TOL_FALLA = 1e-9  # m: error de punta por encima de esto tras max_iter cuenta como falla


def generar_dataset(n, p, semilla):
    """n pares (X xyz, Q q): q uniforme en los limites con q3 < 0 (codo -1),
    q1 en [-90, 90] grados y rho = hypot(x, y) > 0.05 m. X = punta(Q)."""
    rng = np.random.default_rng(semilla)
    lim = p["limites"].copy()
    lim[0] = [-np.pi / 2, np.pi / 2]
    lim[2, 1] = min(lim[2, 1], 0.0)
    Q = rng.uniform(lim[:, 0], lim[:, 1], size=(n, 3))
    X = np.array([punta(q, p) for q in Q])
    for _ in range(100):  # repone las muestras con rho <= 0.05 m o q3 == 0
        mal = (np.hypot(X[:, 0], X[:, 1]) <= 0.05) | (Q[:, 2] >= 0)
        if not mal.any():
            break
        Q[mal] = rng.uniform(lim[:, 0], lim[:, 1], size=(int(mal.sum()), 3))
        X[mal] = [punta(q, p) for q in Q[mal]]
    return X, Q


def entrenar_ik(p, n_entrenamiento=20000, n_validacion=4000, epocas=150, semilla=0,
                lote=128, tasa=2e-3):
    """Entrena la red 3-64-64-3. Devuelve (modelo, historia)."""
    X, Q = generar_dataset(n_entrenamiento + n_validacion, p, semilla)
    ne = n_entrenamiento
    modelo = MLP([3, 64, 64, 3], semilla=semilla)
    historia = modelo.entrenar(X[:ne], Q[:ne], X[ne:], Q[ne:], epocas=epocas, lote=lote,
                               tasa=tasa, semilla=semilla)
    return modelo, historia


def inversa_red(xyz, modelo):
    """q estimada por la red; xyz de forma (3,) o (n, 3)."""
    return modelo.predecir(xyz)


def inversa_hibrida(xyz, modelo, p, **kw_dls):
    """Semilla de la red refinada con inversa_dls. Devuelve (q, iteraciones)."""
    return cin.inversa_dls(xyz, inversa_red(xyz, modelo), p, **kw_dls)


def _error_punta(Q, X, p):
    return np.array([np.linalg.norm(punta(q, p) - x) for q, x in zip(Q, X)])


def _tiempo_us(f, X):
    t0 = time.perf_counter()
    for x in X:
        f(x)
    return (time.perf_counter() - t0) / len(X) * 1e6


def evaluar(modelo, p, X_prueba, Q_prueba):
    """Metricas de S15 sobre el conjunto de prueba (dict de floats)."""
    Qh = np.array([inversa_red(x, modelo) for x in X_prueba])
    e_mm = _error_punta(Qh, X_prueba, p) * 1e3
    e_art = np.rad2deg(np.abs(Qh - Q_prueba))
    t_red = _tiempo_us(lambda x: inversa_red(x, modelo), X_prueba)
    t_geo = _tiempo_us(lambda x: cin.inversa(x, p), X_prueba)
    it_home, it_hib, f_home, f_hib = [], [], 0, 0
    for x in X_prueba:
        q, it = cin.inversa_dls(x, Q_HOME, p)
        it_home.append(it)
        f_home += int(np.linalg.norm(punta(q, p) - x) > TOL_FALLA)
        q, it = inversa_hibrida(x, modelo, p)
        it_hib.append(it)
        f_hib += int(np.linalg.norm(punta(q, p) - x) > TOL_FALLA)
    return {
        "error_punta_media_mm": float(e_mm.mean()),
        "error_punta_p95_mm": float(np.percentile(e_mm, 95)),
        "error_punta_max_mm": float(e_mm.max()),
        "error_articular_medio_deg": float(e_art.mean()),
        "error_articular_max_deg": float(e_art.max()),
        "tiempo_red_us": float(t_red),
        "tiempo_geometrica_us": float(t_geo),
        "iter_dls_home_media": float(np.mean(it_home)),
        "iter_hibrida_media": float(np.mean(it_hib)),
        "fallas_dls_home": int(f_home),
        "fallas_hibrida": int(f_hib),
    }
