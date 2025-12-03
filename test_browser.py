#!/usr/bin/env python3
"""
Script para probar el upload de fotos directamente en el navegador
y diagnosticar problemas
"""

import webbrowser
import time

def test_photo_upload_browser():
    """
    Abre el navegador y muestra instrucciones de testing
    """
    
    print("🔍 PRUEBA DE UPLOAD DE FOTOS EN NAVEGADOR")
    print("=" * 60)
    
    # Instrucciones
    print("\n📋 INSTRUCCIONES PARA TESTING:")
    print("1. Se abrirá el navegador con la página de registro")
    print("2. Abre la Consola del Desarrollador (F12 o Cmd+Option+I)")
    print("3. Ve a la pestaña 'Console'")
    print("4. Busca los mensajes que empiecen con 'DOM cargado...'")
    print("5. Intenta subir una imagen")
    print("6. Observa los mensajes en la consola")
    
    print("\n🔍 QUÉ BUSCAR EN LA CONSOLA:")
    print("✅ 'DOM cargado, inicializando funcionalidades...'")
    print("✅ 'Photo inputs encontrados: 4'")
    print("✅ 'Inicializando photo upload, inputs encontrados: 4'")
    print("✅ 'Cambio detectado en input: [ID] Files: 1'")
    print("✅ 'FileReader cargó la imagen para: [nombre]'")
    print("✅ 'Preview creado exitosamente para: [nombre]'")
    
    print("\n❌ ERRORES COMUNES:")
    print("- 'NO SE ENCONTRARON INPUTS DE ARCHIVO!'")
    print("- 'No se encontró upload-card para input'")
    print("- 'Error leyendo archivo'")
    
    print("\n🌐 ABRIENDO NAVEGADOR...")
    
    try:
        # Abrir la página de registro
        url = "http://192.168.100.17:8003/register_host/"
        webbrowser.open(url)
        print(f"✅ Navegador abierto: {url}")
        
        print("\n⚠️ NOTA IMPORTANTE:")
        print("Si la página pide login, usa cualquier usuario registrado")
        print("o ve al archivo test_preview.html que creamos anteriormente")
        
        print("\n🔧 TESTING ALTERNATIVO:")
        print("Si no funciona la página principal, prueba con:")
        print("file:///Users/peterfulle/Desktop/abcpet-master/test_preview.html")
        
    except Exception as e:
        print(f"❌ Error abriendo navegador: {e}")
        
    print("\n⏳ Esperando 3 segundos para abrir archivo de prueba...")
    time.sleep(3)
    
    try:
        # También abrir el archivo de prueba
        test_file = "file:///Users/peterfulle/Desktop/abcpet-master/test_preview.html"
        webbrowser.open_new_tab(test_file)
        print(f"✅ Archivo de prueba abierto: test_preview.html")
    except Exception as e:
        print(f"❌ Error abriendo archivo de prueba: {e}")
    
    print("\n📝 RESULTADO ESPERADO:")
    print("Al subir una imagen deberías ver:")
    print("1. La imagen aparece inmediatamente como preview")
    print("2. El nombre del archivo en la parte inferior")
    print("3. Un icono de check verde")
    print("4. Efectos hover suaves")
    
    print("\n🐛 SI NO FUNCIONA:")
    print("1. Revisa la consola para ver errores")
    print("2. Verifica que los archivos son imágenes válidas")
    print("3. Prueba con archivos pequeños (< 5MB)")
    print("4. Reporta los errores de consola exactos")

if __name__ == "__main__":
    test_photo_upload_browser()
