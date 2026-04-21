import cv2
import numpy as np
import os

INPUT_DIR = "frames"
OUTPUT_DIR = "frames_clean2"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def clean_sprite_v3(path_out, path_in):
    img = cv2.imread(path_in, cv2.IMREAD_UNCHANGED)
    if img is None: return

    # Extraer canales de color
    if img.shape[2] == 4:
        base_rgb = img[:, :, :3]
    else:
        base_rgb = img

    # 1. Convertir a escala de grises
    gray = cv2.cvtColor(base_rgb, cv2.COLOR_BGR2GRAY)

    # 2. Umbral para detectar el fondo (ajustado para ser menos agresivo)
    # Si los ojos se borran, bajamos este número (ej. a 230 o 235)
    _, thresh = cv2.threshold(gray, 235, 255, cv2.THRESH_BINARY_INV)

    # 3. REFUERZO DE OJOS Y SILUETA (Operación de Cierre)
    # El "Closing" rellena huecos internos (como los ojos) ANTES de buscar el contorno.
    # Usamos un kernel más grande para asegurar que los ojos blancos se "peguen" al cuerpo.
    kernel_close = np.ones((15, 15), np.uint8)
    thresh_filled = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel_close)

    # 4. Encontrar contornos sobre la versión "rellenada"
    contours, _ = cv2.findContours(thresh_filled, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours: return

    # 5. Seleccionar la Rana (Contorno más grande y central)
    h, w = gray.shape
    center_x, center_y = w // 2, h // 2
    best_contour = None
    max_score = -1

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < 500: continue
        M = cv2.moments(cnt)
        if M["m00"] == 0: continue
        cx, cy = int(M["m10"] / M["m00"]), int(M["m01"] / M["m00"])
        dist = np.sqrt((cx - center_x)**2 + (cy - center_y)**2)
        score = area / (dist + 1)
        if score > max_score:
            max_score = score
            best_contour = cnt

    if best_contour is None: return

    # 6. CREAR MÁSCARA FINAL
    mask = np.zeros_like(gray)
    cv2.drawContours(mask, [best_contour], -1, 255, thickness=cv2.FILLED)
    
    # 7. REFINADO: Si quedaron bordes dentados, suavizamos levemente
    mask = cv2.GaussianBlur(mask, (5, 5), 0)

    # 8. Combinar canales
    b, g, r = cv2.split(base_rgb)
    rgba = cv2.merge([b, g, r, mask])

    cv2.imwrite(path_out, rgba)

# Ejecutar proceso
files = [f for f in sorted(os.listdir(INPUT_DIR)) if f.endswith(".png")]
for file in files:
    clean_sprite_v3(os.path.join(OUTPUT_DIR, file), os.path.join(INPUT_DIR, file))

print("✅ ¡Limpieza completada! Los ojos deberían estar protegidos ahora.")