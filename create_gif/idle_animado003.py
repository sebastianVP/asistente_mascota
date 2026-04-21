from PIL import Image
import os

# Carpeta de entrada y salida
FRAME_DIR = "frames_clean_final2"
OUTPUT_GIF = "asistente_P005.gif"

def process_frame_for_gif(img):
    """
    Convierte una imagen RGBA a modo P preservando la transparencia 
    sin usar filtros de color que borren los ojos.
    """
    img = img.convert("RGBA")
    
    # Creamos una máscara desde el canal alfa
    alpha = img.getchannel('A')
    
    # Convertimos la imagen a RGB (sin alfa) primero
    img_rgb = img.convert('RGB')
    
    # Convertimos a modo paleta (P) con una paleta adaptativa
    # Reservamos un color para la transparencia
    img_p = img_rgb.convert('P', palette=Image.ADAPTIVE, colors=255)
    
    # Creamos una nueva imagen donde el índice 255 será transparente
    transparent_index = 255
    
    # Aplicamos la máscara del canal alfa: 
    # Donde alfa es bajo (transparente), ponemos el índice 255
    mask = Image.eval(alpha, lambda a: 255 if a < 128 else 0)
    img_p.paste(transparent_index, mask)
    
    return img_p

# 1. Cargar los frames
frames_processed = []
# Usamos un loop dinámico por si no siempre hay exactamente 16
filenames = sorted([f for f in os.listdir(FRAME_DIR) if f.endswith(".png")])

for name in filenames:
    path = os.path.join(FRAME_DIR, name)
    img = Image.open(path)
    
    # Procesamos cada frame para el GIF
    frame_p = process_frame_for_gif(img)
    frames_processed.append(frame_p)

# 2. Crear el GIF
if frames_processed:
    frames_processed[0].save(
        OUTPUT_GIF,
        save_all=True,
        append_images=frames_processed[1:],
        duration=80,      # velocidad (ms)
        loop=0,           # bucle infinito
        transparency=255, # El índice que definimos como transparente
        disposal=2        # CRUCIAL: Limpia el frame anterior para evitar el "encimado"
    )
    print(f"🎉 GIF '{OUTPUT_GIF}' creado correctamente con transparencia real")
else:
    print("❌ No se encontraron imágenes en la carpeta.")