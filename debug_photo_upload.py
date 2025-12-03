#!/usr/bin/env python3
"""
Script de diagnóstico para detectar problemas en el preview de imágenes
"""

import re
import os

def debug_photo_upload_javascript():
    """
    Analiza el JavaScript del archivo HTML para detectar problemas
    """
    
    print("🔍 DIAGNÓSTICO PREVIEW DE IMÁGENES")
    print("=" * 50)
    
    html_file = "/Users/peterfulle/Desktop/abcpet-master/abcpet_app/templates/dashboard/register_host.html"
    
    if not os.path.exists(html_file):
        print(f"❌ Archivo no encontrado: {html_file}")
        return False
    
    try:
        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"❌ Error leyendo archivo: {e}")
        return False
    
    print("✅ Archivo cargado correctamente")
    
    # Test 1: Verificar que initializePhotoUpload está definida
    print("\n🔍 Test 1: Verificando función initializePhotoUpload...")
    if "function initializePhotoUpload()" in content:
        print("✅ Función initializePhotoUpload encontrada")
    else:
        print("❌ Función initializePhotoUpload NO encontrada")
        return False
    
    # Test 2: Verificar que se llama la función
    print("\n🔍 Test 2: Verificando llamada a initializePhotoUpload...")
    if "initializePhotoUpload();" in content:
        print("✅ initializePhotoUpload() se está llamando")
    else:
        print("❌ initializePhotoUpload() NO se está llamando")
        return False
    
    # Test 3: Verificar addEventListener en los inputs
    print("\n🔍 Test 3: Verificando event listeners...")
    if "input.addEventListener('change'" in content:
        print("✅ Event listeners encontrados")
    else:
        print("❌ Event listeners NO encontrados")
        return False
    
    # Test 4: Verificar querySelector para photo-upload-item
    print("\n🔍 Test 4: Verificando selectores...")
    if "querySelectorAll('.photo-upload-item input[type=\"file\"]')" in content:
        print("✅ Selector de inputs encontrado")
    else:
        print("❌ Selector de inputs NO encontrado")
        return False
    
    # Test 5: Verificar implementación de preview
    print("\n🔍 Test 5: Verificando implementación de preview...")
    preview_checks = [
        "FileReader",
        "readAsDataURL",
        "createElement('img')",
        "preview-image"
    ]
    
    found_preview = 0
    for check in preview_checks:
        if check in content:
            found_preview += 1
            print(f"✅ {check} encontrado")
        else:
            print(f"❌ {check} NO encontrado")
    
    if found_preview < 3:
        print(f"❌ Preview incompleto ({found_preview}/{len(preview_checks)})")
        return False
    else:
        print(f"✅ Preview implementado ({found_preview}/{len(preview_checks)})")
    
    # Test 6: Verificar estructura HTML
    print("\n🔍 Test 6: Verificando estructura HTML...")
    html_checks = [
        'class="photo-upload-grid"',
        'class="photo-upload-item"',
        'class="photo-upload-card"',
        'name="album_foto_1"',
        'name="album_foto_2"',
        'name="album_foto_3"',
        'name="album_foto_4"'
    ]
    
    found_html = 0
    for check in html_checks:
        if check in content:
            found_html += 1
            print(f"✅ {check} encontrado")
        else:
            print(f"❌ {check} NO encontrado")
    
    if found_html < 6:
        print(f"❌ Estructura HTML incompleta ({found_html}/{len(html_checks)})")
        return False
    else:
        print(f"✅ Estructura HTML completa ({found_html}/{len(html_checks)})")
    
    # Test 7: Verificar errores comunes de JavaScript
    print("\n🔍 Test 7: Verificando posibles errores de sintaxis...")
    js_errors = []
    
    # Buscar funciones sin cerrar
    open_functions = content.count("function")
    close_braces = content.count("}")
    if abs(open_functions - close_braces) > 5:  # Tolerancia para otras estructuras
        js_errors.append("Posible problema con llaves {} desbalanceadas")
    
    # Buscar addEventListener mal escritos
    if "addEventListner" in content:  # Error común
        js_errors.append("addEventListener mal escrito")
    
    # Buscar variables no definidas
    if "querySelectorAll" in content and "document.querySelectorAll" not in content:
        js_errors.append("Posible uso de querySelectorAll sin document")
    
    if js_errors:
        print("❌ Errores potenciales encontrados:")
        for error in js_errors:
            print(f"   - {error}")
        return False
    else:
        print("✅ No se detectaron errores obvios de sintaxis")
    
    # Test 8: Verificar que los IDs de los inputs coincidan con el JavaScript
    print("\n🔍 Test 8: Verificando concordancia de IDs...")
    input_pattern = r'input.*name="(album_foto_\d+)"'
    inputs_found = re.findall(input_pattern, content)
    
    if len(inputs_found) >= 4:
        print(f"✅ Inputs encontrados: {inputs_found}")
    else:
        print(f"❌ Solo se encontraron {len(inputs_found)} inputs: {inputs_found}")
        return False
    
    print("\n🎯 DIAGNÓSTICO COMPLETO")
    print("=" * 50)
    print("✅ Todos los componentes básicos están presentes")
    print("✅ JavaScript parece estar bien estructurado")
    print("✅ HTML tiene la estructura correcta")
    
    print("\n🔧 POSIBLES CAUSAS DEL PROBLEMA:")
    print("1. Error de JavaScript en tiempo de ejecución (revisar consola del navegador)")
    print("2. Conflicto con otros scripts JavaScript")
    print("3. CSS que interfiere con la funcionalidad")
    print("4. Problema con event bubbling o propagation")
    print("5. Error en el selector de elementos")
    
    print("\n📋 PASOS PARA DEBUGGEAR:")
    print("1. Abre la consola del navegador (F12)")
    print("2. Ve a la pestaña Console")
    print("3. Recarga la página")
    print("4. Busca errores en rojo")
    print("5. Intenta subir una imagen y observa los errores")
    
    return True

if __name__ == "__main__":
    debug_photo_upload_javascript()
