#!/usr/bin/env python3
"""
Script de prueba específico para la funcionalidad de subida de fotos del álbum
ABCPet Host - Formulario de registro
"""

import os
import sys
import time
import subprocess
import webbrowser
from pathlib import Path

# Color codes for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header(title):
    """Imprime un encabezado formateado"""
    print(f"\n{Colors.BLUE}{Colors.BOLD}{'='*70}{Colors.END}")
    print(f"{Colors.BLUE}{Colors.BOLD}{title.center(70)}{Colors.END}")
    print(f"{Colors.BLUE}{Colors.BOLD}{'='*70}{Colors.END}\n")

def print_success(message):
    """Imprime mensaje de éxito"""
    print(f"{Colors.GREEN}✅ {message}{Colors.END}")

def print_error(message):
    """Imprime mensaje de error"""
    print(f"{Colors.RED}❌ {message}{Colors.END}")

def print_warning(message):
    """Imprime mensaje de advertencia"""
    print(f"{Colors.YELLOW}⚠️  {message}{Colors.END}")

def print_info(message):
    """Imprime mensaje informativo"""
    print(f"{Colors.BLUE}ℹ️  {message}{Colors.END}")

def check_server_status():
    """Verifica si el servidor Django está funcionando"""
    print_header("VERIFICACIÓN DEL SERVIDOR")
    
    try:
        import requests
        response = requests.get("http://192.168.100.17:8002/", timeout=5)
        if response.status_code == 200:
            print_success("Servidor Django funcionando correctamente")
            return True
        else:
            print_error(f"Servidor responde con código: {response.status_code}")
            return False
    except ImportError:
        print_warning("Módulo requests no disponible, saltando verificación HTTP")
        return True
    except Exception as e:
        print_error(f"Error al conectar con el servidor: {str(e)}")
        return False

def check_template_file():
    """Verifica que el archivo de template tenga la funcionalidad de fotos"""
    print_header("VERIFICACIÓN DEL TEMPLATE")
    
    template_path = "abcpet_app/templates/dashboard/register_host.html"
    
    if not os.path.exists(template_path):
        print_error(f"Template no encontrado: {template_path}")
        return False
    
    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Verificar elementos críticos para la subida de fotos
        critical_elements = [
            'album_foto_1',
            'album_foto_2', 
            'album_foto_3',
            'album_foto_4',
            'photo-upload-card',
            'drag-drop',
            'multipart/form-data',
            'initializePhotoUpload',
        ]
        
        found_elements = 0
        for element in critical_elements:
            if element in content:
                print_success(f"Elemento encontrado: {element}")
                found_elements += 1
            else:
                print_warning(f"Elemento no encontrado: {element}")
        
        if found_elements >= len(critical_elements) * 0.7:
            print_success("Template parece tener la funcionalidad de fotos implementada")
            return True
        else:
            print_error("Template puede estar faltando funcionalidad crítica")
            return False
            
    except Exception as e:
        print_error(f"Error al leer template: {str(e)}")
        return False

def check_model_and_form():
    """Verifica que el modelo y formulario tengan los campos necesarios"""
    print_header("VERIFICACIÓN DE MODELO Y FORMULARIO")
    
    # Verificar modelo ABCPetHost
    model_path = "abcpet_app/models.py"
    form_path = "abcpet_app/forms.py"
    
    try:
        # Verificar campos del modelo
        with open(model_path, 'r', encoding='utf-8') as f:
            model_content = f.read()
        
        album_fields = ['album_foto_1', 'album_foto_2', 'album_foto_3', 'album_foto_4']
        model_fields_found = 0
        
        for field in album_fields:
            if field in model_content:
                print_success(f"Campo del modelo encontrado: {field}")
                model_fields_found += 1
            else:
                print_error(f"Campo del modelo NO encontrado: {field}")
        
        # Verificar formulario
        with open(form_path, 'r', encoding='utf-8') as f:
            form_content = f.read()
        
        if 'ABCPetHostForm' in form_content:
            print_success("Formulario ABCPetHostForm encontrado")
        else:
            print_error("Formulario ABCPetHostForm NO encontrado")
        
        # Verificar que los campos estén en Meta.fields
        if '__all__' in form_content or all(field in form_content for field in album_fields):
            print_success("Campos de álbum incluidos en el formulario")
        else:
            print_warning("Posible problema con campos del formulario")
        
        return model_fields_found >= 3
        
    except Exception as e:
        print_error(f"Error al verificar modelo/formulario: {str(e)}")
        return False

def check_media_configuration():
    """Verifica la configuración de archivos multimedia"""
    print_header("VERIFICACIÓN DE CONFIGURACIÓN MEDIA")
    
    settings_path = "abcpet_project/settings.py"
    
    try:
        with open(settings_path, 'r', encoding='utf-8') as f:
            settings_content = f.read()
        
        # Verificar configuraciones críticas
        media_configs = [
            'MEDIA_URL',
            'MEDIA_ROOT',
            'FILE_UPLOAD_MAX_MEMORY_SIZE',
        ]
        
        configs_found = 0
        for config in media_configs:
            if config in settings_content:
                print_success(f"Configuración encontrada: {config}")
                configs_found += 1
            else:
                print_warning(f"Configuración posiblemente faltante: {config}")
        
        # Verificar directorio media
        if os.path.exists('media'):
            print_success("Directorio media existe")
        else:
            print_warning("Directorio media no encontrado")
        
        return configs_found >= 2
        
    except Exception as e:
        print_error(f"Error al verificar configuración: {str(e)}")
        return False

def open_test_page():
    """Abre la página de prueba en el navegador"""
    print_header("ABRIENDO PÁGINA DE PRUEBA")
    
    test_url = "http://192.168.100.17:8002/register_host/"
    
    print_info(f"Abriendo: {test_url}")
    
    try:
        webbrowser.open(test_url)
        print_success("Página abierta en el navegador")
        return True
    except Exception as e:
        print_error(f"Error al abrir navegador: {str(e)}")
        print_info(f"Por favor, abre manualmente: {test_url}")
        return False

def generate_test_instructions():
    """Genera instrucciones detalladas para probar manualmente"""
    print_header("INSTRUCCIONES DE PRUEBA MANUAL")
    
    instructions = [
        "1. Ir a la sección 'Álbum de Fotos de tu Propiedad'",
        "2. Verificar que aparezcan 4 áreas de subida de fotos",
        "3. Intentar arrastrar y soltar una imagen en la primera área",
        "4. Verificar que aparezca una vista previa de la imagen",
        "5. Intentar hacer clic en 'Seleccionar archivo' para subir una imagen",
        "6. Repetir el proceso para las 4 fotos requeridas",
        "7. Intentar enviar el formulario con las 4 fotos subidas",
        "8. Verificar que no aparezcan errores de validación",
        "9. Confirmar que las fotos se guarden correctamente",
    ]
    
    print_info("PASOS PARA PROBAR LA FUNCIONALIDAD:")
    for instruction in instructions:
        print(f"   {instruction}")
    
    print_info("\nQUÉ BUSCAR:")
    print("   • Las áreas de drag & drop deben tener bordes punteados")
    print("   • Debe aparecer vista previa después de subir cada foto")
    print("   • Los iconos de FontAwesome deben mostrarse correctamente")
    print("   • El formulario debe validar que se suban al menos 4 fotos")
    print("   • No debe haber errores en la consola del navegador")
    
    print_info(f"\nURL DE PRUEBA: http://192.168.100.17:8002/register_host/")

def main():
    """Función principal del script"""
    print_header("SCRIPT DE PRUEBA - ÁLBUM DE FOTOS ABCPet")
    
    print_info("Ejecutando verificaciones previas a la prueba manual...")
    
    # Ejecutar todas las verificaciones
    checks = [
        ("Servidor Django", check_server_status),
        ("Template HTML", check_template_file),
        ("Modelo y Formulario", check_model_and_form),
        ("Configuración Media", check_media_configuration),
    ]
    
    results = {}
    for check_name, check_func in checks:
        print_info(f"\nEjecutando: {check_name}")
        results[check_name] = check_func()
        time.sleep(0.5)
    
    # Resumen de resultados
    print_header("RESUMEN DE VERIFICACIONES")
    
    passed = sum(1 for result in results.values() if result)
    total = len(results)
    
    for check_name, result in results.items():
        status = "✅ PASÓ" if result else "❌ FALLÓ"
        color = Colors.GREEN if result else Colors.RED
        print(f"{color}{status}{Colors.END} - {check_name}")
    
    print(f"\nResultado: {passed}/{total} verificaciones pasaron")
    
    if passed >= total * 0.75:
        print_success("La mayoría de verificaciones pasaron. Procediendo con prueba manual...")
        
        # Abrir página de prueba
        open_test_page()
        
        # Mostrar instrucciones
        generate_test_instructions()
        
        print_header("PRUEBA MANUAL INICIADA")
        print_info("Por favor, sigue las instrucciones anteriores para probar la funcionalidad")
        print_info("Presiona Ctrl+C para terminar cuando hayas completado las pruebas")
        
        try:
            input("\nPresiona Enter para continuar o Ctrl+C para salir...")
        except KeyboardInterrupt:
            print_info("\nPrueba terminada por el usuario")
        
    else:
        print_error("Varias verificaciones fallaron. Revisa los problemas antes de probar.")
        print_info("Verifica que el servidor esté funcionando y los archivos estén correctos")
    
    print_header("FIN DE SCRIPT DE PRUEBA")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print_error("\nScript interrumpido por el usuario")
        sys.exit(1)
    except Exception as e:
        print_error(f"Error inesperado: {str(e)}")
        sys.exit(1)
