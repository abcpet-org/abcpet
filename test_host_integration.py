#!/usr/bin/env python
"""
Script de prueba para validación OCR en host-account
"""
import os
import django
import requests
from io import BytesIO

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse
from abcpet_app.models import ABCPetHost, CedulaChilena

User = get_user_model()

def test_host_ocr_validation():
    """Probar validación OCR en la vista host-account"""
    print("=== PRUEBA DE VALIDACIÓN OCR EN HOST-ACCOUNT ===")
    
    try:
        # Obtener usuario host de prueba
        user = User.objects.get(email='host_test@example.com')
        host = ABCPetHost.objects.get(user=user)
        
        print(f"✅ Usuario host encontrado: {user.email}")
        print(f"   Estado inicial: {host.estado_verificacion}")
        print(f"   Desea verificación: {host.desea_verificacion}")
        
        # Crear cliente de prueba y autenticar
        client = Client()
        client.force_login(user)
        
        # Usar imagen de prueba existente
        image_path = '/Users/peterfulle/Desktop/abcpet-master/static/abcpet_app/cedulaformatonuevo.png'
        
        if not os.path.exists(image_path):
            print(f"❌ No se encontró imagen de prueba: {image_path}")
            return False
            
        # Preparar datos para POST
        with open(image_path, 'rb') as f:
            response = client.post(reverse('host_account_dashboard'), {
                'action': 'upload_identity_document',
                'identity_document': f
            })
        
        print(f"Status code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Respuesta: {data}")
            
            if data.get('success'):
                print("✅ VALIDACIÓN EXITOSA!")
                
                # Verificar cambios en BD
                host.refresh_from_db()
                print(f"   Nuevo estado host: {host.estado_verificacion}")
                
                # Verificar si se creó registro en CedulaChilena
                cedula_count = CedulaChilena.objects.filter(user=user).count()
                print(f"   Registros cédula en BD: {cedula_count}")
                
                if data.get('details'):
                    details = data['details']
                    print("   DETALLES EXTRAÍDOS:")
                    print(f"   - Nombres: {details.get('nombres')}")
                    print(f"   - Apellidos: {details.get('apellidos')}")
                    print(f"   - RUT: {details.get('rut')}")
                    print(f"   - Formato: {details.get('formato')}")
                    print(f"   - Estado: {details.get('estado')}")
                    print(f"   - Días vencimiento: {details.get('dias_vencimiento')}")
                
                return True
            else:
                print(f"❌ VALIDACIÓN FALLÓ: {data.get('message')}")
                return False
        else:
            print(f"❌ Error HTTP: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error en prueba: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_ocr_requirements():
    """Verificar que los requisitos OCR estén instalados"""
    print("=== VERIFICACIÓN DE REQUISITOS OCR ===")
    
    try:
        import cv2
        print(f"✅ OpenCV instalado: {cv2.__version__}")
    except ImportError:
        print("❌ OpenCV no instalado")
        return False
    
    try:
        import pytesseract
        print("✅ pytesseract instalado")
        
        # Verificar Tesseract
        version = pytesseract.get_tesseract_version()
        print(f"✅ Tesseract version: {version}")
    except Exception as e:
        print(f"❌ Error con Tesseract: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("🚀 INICIANDO PRUEBAS DE INTEGRACIÓN OCR")
    print("=" * 50)
    
    # Verificar requisitos
    if not check_ocr_requirements():
        print("❌ Requisitos no cumplidos")
        exit(1)
    
    # Probar validación
    success = test_host_ocr_validation()
    
    print("=" * 50)
    print(f"🏁 RESULTADO FINAL: {'ÉXITO' if success else 'ERROR'}")
