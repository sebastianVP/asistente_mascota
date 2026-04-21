import cv2
import numpy as np
import os

INPUT_DIR = "frames2"
OUTPUT_DIR = "frames_clean_final2"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def clean_frame(path_in, path_out):
    img = cv2.imread(path_in)
    if img is None:
        print(f"⚠️ Error leyendo {path_in}")
        return

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # ── 1. Eliminar fondo rojo ─────────────────────────────
    lower_red1 = np.array([0, 100, 100])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([160, 100, 100])
    upper_red2 = np.array([179, 255, 255])

    red_mask = cv2.inRange(hsv, lower_red1, upper_red1) | \
               cv2.inRange(hsv, lower_red2, upper_red2)

    # ── 2. Detectar blancos (número y líneas) ─────────────
    white_mask = cv2.inRange(hsv,
                             np.array([0, 0, 200]),
                             np.array([180, 40, 255]))

    # ── 3. Máscara inicial (foreground)
    fg_mask = cv2.bitwise_not(red_mask)

    # Quitar blancos explícitamente
    fg_mask = cv2.bitwise_and(fg_mask, cv2.bitwise_not(white_mask))

    # ── 4. Quedarnos solo con el objeto principal ─────────
    contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if len(contours) == 0:
        print(f"⚠️ Sin contornos: {path_in}")
        return

    # Tomar el contorno más grande (el personaje)
    largest = max(contours, key=cv2.contourArea)

    clean_mask = np.zeros_like(fg_mask)
    cv2.drawContours(clean_mask, [largest], -1, 255, -1)

    # ── 5. Suavizado ─────────────────────────────────────
    clean_mask = cv2.morphologyEx(clean_mask, cv2.MORPH_CLOSE, np.ones((3,3), np.uint8))
    alpha = cv2.GaussianBlur(clean_mask, (5,5), 0)

    # ── 6. RGBA ──────────────────────────────────────────
    rgba = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
    rgba[:, :, 3] = alpha

    cv2.imwrite(path_out, rgba)


# Procesar todos
files = sorted(f for f in os.listdir(INPUT_DIR) if f.endswith(".png"))

for i, file in enumerate(files, 1):
    path_in  = os.path.join(INPUT_DIR, file)
    path_out = os.path.join(OUTPUT_DIR, file)

    print(f"[{i}/{len(files)}] {file}", end=" ... ")
    clean_frame(path_in, path_out)
    print("✅")

print("\n🎉 Frames limpios sin números ni bordes")