import cv2
import os

img_path = "asistente_P003.png"
output_folder = "frames2"
os.makedirs(output_folder, exist_ok=True)

img = cv2.imread(img_path)
h, w, _ = img.shape

rows, cols = 4, 4
frame_h = h // rows
frame_w = w // cols

count = 0

for r in range(rows):
    for c in range(cols):
        y1 = r * frame_h
        y2 = (r + 1) * frame_h
        x1 = c * frame_w
        x2 = (c + 1) * frame_w

        crop = img[y1:y2, x1:x2]

        cv2.imwrite(f"{output_folder}/frame_{count:02d}.png", crop)
        count += 1

print("✅ Frames recortados correctamente (modo grilla)")