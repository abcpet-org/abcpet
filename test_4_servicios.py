#!/usr/bin/env python
"""
Script completo para validar los 4 servicios del formulario de registro de host ABCPet:
1. Hotel en casa (recibir mascotas)
2. Cuidado en casa de la mascota 
3. Paseo de mascotas
4. Guardería diaria
"""

import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.forms import ABCPetHostForm
from django.core.files.uploadedfile import SimpleUploadedFile
from io import BytesIO
from PIL import Image

def create_test_image():
    """Crea una imagen de prueba para los campos obligatorios"""
    img = Image.new('RGB', (100, 100), color='red')
    img_bytes = BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    return SimpleUploadedFile("test.jpg", img_bytes.getvalue(), content_type="image/jpeg")

def get_base_form_data():
    """Datos base comunes para todos los servicios"""
    return {
        'tipo_vivienda': 'Casa',
        'tipo_jardin': 'Patio cercado',
        'politica_cancelacion': 'Un día',
        'comuna_host': 'las_condes',
        'direccion': 'Av. Las Condes 1234',
        'expectativas_casa': 'Casa amplia con patio seguro para mascotas',
        'anos_experiencia': 5,
        'titular_atractivo': 'Cuidador experimentado y responsable',
        'experiencia_cuidado_mascotas': 'Tengo más de 5 años de experiencia cuidando mascotas.',
        'rutina_diaria': 'Trabajo desde casa, disponible tiempo completo.',
        'email_referencia1': 'referencia1@email.com',
        'email_referencia2': 'referencia2@email.com',
    }

def get_base_form_files():
    """Archivos base obligatorios"""
    return {
        'album_foto_1': create_test_image(),
        'album_foto_2': create_test_image(), 
        'album_foto_3': create_test_image(),
        'album_foto_4': create_test_image(),
    }

def test_servicio_hotel():
    """Prueba el servicio de Hotel en casa"""
    
    print("🏠 SERVICIO 1: HOTEL EN CASA (Recibir mascotas)")
    print("=" * 60)
    
    # Datos específicos para hotel
    form_data = get_base_form_data()
    form_data.update({
        'servicio_hotel': True,
        
        # Días disponibles para hotel
        'hotel_lunes': True,
        'hotel_martes': True,
        'hotel_miercoles': True,
        'hotel_jueves': True,
        'hotel_viernes': True,
        
        # Precios por día
        'hotel_precio_lunes': 25000,
        'hotel_precio_martes': 25000,
        'hotel_precio_miercoles': 25000,
        'hotel_precio_jueves': 25000,
        'hotel_precio_viernes': 30000,
        
        # Recargos
        'hotel_recargo_nocturno': 15,
        'hotel_recargo_fin_semana': 25,
    })
    
    form = ABCPetHostForm(data=form_data, files=get_base_form_files())
    is_valid = form.is_valid()
    
    print(f"   ✅ Servicio activado: Hotel en casa")
    print(f"   ✅ Días disponibles: Lunes a Viernes")
    print(f"   ✅ Precios: L-J $25,000, V $30,000")
    print(f"   ✅ Recargo nocturno: 15%")
    print(f"   ✅ Recargo fin de semana: 25%")
    print(f"   🔍 Resultado: {'VÁLIDO' if is_valid else 'INVÁLIDO'}")
    
    if not is_valid:
        hotel_errors = []
        for field, errors in form.errors.items():
            if 'hotel' in field:
                hotel_errors.append(f"{field}: {errors}")
        if hotel_errors:
            print(f"   ❌ Errores de hotel: {hotel_errors}")
        for error in form.non_field_errors():
            if 'hotel' in str(error).lower():
                print(f"   ❌ Error general de hotel: {error}")
    
    return is_valid

def test_servicio_paseo():
    """Prueba el servicio de Paseo de mascotas"""
    
    print("\n🚶‍♂️ SERVICIO 2: PASEO DE MASCOTAS")
    print("=" * 60)
    
    form_data = get_base_form_data()
    form_data.update({
        'servicio_paseo_mascota': True,
        
        # Días disponibles para paseos
        'paseo_lunes': True,
        'paseo_martes': True,
        'paseo_miercoles': True,
        'paseo_jueves': True,
        'paseo_viernes': True,
        'paseo_sabado': True,
        
        # Tarifas por horario
        'paseo_tarifa_manana': 5000,
        'paseo_tarifa_tarde': 5000,
        'paseo_tarifa_noche': 7000,
        
        # Radio de servicio
        'radio_servicio_paseo': 5,
    })
    
    form = ABCPetHostForm(data=form_data, files=get_base_form_files())
    is_valid = form.is_valid()
    
    print(f"   ✅ Servicio activado: Paseo de mascotas")
    print(f"   ✅ Días disponibles: Lunes a Sábado")
    print(f"   ✅ Tarifas: Mañana $5,000, Tarde $5,000, Noche $7,000")
    print(f"   ✅ Radio de servicio: 5 km")
    print(f"   🔍 Resultado: {'VÁLIDO' if is_valid else 'INVÁLIDO'}")
    
    if not is_valid:
        paseo_errors = []
        for field, errors in form.errors.items():
            if 'paseo' in field:
                paseo_errors.append(f"{field}: {errors}")
        if paseo_errors:
            print(f"   ❌ Errores de paseo: {paseo_errors}")
        for error in form.non_field_errors():
            if 'paseo' in str(error).lower():
                print(f"   ❌ Error general de paseo: {error}")
    
    return is_valid

def test_servicio_en_casa():
    """Prueba el servicio de Cuidado en casa de la mascota"""
    
    print("\n🏡 SERVICIO 3: CUIDADO EN CASA DE LA MASCOTA")
    print("=" * 60)
    
    form_data = get_base_form_data()
    form_data.update({
        'servicio_en_casa_mascota': True,
        
        # Días disponibles para cuidado en casa
        'casa_lunes': True,
        'casa_martes': True,
        'casa_miercoles': True,
        'casa_jueves': True,
        'casa_viernes': True,
        'casa_sabado': True,
        'casa_domingo': True,
        
        # Tarifas por tipo de servicio
        'casa_tarifa_visita_corta': 8000,      # 30-60 min
        'casa_tarifa_bloque_tiempo': 15000,    # 2-3 horas
        'casa_tarifa_noche_completa': 30000,   # 8-12 horas
    })
    
    form = ABCPetHostForm(data=form_data, files=get_base_form_files())
    is_valid = form.is_valid()
    
    print(f"   ✅ Servicio activado: Cuidado en casa de la mascota")
    print(f"   ✅ Días disponibles: Lunes a Domingo")
    print(f"   ✅ Visita corta (30-60 min): $8,000")
    print(f"   ✅ Bloque tiempo (2-3 horas): $15,000")
    print(f"   ✅ Noche completa (8-12 horas): $30,000")
    print(f"   🔍 Resultado: {'VÁLIDO' if is_valid else 'INVÁLIDO'}")
    
    if not is_valid:
        casa_errors = []
        for field, errors in form.errors.items():
            if 'casa' in field:
                casa_errors.append(f"{field}: {errors}")
        if casa_errors:
            print(f"   ❌ Errores de casa: {casa_errors}")
        for error in form.non_field_errors():
            if 'casa' in str(error).lower():
                print(f"   ❌ Error general de casa: {error}")
    
    return is_valid

def test_servicio_guarderia():
    """Prueba el servicio de Guardería diaria"""
    
    print("\n🏫 SERVICIO 4: GUARDERÍA DIARIA")
    print("=" * 60)
    
    form_data = get_base_form_data()
    form_data.update({
        'servicio_guarderia': True,
        
        # Días disponibles para guardería (solo lunes a viernes)
        'guarderia_lunes': True,
        'guarderia_martes': True,
        'guarderia_miercoles': True,
        'guarderia_jueves': True,
        'guarderia_viernes': True,
        
        # Tarifas por tipo de jornada
        'guarderia_dia_completo': 25000,   # 8-10 horas
        'guarderia_medio_dia': 15000,      # 4-5 horas
    })
    
    form = ABCPetHostForm(data=form_data, files=get_base_form_files())
    is_valid = form.is_valid()
    
    print(f"   ✅ Servicio activado: Guardería diaria")
    print(f"   ✅ Días disponibles: Lunes a Viernes")
    print(f"   ✅ Día completo (8-10 horas): $25,000")
    print(f"   ✅ Medio día (4-5 horas): $15,000")
    print(f"   🔍 Resultado: {'VÁLIDO' if is_valid else 'INVÁLIDO'}")
    
    if not is_valid:
        guarderia_errors = []
        for field, errors in form.errors.items():
            if 'guarderia' in field:
                guarderia_errors.append(f"{field}: {errors}")
        if guarderia_errors:
            print(f"   ❌ Errores de guardería: {guarderia_errors}")
        for error in form.non_field_errors():
            if 'guarderia' in str(error).lower():
                print(f"   ❌ Error general de guardería: {error}")
    
    return is_valid

def test_todos_los_servicios():
    """Prueba todos los servicios activados simultáneamente"""
    
    print("\n🌟 PRUEBA COMBINADA: TODOS LOS SERVICIOS ACTIVADOS")
    print("=" * 60)
    
    form_data = get_base_form_data()
    form_data.update({
        # Activar todos los servicios
        'servicio_hotel': True,
        'servicio_paseo_mascota': True,
        'servicio_en_casa_mascota': True,
        'servicio_guarderia': True,
        
        # Hotel
        'hotel_lunes': True,
        'hotel_precio_lunes': 25000,
        'hotel_recargo_nocturno': 15,
        'hotel_recargo_fin_semana': 25,
        
        # Paseos
        'paseo_lunes': True,
        'paseo_tarifa_manana': 5000,
        'radio_servicio_paseo': 5,
        
        # En casa
        'casa_lunes': True,
        'casa_tarifa_visita_corta': 8000,
        
        # Guardería
        'guarderia_lunes': True,
        'guarderia_dia_completo': 25000,
    })
    
    form = ABCPetHostForm(data=form_data, files=get_base_form_files())
    is_valid = form.is_valid()
    
    print(f"   ✅ Hotel: Activado con precios")
    print(f"   ✅ Paseos: Activado con tarifas")
    print(f"   ✅ En casa: Activado con servicios")
    print(f"   ✅ Guardería: Activado con jornadas")
    print(f"   🔍 Resultado: {'VÁLIDO' if is_valid else 'INVÁLIDO'}")
    
    if not is_valid:
        print(f"   ❌ Errores encontrados:")
        for field, errors in form.errors.items():
            if any(servicio in field for servicio in ['hotel', 'paseo', 'casa', 'guarderia']):
                print(f"      {field}: {errors}")
        for error in form.non_field_errors():
            print(f"      Error general: {error}")
    
    return is_valid

def test_casos_error():
    """Prueba casos que deberían fallar"""
    
    print("\n🚨 PRUEBAS DE CASOS QUE DEBEN FALLAR")
    print("=" * 60)
    
    casos_error = [
        {
            'name': 'Hotel sin precios',
            'data': {
                **get_base_form_data(),
                'servicio_hotel': True,
                'hotel_lunes': True,
                # Sin precios - debe fallar
            }
        },
        {
            'name': 'Paseo sin tarifas',
            'data': {
                **get_base_form_data(),
                'servicio_paseo_mascota': True,
                'paseo_lunes': True,
                # Sin tarifas - debe fallar
            }
        },
        {
            'name': 'Casa sin servicios',
            'data': {
                **get_base_form_data(),
                'servicio_en_casa_mascota': True,
                'casa_lunes': True,
                # Sin tarifas - debe fallar
            }
        },
        {
            'name': 'Guardería sin jornadas',
            'data': {
                **get_base_form_data(),
                'servicio_guarderia': True,
                'guarderia_lunes': True,
                # Sin tarifas - debe fallar
            }
        },
        {
            'name': 'Paseo con tarifa muy baja',
            'data': {
                **get_base_form_data(),
                'servicio_paseo_mascota': True,
                'paseo_lunes': True,
                'paseo_tarifa_manana': 3000,  # Muy baja - debe fallar
            }
        },
        {
            'name': 'Hotel con precio muy alto',
            'data': {
                **get_base_form_data(),
                'servicio_hotel': True,
                'hotel_lunes': True,
                'hotel_precio_lunes': 60000,  # Muy alto - debe fallar
            }
        }
    ]
    
    resultados = []
    
    for caso in casos_error:
        print(f"\n   📋 Probando: {caso['name']}")
        form = ABCPetHostForm(data=caso['data'], files=get_base_form_files())
        is_valid = form.is_valid()
        
        if not is_valid:
            print(f"      ✅ CORRECTO - Falló como esperado")
            # Mostrar el error específico
            if form.non_field_errors():
                for error in form.non_field_errors():
                    print(f"         Error: {error}")
            resultados.append(True)
        else:
            print(f"      ❌ INCORRECTO - Debería haber fallado")
            resultados.append(False)
    
    return resultados

def main():
    """Función principal"""
    
    print("🚀 VALIDACIÓN COMPLETA DE LOS 4 SERVICIOS DE ABCPet HOST")
    print("=" * 80)
    print("Servicios a validar:")
    print("   1. 🏠 Hotel en casa (recibir mascotas)")
    print("   2. 🚶‍♂️ Paseo de mascotas") 
    print("   3. 🏡 Cuidado en casa de la mascota")
    print("   4. 🏫 Guardería diaria")
    print()
    
    # Pruebas individuales
    hotel_ok = test_servicio_hotel()
    paseo_ok = test_servicio_paseo()  
    casa_ok = test_servicio_en_casa()
    guarderia_ok = test_servicio_guarderia()
    
    # Prueba combinada
    todos_ok = test_todos_los_servicios()
    
    # Pruebas de error
    casos_error_ok = test_casos_error()
    
    # Resumen final
    print("\n" + "=" * 80)
    print("📊 RESUMEN FINAL DE VALIDACIÓN")
    print("=" * 80)
    
    servicios_individuales = [hotel_ok, paseo_ok, casa_ok, guarderia_ok]
    servicios_pasaron = sum(servicios_individuales)
    
    print(f"🏠 Hotel en casa: {'✅ VÁLIDO' if hotel_ok else '❌ INVÁLIDO'}")
    print(f"🚶‍♂️ Paseo de mascotas: {'✅ VÁLIDO' if paseo_ok else '❌ INVÁLIDO'}")
    print(f"🏡 Cuidado en casa: {'✅ VÁLIDO' if casa_ok else '❌ INVÁLIDO'}")
    print(f"🏫 Guardería diaria: {'✅ VÁLIDO' if guarderia_ok else '❌ INVÁLIDO'}")
    print(f"🌟 Todos combinados: {'✅ VÁLIDO' if todos_ok else '❌ INVÁLIDO'}")
    
    casos_error_pasaron = sum(casos_error_ok)
    total_casos_error = len(casos_error_ok)
    print(f"🚨 Casos de error: {casos_error_pasaron}/{total_casos_error} fallaron correctamente")
    
    print(f"\n📈 ESTADÍSTICAS:")
    print(f"   Servicios individuales: {servicios_pasaron}/4 válidos")
    print(f"   Validación combinada: {'Sí' if todos_ok else 'No'}")
    print(f"   Detección de errores: {casos_error_pasaron}/{total_casos_error}")
    
    todo_correcto = (servicios_pasaron == 4 and todos_ok and casos_error_pasaron == total_casos_error)
    
    print("\n" + "="*80)
    if todo_correcto:
        print("🎉 ¡TODOS LOS SERVICIOS FUNCIONAN CORRECTAMENTE!")
        print("   ✅ Los 4 servicios validan individualmente")
        print("   ✅ La combinación de servicios funciona")
        print("   ✅ Los casos de error se detectan apropiadamente")
        print("   ✅ El formulario de registro está listo para producción")
    else:
        print("❌ SE ENCONTRARON PROBLEMAS EN LA VALIDACIÓN")
        print("   Revisa los errores mostrados arriba")
        if servicios_pasaron < 4:
            print(f"   - {4-servicios_pasaron} servicios individuales tienen problemas")
        if not todos_ok:
            print("   - La validación combinada falló")
        if casos_error_pasaron < total_casos_error:
            print(f"   - {total_casos_error-casos_error_pasaron} casos de error no se detectaron")
    
    print("="*80)
    
    return todo_correcto

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
