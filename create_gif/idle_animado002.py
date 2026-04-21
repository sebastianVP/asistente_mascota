from PIL import Image
import os


def remove_checkerboard(img):
    img = img.convert("RGBA")
    data = img.getdata()

    new_data = []
    for pixel in data:
        r, g, b, a = pixel

        # detectar gris claro o blanco del patrón
        if (r > 200 and g > 200 and b > 200) or (r > 180 and g > 180 and b > 180):
            new_data.append((255, 255, 255, 0))  # transparente
        else:
            new_data.append(pixel)

    img.putdata(new_data)
    return img

# Carpeta donde están tus frames
FRAME_DIR = "frames_clean2"

# Cargar frames en orden
frames = []
for i in range(16):
    path = os.path.join(FRAME_DIR, f"frame_{i:02d}.png")
    frame = Image.open(path).convert("RGBA")
    frames.append(frame)

# Convertir a modo P (requerido para GIF con transparencia)
frames_p = []
for frame in frames:
    frames_p.append(frame.convert("P", palette=Image.ADAPTIVE))
"""
def remove_checkerboard(img):
    img = img.convert("RGBA")
    data = img.getdata()

    new_data = []
    for pixel in data:
        r, g, b, a = pixel

        # detectar gris claro o blanco del patrón
        if (r > 200 and g > 200 and b > 200) or (r > 180 and g > 180 and b > 180):
            new_data.append((255, 255, 255, 0))  # transparente
        else:
            new_data.append(pixel)

    img.putdata(new_data)
    return img

frames_p = []

for i in range(16):
    img = Image.open(f"frames_clean2/frame_{i:02d}.png")
    img = remove_checkerboard(img)
    img.save(f"frames/frame_{i:02d}.png")  # sobrescribe limpio
    frames_p.append(img)
"""
# Crear GIF
frames_p[0].save(
    "asistente_P002.gif",
    save_all=True,
    append_images=frames_p[1:],
    duration=80,   # velocidad (ms)
    loop=0,
    transparency=0,
    disposal=2
)

print("🎉 GIF creado correctamente")