#!/usr/bin/env python3
"""
Script para diagnosticar la página Django renderizada
"""

import urllib.request
import urllib.error
import re

def diagnose_django_page():
    """
    Descarga la página Django y analiza la estructura HTML real
    """
    
    print("🔍 DIAGNÓSTICO PÁGINA DJANGO RENDERIZADA")
    print("=" * 60)
    
    url = "http://192.168.100.17:8003/register_host/"
    
    try:
        print(f"📡 Descargando página: {url}")
        
        # Crear request con headers para evitar redirecciones de login
        req = urllib.request.Request(url)
        req.add_header('User-Agent', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)')
        
        with urllib.request.urlopen(req, timeout=10) as response:
            if response.status == 200:
                html_content = response.read().decode('utf-8')
                print("✅ Página descargada correctamente")
            else:
                print(f"❌ Status: {response.status}")
                return False
                
    except urllib.error.HTTPError as e:
        if e.code == 302:
            print("⚠️ Página redirige (probablemente requiere login)")
            print("🔧 Vamos a analizar el template directamente")
            return analyze_template_directly()
        else:
            print(f"❌ Error HTTP {e.code}: {e.reason}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    # Analizar la página descargada
    return analyze_rendered_page(html_content)

def analyze_template_directly():
    """
    Analiza el template Django directamente
    """
    print("\n📁 ANALIZANDO TEMPLATE DJANGO DIRECTAMENTE")
    
    template_file = "/Users/peterfulle/Desktop/abcpet-master/abcpet_app/templates/dashboard/register_host.html"
    
    try:
        with open(template_file, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"❌ Error leyendo template: {e}")
        return False
    
    print("✅ Template cargado")
    
    # Buscar cómo se renderizan los campos del formulario
    print("\n🔍 ANALIZANDO RENDERIZADO DE CAMPOS:")
    
    # Buscar campos del formulario
    form_fields = [
        'form.album_foto_1',
        'form.album_foto_2', 
        'form.album_foto_3',
        'form.album_foto_4'
    ]
    
    for field in form_fields:
        if f'{{{{ {field} }}}}' in content:
            print(f"✅ Campo encontrado: {field}")
        else:
            print(f"❌ Campo NO encontrado: {field}")
    
    # Buscar labels y IDs
    id_patterns = [
        'form.album_foto_1.id_for_label',
        'form.album_foto_2.id_for_label',
        'form.album_foto_3.id_for_label', 
        'form.album_foto_4.id_for_label'
    ]
    
    print("\n🔍 ANALIZANDO IDs DE LABELS:")
    for pattern in id_patterns:
        if pattern in content:
            print(f"✅ ID pattern encontrado: {pattern}")
        else:
            print(f"❌ ID pattern NO encontrado: {pattern}")
    
    # Verificar JavaScript
    print("\n🔍 ANALIZANDO JAVASCRIPT:")
    js_indicators = [
        "initializePhotoUpload",
        "querySelectorAll('.photo-upload-item input[type=\"file\"]')",
        "addEventListener('change'",
        "FileReader",
        "readAsDataURL"
    ]
    
    for indicator in js_indicators:
        if indicator in content:
            print(f"✅ JS: {indicator}")
        else:
            print(f"❌ JS: {indicator}")
    
    print("\n💡 RECOMENDACIÓN:")
    print("Los campos de Django se renderizan con IDs como 'id_album_foto_1'")
    print("El JavaScript debería funcionar si encuentra los inputs correctamente")
    print("Los logs de consola del navegador nos dirán exactamente qué está pasando")
    
    return True

def analyze_rendered_page(html_content):
    """
    Analiza la página HTML renderizada
    """
    print("\n🔍 ANALIZANDO PÁGINA RENDERIZADA")
    
    # Buscar inputs de archivo reales
    file_input_pattern = r'<input[^>]*type=["\']file["\'][^>]*>'
    file_inputs = re.findall(file_input_pattern, html_content, re.IGNORECASE)
    
    print(f"\n📁 INPUTS DE ARCHIVO ENCONTRADOS: {len(file_inputs)}")
    
    for i, input_html in enumerate(file_inputs):
        print(f"\nInput {i+1}:")
        print(f"  HTML: {input_html}")
        
        # Extraer ID y name
        id_match = re.search(r'id=["\']([^"\']+)["\']', input_html)
        name_match = re.search(r'name=["\']([^"\']+)["\']', input_html)
        
        if id_match:
            print(f"  ID: {id_match.group(1)}")
        if name_match:
            print(f"  NAME: {name_match.group(1)}")
    
    # Buscar estructura HTML
    print(f"\n🏗️ ESTRUCTURA HTML:")
    
    structure_checks = [
        ('photo-upload-grid', 'Grid container'),
        ('photo-upload-item', 'Upload items'),
        ('photo-upload-card', 'Upload cards'),
        ('upload-overlay', 'Overlay elements')
    ]
    
    for class_name, description in structure_checks:
        count = len(re.findall(f'class=["\'][^"\']*{class_name}', html_content))
        print(f"  {description}: {count} encontrados")
    
    # Verificar JavaScript
    if "initializePhotoUpload" in html_content:
        print("✅ JavaScript initializePhotoUpload encontrado")
    else:
        print("❌ JavaScript initializePhotoUpload NO encontrado")
    
    print("\n🎯 RESUMEN:")
    if len(file_inputs) >= 4:
        print("✅ Estructura correcta: 4+ inputs de archivo encontrados")
        print("✅ La funcionalidad debería funcionar")
        print("🔍 Si no funciona, revisar consola del navegador para errores JS")
    else:
        print(f"❌ Problema: Solo {len(file_inputs)} inputs encontrados (necesarios: 4)")
    
    return True

if __name__ == "__main__":
    diagnose_django_page()
