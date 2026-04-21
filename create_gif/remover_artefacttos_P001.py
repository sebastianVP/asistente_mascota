import cv2
import numpy as np
import os

INPUT_DIR = "frames"
OUTPUT_DIR = "frames_clean_final2"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def clean_sprite(path_in, path_out):
    img = cv2.imread(path_in)
    if img is None:
        print(f"  ⚠️  No se pudo leer: {path_in}")
        return

    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    hsv  = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # ── Bounding box del contenido (ignorar padding negro) ──────────────────
    non_black = np.where(gray > 10)
    if len(non_black[0]) == 0:
        print(f"  ⚠️  Frame vacío: {path_in}")
        return
    y_min = int(non_black[0].min())
    y_max = int(non_black[0].max())
    x_min = int(non_black[1].min())
    x_max = int(non_black[1].max())

    # ── PASO 1: GrabCut con hints semánticos ────────────────────────────────
    mask_gc = np.zeros((h, w), np.uint8)

    # Padding negro = fondo seguro
    mask_gc[gray < 5] = cv2.GC_BGD
    # Contenido = foreground probable (punto de partida)
    mask_gc[gray >= 5] = cv2.GC_PR_FGD

    # Hint BG fuertes: esquinas superiores (blanco/gris sin saturación)
    top_h = min(y_min + 20, h)
    for y in range(y_min, top_h):
        for x in range(x_min, min(x_min + 40, w)):
            if gray[y, x] > 190:
                mask_gc[y, x] = cv2.GC_BGD
        for x in range(max(x_max - 40, 0), x_max + 1):
            if gray[y, x] > 190:
                mask_gc[y, x] = cv2.GC_BGD

    # Hint BG: sombra del suelo (gris neutro, zona inferior 17%)
    shadow_y_start = int(y_max * 0.83)
    for y in range(shadow_y_start, h):
        for x in range(x_min, x_max + 1):
            if int(hsv[y, x, 1]) < 20 and int(hsv[y, x, 2]) > 80:
                mask_gc[y, x] = cv2.GC_BGD

    # Hint FG fuerte: zona verde central del cuerpo
    body_y = (y_min + y_max) // 2
    body_x = (x_min + x_max) // 2
    green_core = (
        (hsv[:, :, 0] >= 35) &
        (hsv[:, :, 0] <= 85) &
        (hsv[:, :, 1] > 60)
    )
    center = np.zeros((h, w), bool)
    cy0 = max(body_y - 30, 0)
    cy1 = min(body_y + 30, h)
    cx0 = max(body_x - 25, 0)
    cx1 = min(body_x + 25, w)
    center[cy0:cy1, cx0:cx1] = True
    mask_gc[green_core & center] = cv2.GC_FGD

    rect = (x_min, y_min, x_max - x_min, y_max - y_min)
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)

    cv2.grabCut(
        img, mask_gc, rect, bgd_model, fgd_model,
        iterCount=15,
        mode=cv2.GC_INIT_WITH_MASK
    )

    fg_mask = np.where(
        (mask_gc == cv2.GC_FGD) | (mask_gc == cv2.GC_PR_FGD), 255, 0
    ).astype(np.uint8)

    # ── PASO 2: Eliminar sombra residual en zona inferior ───────────────────
    # Detecta píxeles grises (baja saturación) que quedaron en la parte baja,
    # sin afectar los pies verdes de la rana.
    lower_zone = np.zeros_like(fg_mask)
    lower_zone[int(h * 0.75):, :] = 255

    grey_lower = (hsv[:, :, 1] < 30) & (hsv[:, :, 2] > 80)
    grey_lower_mask = cv2.bitwise_and(
        grey_lower.astype(np.uint8) * 255,
        lower_zone
    )

    kernel5 = np.ones((5, 5), np.uint8)
    grey_lower_dilated = cv2.dilate(grey_lower_mask, kernel5, iterations=3)

    # Proteger pies verdes de ser borrados
    green_feet = (
        (hsv[:, :, 0] >= 55) &
        (hsv[:, :, 0] <= 80) &
        (hsv[:, :, 1] > 70)
    )
    green_feet_prot = cv2.dilate(
        green_feet.astype(np.uint8) * 255,
        np.ones((3, 3), np.uint8),
        iterations=2
    )

    remove_lower = cv2.bitwise_and(
        grey_lower_dilated,
        cv2.bitwise_not(green_feet_prot)
    )
    fg_mask = cv2.bitwise_and(fg_mask, cv2.bitwise_not(remove_lower))

    # ── PASO 3: Suavizado de bordes (anti-aliasing) ─────────────────────────
    fg_mask = cv2.erode(fg_mask, np.ones((2, 2), np.uint8), iterations=1)
    alpha = cv2.GaussianBlur(fg_mask, (3, 3), 0)

    # ── PASO 4: Guardar como RGBA ────────────────────────────────────────────
    rgba = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
    rgba[:, :, 3] = alpha
    cv2.imwrite(path_out, rgba)


# ── Procesar todos los frames ────────────────────────────────────────────────
files = sorted(f for f in os.listdir(INPUT_DIR) if f.endswith((".png", ".jpg")))
total = len(files)

for i, file in enumerate(files, 1):
    path_in  = os.path.join(INPUT_DIR, file)
    # Siempre guarda como .png para soportar transparencia
    name_out = os.path.splitext(file)[0] + ".png"
    path_out = os.path.join(OUTPUT_DIR, name_out)

    print(f"[{i}/{total}] {file}", end=" ... ", flush=True)
    clean_sprite(path_in, path_out)
    print("✅")

print(f"\n🎉 Listo. {total} frames procesados → {OUTPUT_DIR}/")