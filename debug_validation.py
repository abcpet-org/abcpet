#!/usr/bin/env python
"""
Script de prueba para debuggear la validación OCR
"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import CustomUser
from abcpet_app.views import validate_chilean_id_document
from django.core.files.uploadedfile import SimpleUploadedFile

def test_validation_debug():
    print("=== DEBUG VALIDACIÓN OCR ===\n")
    
    # Obtener usuario Joaquín (que debería coincidir)
    try:
        user = CustomUser.objects.get(email='joaquin@test.com')
        print(f"✅ Usuario coincidente: {user.first_name} {user.last_name}")
    except CustomUser.DoesNotExist:
        print("❌ Usuario joaquin@test.com no existe")
        return
    
    # Probar con formato nuevo
    print("\n=== PROBANDO FORMATO NUEVO ===")
    with open('/Users/peterfulle/Desktop/abcpet-master/static/abcpet_app/cedulaformatonuevo.png', 'rb') as f:
        file_content = f.read()
    
    uploaded_file = SimpleUploadedFile(
        "cedula_nuevo.png",
        file_content,
        content_type="image/png"
    )
    
    print("🔍 Ejecutando validación...")
    result = validate_chilean_id_document(uploaded_file, user)
    
    print(f"\n📊 RESULTADO:")
    print(f"   Valid: {result.get('valid', 'N/A')}")
    print(f"   Reason: {result.get('reason', 'N/A')}")
    
    if 'extracted_data' in result:
        data = result['extracted_data']
        print(f"\n📋 DATOS EXTRAÍDOS:")
        print(f"   Nombres: '{data.get('nombres', 'N/A')}'")
        print(f"   Apellidos: '{data.get('apellidos', 'N/A')}'")
        print(f"   RUT: '{data.get('rut', 'N/A')}'")
        print(f"   Sexo: '{data.get('sexo', 'N/A')}'")
        print(f"   Formato: '{data.get('formato', 'N/A')}'")
    else:
        print("❌ No hay extracted_data en el resultado")

if __name__ == "__main__":
    test_validation_debug()
