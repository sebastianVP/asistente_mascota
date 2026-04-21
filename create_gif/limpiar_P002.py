import cv2
import numpy as np
import os
from PIL import Image

INPUT_DIR = "frames"
OUTPUT_DIR = "frames_clean"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def clean_sprite(path_out, path_in):
    img = cv2.imread(path_in, cv2.IMREAD_UNCHANGED)

    # Convertir a gris
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Umbral para separar figura del fondo
    _, thresh = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY_INV)

    # Encontrar contornos
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Tomar el contorno más grande (LA RANA)
    main_contour = max(contours, key=cv2.contourArea)

    # Crear máscara limpia
    mask = np.zeros_like(gray)
    cv2.drawContours(mask, [main_contour], -1, 255, thickness=cv2.FILLED)

    # 🔥 Suavizar bordes (clave para ojos y calidad)
    mask = cv2.GaussianBlur(mask, (7,7), 0)

    # Crear canal alpha
    b, g, r = cv2.split(img)
    alpha = mask

    # Combinar canales
    rgba = cv2.merge([b, g, r, alpha])

    # Guardar PNG con transparencia
    cv2.imwrite(path_out, rgba)


# Procesar todos los frames
for file in sorted(os.listdir(INPUT_DIR)):
    if file.endswith(".png"):
        clean_sprite(
            os.path.join(OUTPUT_DIR, file),
            os.path.join(INPUT_DIR, file)
        )

print("✅ Frames limpiados sin restos ni fondo")