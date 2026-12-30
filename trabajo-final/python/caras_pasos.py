"""Muestra cada paso del preprocesado de mario2.m sobre una foto (Clase 11).

Uso, desde trabajo-final/python:
    python caras_pasos.py RUTA_FOTO.jpg RUTA_SALIDA.png

La salida contiene la cara de una persona: guardarla en una carpeta que git ignore
(por ejemplo fotos-caras/ en la raiz del repositorio), no en el repositorio.
"""

import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
import numpy as np
from PIL import Image, ImageOps

import caras


def cargar(ruta):
    """Foto RGB uint8, girada segun su EXIF."""
    return np.asarray(ImageOps.exif_transpose(Image.open(ruta)).convert("RGB"))


def lamina(img, ruta_salida, lado=400):
    p20 = caras.preprocesar(img, lado=lado, bloque=20, factor=0.85)
    p10 = caras.pixelar(p20["ecualizada"], 10)
    x, y, w, h = p20["rect"]

    fig, ejes = plt.subplots(2, 6, figsize=(18, 6.6))
    ejes = ejes.ravel()
    paneles = [
        (p20["original"], "1. Original (reducida)"),
        (p20["sin_fondo"], "2. Fondo quitado (blanco puro)"),
        (p20["gris"], "3. Gris: canal verde"),
        (p20["igualada"], "4. Recortada y %dx%d" % (lado, lado)),
        (p20["ecualizada"], "5. Luz corregida (CLAHE)"),
        (p10, "6. Pixelada en bloques de 10 (%dx%d)" % p10.shape),
        (p20["pixelada"], "7. Pixelada en bloques de 20 (%dx%d)" % p20["pixelada"].shape),
    ]
    for f in caras.FACTORES:
        paneles.append((caras.binarizar(p20["pixelada"], f), "8. Blanco y negro 20x20, f = %.2f" % f))
    paneles.append((caras.binarizar(p10, 0.85), "9. Blanco y negro %dx%d, f = 0.85" % p10.shape))
    paneles.append((caras.binarizar(caras.pixelar(p20["igualada"], 20), 0.85),
                    "Sin CLAHE: 20x20, f = 0.85"))

    for ax, (im, titulo) in zip(ejes, paneles):
        if im.ndim == 3:
            ax.imshow(im)
        else:
            ax.imshow(im, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
        ax.set_title(titulo, fontsize=9)
        ax.axis("off")
    ejes[0].add_patch(Ellipse((x + w / 2, y + h / 2), w, h, fill=False, color="lime", lw=1.5))
    fig.suptitle("Preprocesado de mario2.m (Clase 11)")
    fig.tight_layout()
    fig.savefig(ruta_salida, dpi=110, facecolor="white")
    plt.close(fig)
    return p20


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    pasos = lamina(cargar(sys.argv[1]), sys.argv[2])
    print("Cabeza en", pasos["rect"], "- patron 20x20 con", int(pasos["patron"].sum()), "pixeles negros")
    print("Guardado en", sys.argv[2])
