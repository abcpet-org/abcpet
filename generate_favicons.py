#!/usr/bin/env python3
"""
Script para generar todos los favicons desde la imagen original
"""
from PIL import Image
import os

# Ruta base
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FAVICON_DIR = os.path.join(BASE_DIR, 'static', 'abcpet_app', 'images', 'favicon')
ORIGINAL = os.path.join(FAVICON_DIR, 'favicon-original.png')

# Crear directorio si no existe
os.makedirs(FAVICON_DIR, exist_ok=True)

print(f"📂 Directorio de favicon: {FAVICON_DIR}")
print(f"🖼️  Imagen original: {ORIGINAL}")

# Verificar que existe el archivo original
if not os.path.exists(ORIGINAL):
    print(f"❌ Error: No se encuentra {ORIGINAL}")
    exit(1)

# Abrir imagen original
img = Image.open(ORIGINAL)
print(f"✅ Imagen cargada: {img.size} px, modo: {img.mode}")

# Convertir a RGBA si no lo está
if img.mode != 'RGBA':
    img = img.convert('RGBA')
    print("🔄 Convertido a RGBA")

# Tamaños a generar
sizes = {
    'favicon-16x16.png': (16, 16),
    'favicon-32x32.png': (32, 32),
    'apple-touch-icon.png': (180, 180),
    'android-chrome-192x192.png': (192, 192),
    'android-chrome-512x512.png': (512, 512),
}

print("\n🎨 Generando favicons...")

# Generar cada tamaño
for filename, size in sizes.items():
    output_path = os.path.join(FAVICON_DIR, filename)
    resized = img.resize(size, Image.Resampling.LANCZOS)
    resized.save(output_path, 'PNG', optimize=True)
    print(f"  ✅ {filename} ({size[0]}x{size[1]})")

# Generar favicon.ico (contiene múltiples tamaños)
print("\n🔨 Generando favicon.ico...")
ico_sizes = [(16, 16), (32, 32), (48, 48)]
ico_images = [img.resize(size, Image.Resampling.LANCZOS) for size in ico_sizes]
ico_path = os.path.join(FAVICON_DIR, 'favicon.ico')
ico_images[0].save(
    ico_path,
    format='ICO',
    sizes=ico_sizes,
    append_images=ico_images[1:]
)
print(f"  ✅ favicon.ico (16x16, 32x32, 48x48)")

# Copiar también al directorio raíz de static
root_favicon = os.path.join(BASE_DIR, 'static', 'abcpet_app', 'favicon.ico')
img_32 = img.resize((32, 32), Image.Resampling.LANCZOS)
img_32.save(root_favicon, format='ICO')
print(f"  ✅ Copiado a {root_favicon}")

# Copiar favicon.png genérico
favicon_png = os.path.join(BASE_DIR, 'static', 'abcpet_app', 'images', 'favicon.png')
img_192 = img.resize((192, 192), Image.Resampling.LANCZOS)
img_192.save(favicon_png, 'PNG', optimize=True)
print(f"  ✅ favicon.png genérico (192x192)")

print("\n✨ ¡Todos los favicons generados exitosamente!")
print(f"📁 Ubicación: {FAVICON_DIR}")
