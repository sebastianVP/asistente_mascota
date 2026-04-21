import cv2
import numpy as np
import os

img_path = "asistente_P003.png" # O .png
output_folder = "frames2"
os.makedirs(output_folder, exist_ok=True)

img = cv2.imread(img_path)
h_img, w_img, _ = img.shape

# 1. Convertir a escala de grises
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# 2. Umbral fuerte para eliminar el fondo (tablero de ajedrez)
# El tablero suele ser blanco/gris claro. Filtramos casi todo lo que no sea la rana.
_, thresh = cv2.threshold(gray, 230, 255, cv2.THRESH_BINARY_INV)

# 3. Limpieza Morfológica (Elimina manchas pequeñas y une partes de la rana)
kernel = np.ones((5,5), np.uint8)
# 'Closing' cierra huecos dentro de la rana (ojos)
morphed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
# 'Opening' elimina puntitos de ruido fuera de la rana
morphed = cv2.morphologyEx(morphed, cv2.MORPH_OPEN, kernel)

# 4. Encontrar contornos de las ranas
contours, _ = cv2.findContours(morphed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

all_boxes = []
for c in contours:
    area = cv2.contourArea(c)
    # Filtro de área para ignorar ruido (ajusta si es necesario)
    if area > 1000:
        x, y, w, h = cv2.boundingRect(c)
        all_boxes.append((x, y, w, h))

# 5. Lógica de ordenamiento para cuadrícula (4x4)
# Ordenamos primero por fila (y) y luego por columna (x)
all_boxes = sorted(all_boxes, key=lambda b: (b[1] // (h_img // 4), b[0]))

print(f"Ranas detectadas: {len(all_boxes)}")

# 6. Recorte PRECISO
# Usamos un margen (padding), pero verificamos que no toque a la vecina
padding = 10 

for i, (x, y, w, h) in enumerate(all_boxes):
    # Creamos un recorte basado en el contorno real, no en una celda fija
    x1 = max(x - padding, 0)
    y1 = max(y - padding, 0)
    x2 = min(x + w + padding, w_img)
    y2 = min(y + h + padding, h_img)

    crop = img[y1:y2, x1:x2]
    
    # OPCIONAL: Si quieres que el fondo sea transparente de una vez:
    # 1. Sacamos la máscara de esa zona
    # 2. Creamos canal alfa
    
    cv2.imwrite(f"{output_folder}/frame_{i:02d}.png", crop)

print("✅ Recorte de alta precisión completado")