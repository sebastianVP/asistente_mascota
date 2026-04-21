import cv2
import numpy as np
import os

img_path = "asistente_P002.png"
output_folder = "frames"
os.makedirs(output_folder, exist_ok=True)

img = cv2.imread(img_path)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# 1. Blur
blur = cv2.GaussianBlur(gray, (5,5), 0)

# 2. Umbral adaptado
_, thresh = cv2.threshold(blur, 240, 255, cv2.THRESH_BINARY_INV)

# 3. Ruido fuera
kernel = np.ones((3,3), np.uint8)
opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=2)

# 4. Fondo seguro
sure_bg = cv2.dilate(opening, kernel, iterations=3)

# 5. Distance transform (clave)
dist = cv2.distanceTransform(opening, cv2.DIST_L2, 5)

# 6. Primer plano seguro
_, sure_fg = cv2.threshold(dist, 0.4*dist.max(), 255, 0)
sure_fg = np.uint8(sure_fg)

# 7. Región desconocida
unknown = cv2.subtract(sure_bg, sure_fg)

# 8. Etiquetado
_, markers = cv2.connectedComponents(sure_fg)

markers = markers + 1
markers[unknown == 255] = 0

# 9. Watershed
markers = cv2.watershed(img, markers)

# 10. Extraer objetos
boxes = []

for label in np.unique(markers):
    if label <= 1:
        continue

    mask = np.uint8(markers == label)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    for c in contours:
        if cv2.contourArea(c) < 5000:
            continue

        x, y, w, h = cv2.boundingRect(c)
        boxes.append((x, y, w, h))

print(f"Objetos detectados: {len(boxes)}")

# Ordenar
boxes = sorted(boxes, key=lambda b: (b[1]//100, b[0]))

# 11. Recorte con padding
padding = 25

for i, (x, y, w, h) in enumerate(boxes):
    x1 = max(x - padding, 0)
    y1 = max(y - padding, 0)
    x2 = min(x + w + padding, img.shape[1])
    y2 = min(y + h + padding, img.shape[0])

    crop = img[y1:y2, x1:x2]

    cv2.imwrite(f"{output_folder}/frame_{i:02d}.png", crop)

print("✅ Frames separados correctamente")