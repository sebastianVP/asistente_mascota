from PIL import Image
import numpy as np
import imageio

img = Image.open("asistente_P001.png").convert("RGBA")

frames = []

for i in range(30):
    # Oscilaciones suaves
    scale = 1 + 0.03 * np.sin(i * 0.3)   # respiración
    angle = 2 * np.sin(i * 0.2)          # leve rotación
    offset_y = int(5 * np.sin(i * 0.4))  # rebote

    # Escalar
    w, h = img.size
    new_size = (int(w * scale), int(h * scale))
    frame = img.resize(new_size, Image.LANCZOS)

    # Rotar
    frame = frame.rotate(angle, resample=Image.BICUBIC, expand=True)

    # Crear canvas transparente
    canvas = Image.new("RGBA", (w+100, h+100), (0,0,0,0))
    
    # Centrar con desplazamiento
    x = (canvas.width - frame.width) // 2
    y = (canvas.height - frame.height) // 2 + offset_y

    canvas.paste(frame, (x, y), frame)

    frames.append(canvas)

# Guardar GIF
imageio.mimsave("asistente_P001.gif", frames, duration=0.05)