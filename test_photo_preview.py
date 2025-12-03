#!/usr/bin/env python3
"""
Script de prueba para verificar que la funcionalidad de preview de imágenes
del álbum de fotos esté funcionando correctamente.
"""

import urllib.request
import urllib.error
import re
import sys
from urllib.parse import urljoin

def test_photo_preview_functionality():
    """
    Verifica que la funcionalidad de preview de imágenes esté implementada correctamente
    """
    BASE_URL = "http://192.168.100.17:8003"
    REGISTER_HOST_URL = urljoin(BASE_URL, "/register_host/")
    
    print("🔍 TESTING PHOTO PREVIEW FUNCTIONALITY")
    print("=" * 50)
    
    try:
        # Test 1: Verificar que el servidor responda
        print("\n✅ Test 1: Verificando servidor Django...")
        try:
            with urllib.request.urlopen(BASE_URL, timeout=10) as response:
                if response.status == 200:
                    print("✅ Servidor Django funcionando correctamente")
                else:
                    print(f"❌ Servidor Django respondió con status: {response.status}")
                    return False
        except urllib.error.URLError as e:
            print(f"❌ Error conectando al servidor: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return False
    
    try:
        # Test 2: Verificar que la página de registro host cargue
        print("\n✅ Test 2: Verificando página de registro host...")
        try:
            with urllib.request.urlopen(REGISTER_HOST_URL, timeout=10) as response:
                if response.status == 200:
                    print("✅ Página register_host carga correctamente")
                    html_content = response.read().decode('utf-8')
                else:
                    print(f"❌ Página register_host respondió con status: {response.status}")
                    return False
        except urllib.error.URLError as e:
            print(f"❌ Error cargando página register_host: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return False
    
    # Test 3: Verificar que existe la función initializePhotoUpload
    print("\n✅ Test 3: Verificando función JavaScript initializePhotoUpload...")
    if "function initializePhotoUpload()" in html_content:
        print("✅ Función initializePhotoUpload encontrada")
    else:
        print("❌ Función initializePhotoUpload NO encontrada")
        return False
    
    # Test 4: Verificar que la función incluye preview de imágenes
    print("\n✅ Test 4: Verificando implementación de preview...")
    preview_indicators = [
        "preview-image",
        "FileReader",
        "readAsDataURL",
        "createElement('img')",
        "object-fit: cover"
    ]
    
    found_indicators = []
    for indicator in preview_indicators:
        if indicator in html_content:
            found_indicators.append(indicator)
    
    if len(found_indicators) >= 4:
        print(f"✅ Preview implementado correctamente ({len(found_indicators)}/{len(preview_indicators)} indicadores encontrados)")
        print(f"   Encontrados: {', '.join(found_indicators)}")
    else:
        print(f"❌ Preview parcialmente implementado ({len(found_indicators)}/{len(preview_indicators)} indicadores)")
        print(f"   Encontrados: {', '.join(found_indicators)}")
        print(f"   Faltantes: {', '.join(set(preview_indicators) - set(found_indicators))}")
        return False
    
    # Test 5: Verificar campos de álbum de fotos
    print("\n✅ Test 5: Verificando campos de álbum de fotos...")
    album_fields = ['album_foto_1', 'album_foto_2', 'album_foto_3', 'album_foto_4']
    found_fields = []
    
    for field in album_fields:
        if f'name="{field}"' in html_content or f'id="id_{field}"' in html_content:
            found_fields.append(field)
    
    if len(found_fields) == 4:
        print(f"✅ Todos los campos de álbum encontrados: {', '.join(found_fields)}")
    else:
        print(f"❌ Campos de álbum faltantes: {set(album_fields) - set(found_fields)}")
        return False
    
    # Test 6: Verificar CSS para preview
    print("\n✅ Test 6: Verificando estilos CSS para preview...")
    css_indicators = [
        "photo-upload-card",
        "preview-image", 
        "has-file",
        "overflow: hidden"
    ]
    
    found_css = []
    for indicator in css_indicators:
        if indicator in html_content:
            found_css.append(indicator)
    
    if len(found_css) >= 3:
        print(f"✅ CSS para preview implementado ({len(found_css)}/{len(css_indicators)} indicadores)")
    else:
        print(f"❌ CSS para preview incompleto ({len(found_css)}/{len(css_indicators)} indicadores)")
        return False
    
    # Test 7: Verificar función resetPhotoUpload mejorada
    print("\n✅ Test 7: Verificando función resetPhotoUpload...")
    if "previewImg.remove()" in html_content and "uploadIcon.style.display" in html_content:
        print("✅ Función resetPhotoUpload actualizada correctamente")
    else:
        print("❌ Función resetPhotoUpload no está actualizada")
        return False
    
    print("\n🎉 RESUMEN DE TESTS")
    print("=" * 50)
    print("✅ Servidor Django: Funcionando")
    print("✅ Página register_host: Cargando")
    print("✅ JavaScript initializePhotoUpload: Implementado")
    print("✅ Preview de imágenes: Implementado")
    print("✅ Campos álbum: Todos presentes")
    print("✅ CSS preview: Implementado")
    print("✅ Reset preview: Implementado")
    
    print("\n🎯 INSTRUCCIONES PARA PROBAR MANUALMENTE:")
    print("1. Abre: http://192.168.100.17:8003/register_host/")
    print("2. Ve a la sección 'Álbum de Fotos de tu Propiedad'")
    print("3. Sube una imagen en cualquiera de las 4 tarjetas")
    print("4. Deberías ver el PREVIEW de la imagen inmediatamente")
    print("5. El nombre del archivo aparecerá en la parte inferior")
    print("6. Puedes subir diferentes imágenes para ver los previews")
    
    return True

if __name__ == "__main__":
    success = test_photo_preview_functionality()
    if success:
        print("\n✅ TODOS LOS TESTS PASARON - Preview de imágenes implementado correctamente")
        sys.exit(0)
    else:
        print("\n❌ ALGUNOS TESTS FALLARON - Revisar implementación")
        sys.exit(1)
