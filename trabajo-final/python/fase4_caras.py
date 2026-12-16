"""Entrena la red de caras con las fotos del grupo, la valida y calibra el umbral de rechazo.

Correr desde la raiz del repositorio:
    python trabajo-final/python/fase4_caras.py [CARPETA_FOTOS]
CARPETA_FOTOS (por defecto fotos-caras/) tiene una subcarpeta por integrante con sus fotos
.jpg. Esa carpeta no se sube al repositorio: las fotos son privadas.

Escribe:
- CARPETA_FOTOS/modelo_caras.npz: la red final y su umbral (tambien privado: los pesos
  salen de las caras);
- resultados/caras.json: solo metricas, sin imagenes.

Validacion:
1. Otra foto del mismo integrante: copias aumentadas nuevas (otra semilla) de cada foto
   y, si alguien tiene dos o mas fotos de frente, la foto real que no se uso al entrenar.
2. Persona ajena: se entrena dejando afuera a un integrante y sus fotos hacen de
   desconocido; se repite con cada uno. Con esas salidas se calibra el umbral.
Las fotos de perfil no las encuentra el detector de caras de frente y quedan afuera.
"""

import glob
import json
import os
import sys

import numpy as np

import caras
import reconocimiento as rc
from caras_pasos import cargar

AQUI = os.path.dirname(os.path.abspath(__file__))
FOTOS = os.path.join(os.path.dirname(os.path.dirname(AQUI)), "fotos-caras")
NM, BIAS, ETA, ITERACIONES = 40, True, 0.5, 10000  # con 5000 Sebastian no se aprende (J se estanca en 10,5)
BLOQUE, FACTOR = 20, 0.85
N_AUMENTOS, N_PRUEBA = 20, 10
SEMILLA = 0


def leer_caras(carpeta):
    """({persona: [cara igualada 400x400]}, {persona: [archivo]}, [omitidas])."""
    por_persona, archivos, omitidas = {}, {}, []
    for sub in sorted(d for d in glob.glob(os.path.join(carpeta, "*")) if os.path.isdir(d)):
        persona = os.path.basename(sub)
        for ruta in sorted(glob.glob(os.path.join(sub, "*.jpg")) + glob.glob(os.path.join(sub, "*.jpeg"))):
            try:
                igualada = caras.preprocesar(cargar(ruta), clahe=False)["igualada"]
            except ValueError:
                omitidas.append(os.path.relpath(ruta, carpeta).replace("\\", "/"))
                continue
            por_persona.setdefault(persona, []).append(igualada)
            archivos.setdefault(persona, []).append(os.path.basename(ruta))
    return por_persona, archivos, omitidas


def entrenar(por_persona, nombres, rng):
    X, Yb, _ = rc.datos(por_persona, nombres, N_AUMENTOS, rng, BLOQUE, FACTOR)
    red = rc.RedCaras(X.shape[1], len(nombres), nm=NM, bias=BIAS, semilla=SEMILLA,
                      nombres=nombres, bloque=BLOQUE, factor=FACTOR)
    J = red.entrenar(X, Yb, eta=ETA, iteraciones=ITERACIONES)
    return red, J


def copias(gris, rng, n):
    return np.array([rc.vector(rc.aumentar(gris, rng), BLOQUE, FACTOR) for _ in range(n)])


def main():
    carpeta = sys.argv[1] if len(sys.argv) > 1 else FOTOS
    por_persona, archivos, omitidas = leer_caras(carpeta)
    nombres = sorted(por_persona)
    print("Integrantes:", ", ".join("%s (%d)" % (n, len(por_persona[n])) for n in nombres))
    print("Sin cara de frente (quedan afuera):", ", ".join(omitidas) or "ninguna")
    if len(nombres) < 2:
        raise SystemExit("hacen falta al menos dos integrantes con una foto de frente")

    # 1. Otra foto: copias aumentadas nuevas de cada foto.
    red, J = entrenar(por_persona, nombres, np.random.default_rng(SEMILLA))
    rng_prueba = np.random.default_rng(SEMILLA + 1)
    aciertos = {}
    for k, n in enumerate(nombres):
        X = np.vstack([copias(g, rng_prueba, N_PRUEBA) for g in por_persona[n]])
        aciertos[n] = float(np.mean(np.argmax(red.salida(X), axis=1) == k))
    print("\n1. Otra foto (copias aumentadas nuevas): acierto por integrante")
    for n in nombres:
        print("   %-12s %5.1f %%" % (n, 100 * aciertos[n]))

    # 1b. Otra foto real: quien tenga dos o mas fotos de frente deja una afuera.
    reales = []
    for n in nombres:
        for i in range(len(por_persona[n]) if len(por_persona[n]) > 1 else 0):
            parcial = dict(por_persona)
            parcial[n] = [g for j, g in enumerate(por_persona[n]) if j != i]
            r, _ = entrenar(parcial, nombres, np.random.default_rng(SEMILLA))
            x = rc.vector(por_persona[n][i], BLOQUE, FACTOR)
            y = r.salida(x)[0]
            reales.append({"integrante": n, "foto": archivos[n][i], "elegido": nombres[int(np.argmax(y))],
                           "salida_mayor": float(y.max())})
            print("   foto real %s/%s -> %s (salida %.2f)" % (n, archivos[n][i], reales[-1]["elegido"], y.max()))

    # 2. Persona ajena: dejar afuera a un integrante por vez.
    conocidos, ajenos = [], []
    rng_lo = np.random.default_rng(SEMILLA + 2)
    for k, afuera in enumerate(nombres):
        resto = [n for n in nombres if n != afuera]
        r, _ = entrenar({n: por_persona[n] for n in resto}, resto, np.random.default_rng(SEMILLA))
        for n in resto:
            X = np.vstack([copias(g, rng_lo, N_PRUEBA) for g in por_persona[n]])
            conocidos.extend(r.salida(X).max(axis=1))
        X = np.vstack([rc.vector(g, BLOQUE, FACTOR) for g in por_persona[afuera]]
                      + [copias(g, rng_lo, N_PRUEBA) for g in por_persona[afuera]])
        ajenos.extend(r.salida(X).max(axis=1))
    umbral, tasas = rc.calibrar_umbral(conocidos, ajenos)
    print("\n2. Persona ajena (un integrante afuera por vez)")
    print("   salida mayor de integrantes: mediana %.2f, minimo %.2f" % (np.median(conocidos), np.min(conocidos)))
    print("   salida mayor de ajenos:      mediana %.2f, maximo %.2f" % (np.median(ajenos), np.max(ajenos)))
    print("   umbral %.2f: integrantes aceptados %.1f %%, ajenos rechazados %.1f %%" % (
        umbral, 100 * tasas["aceptados"], 100 * tasas["rechazados"]))

    ruta_modelo = os.path.join(carpeta, "modelo_caras.npz")
    red.guardar(ruta_modelo, umbral)
    print("\nModelo guardado en", ruta_modelo)
    salida = {"integrantes": nombres, "fotos_de_frente": {n: len(por_persona[n]) for n in nombres},
              "omitidas": len(omitidas),
              "red": {"entradas": int((400 // BLOQUE) ** 2), "ocultas": NM, "bias": BIAS, "eta": ETA,
                      "iteraciones": ITERACIONES, "J_inicial": float(J[0]), "J_final": float(J[-1])},
              "bloque": BLOQUE, "factor": FACTOR, "aumentos_por_foto": N_AUMENTOS,
              "acierto_otra_foto_aumentada": aciertos, "otra_foto_real": reales,
              "umbral": umbral, "aceptados": tasas["aceptados"], "ajenos_rechazados": tasas["rechazados"]}
    os.makedirs(os.path.join(AQUI, "resultados"), exist_ok=True)
    with open(os.path.join(AQUI, "resultados", "caras.json"), "w") as f:
        json.dump(salida, f, indent=2)


if __name__ == "__main__":
    main()
