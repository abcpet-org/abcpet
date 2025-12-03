#!/usr/bin/env python
"""
Script de prueba para validar documentos OCR con ambos formatos de cédula chilena
"""
import os
import sys
import django
from django.core.files.uploadedfile import SimpleUploadedFile

# Configurar Django
sys.path.append('/Users/peterfulle/Desktop/abcpet-master')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import CustomUser, CedulaChilena
from abcpet_app.views import validate_chilean_id_document

def test_cedula_format(cedula_path, format_name, user):
    """
    Prueba un formato específico de cédula
    """
    print(f"\n=== PRUEBA FORMATO {format_name.upper()} ===")
    print(f"Archivo: {cedula_path}")
    
    if not os.path.exists(cedula_path):
        print(f"❌ ERROR: Archivo no encontrado: {cedula_path}")
        return
    
    with open(cedula_path, 'rb') as f:
        file_content = f.read()
    
    # Crear archivo simulado como si fuera subido por formulario
    uploaded_file = SimpleUploadedFile(
        name=f'cedula_{format_name}.png',
        content=file_content,
        content_type='image/png'
    )
    
    print(f"Archivo cargado: {uploaded_file.name} ({len(file_content)} bytes)")
    print(f"Usuario: {user.first_name} {user.last_name}")
    print()
    
    # Limpiar cédulas existentes del usuario
    CedulaChilena.objects.filter(user=user).delete()
    
    # Ejecutar validación
    print("Ejecutando validación OCR...")
    result = validate_chilean_id_document(uploaded_file, user)
    
    print("=== RESULTADO DE VALIDACIÓN ===")
    print(f"Válido: {result['valid']}")
    print(f"Razón: {result['reason']}")
    
    if result['valid'] and 'extracted_data' in result:
        data = result['extracted_data']
        print(f"\n=== DATOS EXTRAÍDOS ===")
        print(f"Nombres: {data.get('nombres', 'N/A')}")
        print(f"Apellidos: {data.get('apellidos', 'N/A')}")
        print(f"RUT: {data.get('rut', 'N/A')}")
        print(f"Sexo: {data.get('sexo', 'N/A')}")
        print(f"Nacionalidad: {data.get('nacionalidad', 'N/A')}")
        print(f"Fecha Nacimiento: {data.get('fecha_nacimiento', 'N/A')}")
        print(f"Fecha Emisión: {data.get('fecha_emision', 'N/A')}")
        print(f"Fecha Vencimiento: {data.get('fecha_vencimiento', 'N/A')}")
    
    # Verificar si se guardó en la base de datos
    try:
        cedula = CedulaChilena.objects.get(user=user)
        print(f"\n=== GUARDADO EN BD ===")
        print(f"ID: {cedula.id}")
        print(f"Formato: {cedula.formato_cedula}")
        print(f"Estado documento: {cedula.estado_documento}")
        print(f"Estado verificación: {cedula.estado_verificacion}")
        print(f"Días para vencimiento: {cedula.dias_para_vencimiento}")
        
        if result['valid']:
            print("✅ ÉXITO: Documento procesado y guardado correctamente!")
        else:
            print("⚠️  ADVERTENCIA: Documento rechazado pero información guardada para revisión.")
            
    except CedulaChilena.DoesNotExist:
        print("❌ ERROR: No se guardó información en la base de datos.")
    
    print("-" * 60)


def test_all_formats():
    """
    Prueba todos los formatos de cédula disponibles
    """
    print("=== PRUEBA COMPLETA DE VALIDACIÓN OCR CÉDULAS CHILENAS ===")
    
    # Crear o obtener usuario de prueba
    try:
        user = CustomUser.objects.get(email='test@example.com')
        print(f"Usuario existente encontrado: {user.first_name} {user.last_name}")
    except CustomUser.DoesNotExist:
        user = CustomUser(
            email='test@example.com',
            username='testuser',
            first_name='Marcela Carolina',  # Para que coincida con las cédulas de prueba
            last_name='Fredez Vidal'        
        )
        user.set_password('testpass123')
        user.save()
        print(f"Usuario creado: {user.first_name} {user.last_name}")
    
    # Definir archivos de prueba
    test_files = [
        {
            'path': '/Users/peterfulle/Desktop/abcpet-master/static/abcpet_app/cedulaformatoantiguo..png',
            'format': 'antiguo'
        },
        {
            'path': '/Users/peterfulle/Desktop/abcpet-master/static/abcpet_app/cedulaformatonuevo.png',
            'format': 'nuevo'
        },
        {
            'path': '/Users/peterfulle/Desktop/abcpet-master/static/cedula.png',
            'format': 'referencia'
        }
    ]
    
    # Probar cada formato
    for test_file in test_files:
        test_cedula_format(test_file['path'], test_file['format'], user)
    
    # Mostrar resumen final
    print("\n=== RESUMEN FINAL ===")
    cedulas = CedulaChilena.objects.filter(user=user)
    print(f"Total de cédulas procesadas: {cedulas.count()}")
    
    for cedula in cedulas:
        print(f"- {cedula.formato_cedula}: {cedula.estado_verificacion} ({cedula.estado_documento})")


if __name__ == '__main__':
    test_all_formats()
