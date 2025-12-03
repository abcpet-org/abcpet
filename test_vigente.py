#!/usr/bin/env python
"""
Script de prueba para documentos vigentes
"""
import os
import django
import tempfile
from PIL import Image
from io import BytesIO
from datetime import date

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from abcpet_app.views import validate_chilean_id_document
from abcpet_app.models import CedulaChilena

User = get_user_model()

def create_mock_cedula_file():
    """Crear un archivo de imagen simulado"""
    # Crear una imagen simple
    img = Image.new('RGB', (800, 600), color='white')
    
    # Guardar en memoria
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    # Crear archivo Django
    return SimpleUploadedFile(
        "cedula_vigente.png",
        buffer.getvalue(),
        content_type="image/png"
    )

def test_save_functionality():
    """Probar funcionalidad de guardado con datos simulados"""
    print("=== PRUEBA DE GUARDADO DIRECTO ===")
    
    try:
        # Obtener usuario de prueba
        user = User.objects.filter(email='test@example.com').first()
        if not user:
            user = User.objects.create_user(
                email='test@example.com',
                first_name='Joaquín',
                last_name='León',
                password='testpass123'
            )
        
        # Crear registro directo en BD
        cedula = CedulaChilena.objects.create(
            user=user,
            imagen_documento=create_mock_cedula_file(),
            nombres='JOAQUÍN LEÓN',
            apellidos='FREDEZ MATURANA',
            rut='20.703.252-3',
            sexo='M',
            nacionalidad='CHILENA',
            fecha_nacimiento=date(1999, 3, 7),
            fecha_emision=date(2024, 1, 3),
            fecha_vencimiento=date(2034, 1, 3),
            formato_cedula='nuevo',
            texto_ocr_extraido='PRUEBA DE GUARDADO',
            estado_documento='vigente',
            estado_verificacion='aprobado'
        )
        
        print(f"✅ Cédula guardada correctamente:")
        print(f"   ID: {cedula.id}")
        print(f"   Nombres: {cedula.nombres}")
        print(f"   Apellidos: {cedula.apellidos}")
        print(f"   RUT: {cedula.rut}")
        print(f"   Estado: {cedula.estado_documento}")
        print(f"   Días para vencimiento: {cedula.dias_para_vencimiento}")
        
        # Verificar total en BD
        total = CedulaChilena.objects.count()
        print(f"\n📊 Total cédulas en BD: {total}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en prueba de guardado: {e}")
        return False

if __name__ == "__main__":
    success = test_save_functionality()
    print(f"\n🏁 Resultado: {'ÉXITO' if success else 'ERROR'}")
