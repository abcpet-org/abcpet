#!/usr/bin/env python
"""
Script de prueba para debuggear la validación OCR con Peter
"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import CustomUser
from abcpet_app.views import validate_chilean_id_document
from django.core.files.uploadedfile import SimpleUploadedFile

def test_peter_validation():
    print("=== DEBUG VALIDACIÓN OCR - PETER ===\n")
    
    # Obtener usuario Peter
    try:
        user = CustomUser.objects.get(email='prfulle@gmail.com')
        print(f"✅ Usuario: {user.first_name} {user.last_name}")
    except CustomUser.DoesNotExist:
        print("❌ Usuario prfulle@gmail.com no existe")
        return
    
    # Simular datos de documento que contiene "PETERRISIERI FULLE MUNOZ"
    # Vamos a probar la lógica directamente
    print("\n=== SIMULANDO VALIDACIÓN ===")
    
    # Simular extracted_data como si viniera del OCR
    extracted_data = {
        'nombres': 'PETERRISIERI',
        'apellidos': 'FULLE MUNOZ',
        'rut': '12345678-9',
        'sexo': 'M',
        'formato': 'nuevo'
    }
    
    print(f"📋 DATOS SIMULADOS:")
    print(f"   Nombres: '{extracted_data['nombres']}'")
    print(f"   Apellidos: '{extracted_data['apellidos']}'")
    print(f"   Usuario: '{user.first_name} {user.last_name}'")
    
    # Ejecutar la lógica de validación manualmente
    user_first_name = user.first_name
    user_last_name = user.last_name
    
    nombres_doc = extracted_data['nombres'].upper().strip()
    apellidos_doc = extracted_data['apellidos'].upper().strip()
    
    # Limpiar y normalizar nombres del usuario (eliminar acentos)
    import unicodedata
    
    def normalize_text(text):
        """Elimina acentos y normaliza texto"""
        return ''.join(c for c in unicodedata.normalize('NFD', text) 
                      if unicodedata.category(c) != 'Mn').upper().strip()
    
    user_first_normalized = normalize_text(user_first_name)
    user_last_normalized = normalize_text(user_last_name)
    nombres_doc_normalized = normalize_text(nombres_doc)
    apellidos_doc_normalized = normalize_text(apellidos_doc)
    
    print(f"\n🔍 VALIDACIÓN DE IDENTIDAD:")
    print(f"   Usuario registrado: {user_first_normalized} {user_last_normalized}")
    print(f"   Documento OCR: {nombres_doc_normalized} {apellidos_doc_normalized}")
    
    # Dividir nombres en palabras para comparación
    nombres_doc_words = set(nombres_doc_normalized.split())
    apellidos_doc_words = set(apellidos_doc_normalized.split())
    user_first_words = set(user_first_normalized.split())
    user_last_words = set(user_last_normalized.split())
    
    # Función para verificar si una palabra del usuario está CONTENIDA en alguna palabra del documento
    def contains_substring_match(user_words, doc_words):
        """Verifica si alguna palabra del usuario está contenida en alguna palabra del documento"""
        for user_word in user_words:
            for doc_word in doc_words:
                if len(user_word) >= 3:  # Solo palabras de 3+ caracteres para evitar falsos positivos
                    if user_word in doc_word or doc_word in user_word:
                        print(f"     ✓ Coincidencia encontrada: '{user_word}' <-> '{doc_word}'")
                        return True
        return False
    
    # Verificar coincidencias con substring matching
    print(f"   Verificando nombres usuario: {user_first_words}")
    print(f"   Verificando contra nombres doc: {nombres_doc_words}")
    nombres_match = contains_substring_match(user_first_words, nombres_doc_words)
    
    print(f"   Verificando apellidos usuario: {user_last_words}")  
    print(f"   Verificando contra apellidos doc: {apellidos_doc_words}")
    apellidos_match = contains_substring_match(user_last_words, apellidos_doc_words)
    
    # También verificar coincidencias cruzadas (nombres pueden estar en apellidos)
    print(f"   Verificando nombres usuario contra apellidos doc:")
    nombres_cross_match = contains_substring_match(user_first_words, apellidos_doc_words)
    
    print(f"   Verificando apellidos usuario contra nombres doc:")
    apellidos_cross_match = contains_substring_match(user_last_words, nombres_doc_words)
    
    # Lógica permisiva: al menos debe haber UNA coincidencia de nombre Y UNA de apellido
    # (puede ser directa o cruzada)
    has_name_match = nombres_match or apellidos_cross_match
    has_surname_match = apellidos_match or nombres_cross_match
    
    name_valid = has_name_match and has_surname_match
    
    print(f"\n📊 RESULTADO:")
    print(f"   Nombres coinciden: {nombres_match}")
    print(f"   Apellidos coinciden: {apellidos_match}") 
    print(f"   Coincidencias cruzadas nombres: {nombres_cross_match}")
    print(f"   Coincidencias cruzadas apellidos: {apellidos_cross_match}")
    print(f"   Tiene coincidencia nombre: {has_name_match}")
    print(f"   Tiene coincidencia apellido: {has_surname_match}")
    print(f"   VALIDACIÓN FINAL: {name_valid}")
    
    if name_valid:
        print("\n✅ APROBADO: La identidad coincide!")
    else:
        print("\n❌ RECHAZADO: La identidad no coincide")

if __name__ == "__main__":
    test_peter_validation()
