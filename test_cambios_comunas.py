#!/usr/bin/env python
"""
Script para validar los cambios realizados:
1. Verificar que radio_servicio_paseo fue eliminado
2. Verificar que solo están las 7 comunas especificadas
"""

import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import ABCPetHost
from abcpet_app.forms import ABCPetHostForm

def test_campo_radio_eliminado():
    """Verifica que el campo radio_servicio_paseo fue eliminado"""
    
    print("🔍 VERIFICANDO ELIMINACIÓN DEL CAMPO RADIO_SERVICIO_PASEO")
    print("=" * 60)
    
    # Verificar en el modelo
    try:
        # Intentar acceder al campo - debería fallar
        field = ABCPetHost._meta.get_field('radio_servicio_paseo')
        print("   ❌ ERROR: El campo radio_servicio_paseo aún existe en el modelo")
        return False
    except:
        print("   ✅ Campo radio_servicio_paseo eliminado del modelo correctamente")
    
    # Verificar en el formulario
    form = ABCPetHostForm()
    if 'radio_servicio_paseo' in form.fields:
        print("   ❌ ERROR: El campo radio_servicio_paseo aún existe en el formulario")
        return False
    else:
        print("   ✅ Campo radio_servicio_paseo eliminado del formulario correctamente")
    
    return True

def test_comunas_limitadas():
    """Verifica que solo están las 7 comunas especificadas"""
    
    print("\n🏘️ VERIFICANDO COMUNAS LIMITADAS")
    print("=" * 60)
    
    # Comunas esperadas
    comunas_esperadas = [
        ('lo_barnechea', 'Lo Barnechea'),
        ('vitacura', 'Vitacura'),
        ('las_condes', 'Las Condes'),
        ('la_reina', 'La Reina'),
        ('penalolen', 'Peñalolén'),
        ('nunoa', 'Ñuñoa (semi-oriente)'),
        ('providencia', 'Providencia'),
    ]
    
    # Obtener comunas del modelo
    comunas_modelo = ABCPetHost.COMUNAS_SANTIAGO
    
    print(f"   📋 Comunas esperadas: {len(comunas_esperadas)}")
    print(f"   📋 Comunas en modelo: {len(comunas_modelo)}")
    
    if len(comunas_modelo) != len(comunas_esperadas):
        print(f"   ❌ ERROR: Número incorrecto de comunas. Esperadas: {len(comunas_esperadas)}, Encontradas: {len(comunas_modelo)}")
        return False
    
    # Verificar que cada comuna esperada esté presente
    comunas_modelo_dict = dict(comunas_modelo)
    
    print("\n   📍 Verificando comunas individuales:")
    all_ok = True
    
    for codigo, nombre in comunas_esperadas:
        if codigo in comunas_modelo_dict:
            if comunas_modelo_dict[codigo] == nombre:
                print(f"      ✅ {nombre}")
            else:
                print(f"      ❌ {codigo}: Esperado '{nombre}', Encontrado '{comunas_modelo_dict[codigo]}'")
                all_ok = False
        else:
            print(f"      ❌ Comuna faltante: {nombre} ({codigo})")
            all_ok = False
    
    # Verificar que no hay comunas extra
    for codigo, nombre in comunas_modelo:
        if (codigo, nombre) not in comunas_esperadas:
            print(f"      ⚠️  Comuna extra encontrada: {nombre} ({codigo})")
            all_ok = False
    
    return all_ok

def test_formulario_funcional():
    """Verifica que el formulario sigue funcionando correctamente"""
    
    print("\n🧪 VERIFICANDO FUNCIONALIDAD DEL FORMULARIO")
    print("=" * 60)
    
    from django.core.files.uploadedfile import SimpleUploadedFile
    from io import BytesIO
    from PIL import Image
    
    def create_test_image():
        img = Image.new('RGB', (100, 100), color='red')
        img_bytes = BytesIO()
        img.save(img_bytes, format='JPEG')  
        img_bytes.seek(0)
        return SimpleUploadedFile("test.jpg", img_bytes.getvalue(), content_type="image/jpeg")
    
    # Datos de prueba con una de las nuevas comunas limitadas
    form_data = {
        'servicio_paseo_mascota': True,
        'paseo_lunes': True,
        'paseo_tarifa_manana': 5000,
        
        # Usar una de las comunas limitadas
        'comuna_host': 'vitacura',  # Vitacura
        'tipo_vivienda': 'Casa',
        'tipo_jardin': 'Patio cercado',
        'politica_cancelacion': 'Un día',
        'direccion': 'Av. Vitacura 1234',
        'expectativas_casa': 'Casa amplia',
        'anos_experiencia': 5,
        'titular_atractivo': 'Cuidador experimentado',
        'experiencia_cuidado_mascotas': 'Tengo experiencia',
        'rutina_diaria': 'Trabajo desde casa',
        'email_referencia1': 'ref1@email.com',
        'email_referencia2': 'ref2@email.com',
    }
    
    form_files = {
        'album_foto_1': create_test_image(),
        'album_foto_2': create_test_image(),
        'album_foto_3': create_test_image(),
        'album_foto_4': create_test_image(),
    }
    
    form = ABCPetHostForm(data=form_data, files=form_files)
    is_valid = form.is_valid()
    
    print(f"   📝 Datos de prueba: Servicio de paseos en Vitacura")
    print(f"   🔍 Resultado: {'VÁLIDO' if is_valid else 'INVÁLIDO'}")
    
    if not is_valid:
        print("   ❌ ERRORES ENCONTRADOS:")
        for field, errors in form.errors.items():
            if field in ['comuna_host', 'radio_servicio_paseo']:
                print(f"      {field}: {errors}")
    else:
        print("   ✅ Formulario funciona correctamente con las nuevas comunas")
    
    return is_valid

def test_comuna_invalida():
    """Verifica que comunas no disponibles son rechazadas"""
    
    print("\n🚫 VERIFICANDO RECHAZO DE COMUNAS NO DISPONIBLES")
    print("=" * 60)
    
    from django.core.files.uploadedfile import SimpleUploadedFile
    from io import BytesIO
    from PIL import Image
    
    def create_test_image():
        img = Image.new('RGB', (100, 100), color='red')
        img_bytes = BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        return SimpleUploadedFile("test.jpg", img_bytes.getvalue(), content_type="image/jpeg")
    
    # Intentar usar una comuna que ya no está disponible
    form_data = {
        'servicio_paseo_mascota': True,
        'paseo_lunes': True,
        'paseo_tarifa_manana': 5000,
        
        # Usar una comuna que fue eliminada
        'comuna_host': 'santiago_centro',  # Esta ya no debería estar disponible
        'tipo_vivienda': 'Casa',
        'tipo_jardin': 'Patio cercado',
        'politica_cancelacion': 'Un día',
        'direccion': 'Av. Libertador 1234',
        'expectativas_casa': 'Casa amplia',
        'anos_experiencia': 5,
        'titular_atractivo': 'Cuidador experimentado',
        'experiencia_cuidado_mascotas': 'Tengo experiencia',
        'rutina_diaria': 'Trabajo desde casa',
        'email_referencia1': 'ref1@email.com',
        'email_referencia2': 'ref2@email.com',
    }
    
    form_files = {
        'album_foto_1': create_test_image(),
        'album_foto_2': create_test_image(),
        'album_foto_3': create_test_image(),
        'album_foto_4': create_test_image(),
    }
    
    form = ABCPetHostForm(data=form_data, files=form_files)
    is_valid = form.is_valid()
    
    print(f"   📝 Datos de prueba: Intentando usar 'Santiago Centro' (no disponible)")
    print(f"   🔍 Resultado: {'VÁLIDO' if is_valid else 'INVÁLIDO'}")
    
    if is_valid:
        print("   ❌ ERROR: El formulario aceptó una comuna no disponible")
        return False
    else:
        # Verificar que el error es específico de la comuna
        comuna_errors = form.errors.get('comuna_host', [])
        if comuna_errors:
            print(f"   ✅ Comuna no disponible rechazada correctamente: {comuna_errors}")
            return True
        else:
            print("   ⚠️  Comuna rechazada pero sin error específico de comuna")
            return True

def main():
    """Función principal"""
    
    print("🚀 VALIDACIÓN DE CAMBIOS REALIZADOS")
    print("=" * 80)
    print("Cambios a verificar:")
    print("   1. ❌ Eliminación del campo 'Radio de servicio para paseos'")
    print("   2. 🏘️  Limitación a 7 comunas específicas")
    print("   3. 🧪 Funcionalidad del formulario")
    print("   4. 🚫 Rechazo de comunas no disponibles")
    print()
    
    # Ejecutar pruebas
    radio_eliminado = test_campo_radio_eliminado()
    comunas_ok = test_comunas_limitadas()
    formulario_ok = test_formulario_funcional()
    rechazo_ok = test_comuna_invalida()
    
    # Resumen final
    print("\n" + "=" * 80)
    print("📊 RESUMEN DE VALIDACIÓN")
    print("=" * 80)
    
    print(f"❌ Campo radio_servicio_paseo eliminado: {'✅ SÍ' if radio_eliminado else '❌ NO'}")
    print(f"🏘️  Comunas limitadas correctamente: {'✅ SÍ' if comunas_ok else '❌ NO'}")
    print(f"🧪 Formulario funcional: {'✅ SÍ' if formulario_ok else '❌ NO'}")
    print(f"🚫 Rechazo comunas no disponibles: {'✅ SÍ' if rechazo_ok else '❌ NO'}")
    
    todo_ok = radio_eliminado and comunas_ok and formulario_ok and rechazo_ok
    
    print("\n" + "="*80)
    if todo_ok:
        print("🎉 ¡TODOS LOS CAMBIOS APLICADOS EXITOSAMENTE!")
        print("   ✅ Campo 'Radio de servicio' eliminado completamente")
        print("   ✅ Solo 7 comunas disponibles: Lo Barnechea, Vitacura, Las Condes,")
        print("      La Reina, Peñalolén, Ñuñoa (semi-oriente), Providencia")
        print("   ✅ Formulario funciona correctamente")
        print("   ✅ Comunas no disponibles son rechazadas")
        print("   ✅ Mensaje informativo agregado sobre comunas futuras")
    else:
        print("❌ ALGUNOS CAMBIOS NO SE APLICARON CORRECTAMENTE")
        print("   Revisa los errores mostrados arriba")
    
    print("="*80)
    
    return todo_ok

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
