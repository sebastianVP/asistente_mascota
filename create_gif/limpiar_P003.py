import cv2
import numpy as np
import os

INPUT_DIR = "frames"
OUTPUT_DIR = "frames_clean2"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def clean_sprite(path_out, path_in):
    # Leer imagen (asegurando que leemos los canales de color)
    img = cv2.imread(path_in, cv2.IMREAD_UNCHANGED)
    if img is None: return

    # Si la imagen tiene canal alfa, trabajamos solo con el RGB para detectar el fondo
    if img.shape[2] == 4:
        base_rgb = img[:, :, :3]
    else:
        base_rgb = img

    # 1. Convertir a escala de grises
    gray = cv2.cvtColor(base_rgb, cv2.COLOR_BGR2GRAY)

    # 2. Umbral para separar la figura del fondo (ajustado a 245)
    _, thresh = cv2.threshold(gray, 245, 255, cv2.THRESH_BINARY_INV)

    # 3. LIMPIEZA DE RUIDO (Operación Morfológica)
    # El "Opening" elimina pequeños objetos aislados (como el trozo de mano) 
    # que no están conectados al cuerpo principal.
    kernel = np.ones((5, 5), np.uint8)
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)

    # 4. Encontrar contornos
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        return

    # 5. FILTRO INTELIGENTE: Seleccionar el contorno más grande que esté cerca del centro
    # Esto ignora basura que pueda ser grande pero esté pegada a las esquinas.
    h, w = gray.shape
    center_x, center_y = w // 2, h // 2
    
    best_contour = None
    max_score = -1

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < 500: continue  # Ignorar cosas muy pequeñas
        
        # Calcular centro del contorno
        M = cv2.moments(cnt)
        if M["m00"] == 0: continue
        cx = int(M["m10"] / M["m00"])
        cy = int(M["m01"] / M["m00"])
        
        # Puntuación: Preferimos áreas grandes y cercanas al centro de la imagen
        dist_to_center = np.sqrt((cx - center_x)**2 + (cy - center_y)**2)
        # Una puntuación simple: Área dividida por la distancia (más distancia = menos score)
        score = area / (dist_to_center + 1)
        
        if score > max_score:
            max_score = score
            best_contour = cnt

    if best_contour is None: return

    # 6. Crear máscara final y suavizar
    mask = np.zeros_like(gray)
    cv2.drawContours(mask, [best_contour], -1, 255, thickness=cv2.FILLED)
    
    # Suavizado de bordes para que no se vea "pixelado"
    mask = cv2.GaussianBlur(mask, (5, 5), 0)

    # 7. Combinar canales para el PNG transparente
    b, g, r = cv2.split(base_rgb)
    rgba = cv2.merge([b, g, r, mask])

    # Guardar resultado
    cv2.imwrite(path_out, rgba)

# Procesar todos los frames
files = [f for f in sorted(os.listdir(INPUT_DIR)) if f.endswith(".png")]
for file in files:
    clean_sprite(os.path.join(OUTPUT_DIR, file), os.path.join(INPUT_DIR, file))

print(f"✅ Proceso completado. Se han limpiado {len(files)} imágenes en '{OUTPUT_DIR}'")