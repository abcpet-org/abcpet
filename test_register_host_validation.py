#!/usr/bin/env python
"""
Script para validar el formulario de registro de host ABCPet
Prueba específicamente el problema reportado con la validación de paseos de mascotas
"""

import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from abcpet_app.models import ABCPetHost, UserProfile
from abcpet_app.forms import ABCPetHostForm
from django.test import RequestFactory
from django.contrib.auth.models import AnonymousUser

User = get_user_model()

def test_form_validation():
    """Prueba la validación del formulario ABCPetHostForm"""
    
    print("🔍 INICIANDO VALIDACIÓN DEL FORMULARIO DE REGISTRO DE HOST")
    print("=" * 60)
    
    # Datos de prueba para servicio de paseos
    form_data = {
        # Servicios activados
        'servicio_paseo_mascota': True,
        
        # Días disponibles para paseos
        'paseo_lunes': True,
        'paseo_martes': True,
        'paseo_miercoles': True,
        
        # Tarifas de paseos (esto es lo que estaba fallando)
        'paseo_tarifa_manana': 5000,
        'paseo_tarifa_tarde': 5000,
        'paseo_tarifa_noche': 8000,
        
        # Radio de servicio
        'radio_servicio_paseo': 5,
        
        # Campos obligatorios básicos
        'tipo_vivienda': 'Casa',
        'tipo_jardin': 'Patio cercado',
        'politica_cancelacion': 'Un día',
        'comuna_host': 'las_condes',
        'direccion': 'Av. Las Condes 1234',
        'expectativas_casa': 'Casa amplia con patio para mascotas',
        'anos_experiencia': 5,
        'titular_atractivo': 'Amante de los animales',
        'experiencia_cuidado_mascotas': 'Tengo 5 años de experiencia',
        'rutina_diaria': 'Trabajo desde casa',
        'email_referencia1': 'referencia1@email.com',
        'email_referencia2': 'referencia2@email.com',
    }
    
    # Crear formulario con datos
    form = ABCPetHostForm(data=form_data)
    
    print("📝 DATOS DE PRUEBA:")
    print(f"   Servicio paseo activado: {form_data['servicio_paseo_mascota']}")
    print(f"   Días disponibles: Lunes, Martes, Miércoles")
    print(f"   Tarifa mañana: ${form_data['paseo_tarifa_manana']:,}")
    print(f"   Tarifa tarde: ${form_data['paseo_tarifa_tarde']:,}")
    print(f"   Tarifa noche: ${form_data['paseo_tarifa_noche']:,}")
    print(f"   Radio servicio: {form_data['radio_servicio_paseo']} km")
    print()
    
    # Validar formulario
    is_valid = form.is_valid()
    
    print("✅ RESULTADO DE VALIDACIÓN:")
    print(f"   Formulario válido: {is_valid}")
    
    if not is_valid:
        print("\n❌ ERRORES ENCONTRADOS:")
        for field, errors in form.errors.items():
            print(f"   {field}: {errors}")
        print("\n❌ ERRORES NO DE CAMPO:")
        for error in form.non_field_errors():
            print(f"   {error}")
    else:
        print("   ✅ No se encontraron errores de validación")
    
    return is_valid, form.errors

def test_edge_cases():
    """Prueba casos especiales que podrían fallar"""
    
    print("\n🔍 PROBANDO CASOS ESPECIALES")
    print("=" * 60)
    
    test_cases = [
        {
            'name': 'Sin tarifas de paseo',
            'data': {
                'servicio_paseo_mascota': True,
                'paseo_lunes': True,
                # Sin tarifas - debería fallar
                'tipo_vivienda': 'Casa',
                'tipo_jardin': 'Patio cercado',
                'politica_cancelacion': 'Un día',
                'comuna_host': 'las_condes',
                'direccion': 'Av. Las Condes 1234',
                'expectativas_casa': 'Casa amplia',
                'anos_experiencia': 5,
                'titular_atractivo': 'Amante de los animales',
                'experiencia_cuidado_mascotas': 'Tengo experiencia',
                'rutina_diaria': 'Trabajo desde casa',
                'email_referencia1': 'ref1@email.com',
                'email_referencia2': 'ref2@email.com',
            },
            'should_pass': False
        },
        {
            'name': 'Solo tarifa de mañana',
            'data': {
                'servicio_paseo_mascota': True,
                'paseo_lunes': True,
                'paseo_tarifa_manana': 6000,  # Solo una tarifa - debería pasar
                'tipo_vivienda': 'Casa',
                'tipo_jardin': 'Patio cercado',
                'politica_cancelacion': 'Un día',
                'comuna_host': 'las_condes',
                'direccion': 'Av. Las Condes 1234',
                'expectativas_casa': 'Casa amplia',
                'anos_experiencia': 5,
                'titular_atractivo': 'Amante de los animales',
                'experiencia_cuidado_mascotas': 'Tengo experiencia',
                'rutina_diaria': 'Trabajo desde casa',
                'email_referencia1': 'ref1@email.com',
                'email_referencia2': 'ref2@email.com',
            },
            'should_pass': True
        },
        {
            'name': 'Tarifa fuera de rango (muy baja)',
            'data': {
                'servicio_paseo_mascota': True,
                'paseo_lunes': True,
                'paseo_tarifa_manana': 3000,  # Muy baja - debería fallar
                'tipo_vivienda': 'Casa',
                'tipo_jardin': 'Patio cercado',
                'politica_cancelacion': 'Un día',
                'comuna_host': 'las_condes',
                'direccion': 'Av. Las Condes 1234',
                'expectativas_casa': 'Casa amplia',
                'anos_experiencia': 5,
                'titular_atractivo': 'Amante de los animales',
                'experiencia_cuidado_mascotas': 'Tengo experiencia',
                'rutina_diaria': 'Trabajo desde casa',
                'email_referencia1': 'ref1@email.com',
                'email_referencia2': 'ref2@email.com',
            },
            'should_pass': False
        },
        {
            'name': 'Tarifa fuera de rango (muy alta)',
            'data': {
                'servicio_paseo_mascota': True,
                'paseo_lunes': True,
                'paseo_tarifa_manana': 10000,  # Muy alta - debería fallar
                'tipo_vivienda': 'Casa',
                'tipo_jardin': 'Patio cercado',
                'politica_cancelacion': 'Un día',
                'comuna_host': 'las_condes',
                'direccion': 'Av. Las Condes 1234',
                'expectativas_casa': 'Casa amplia',
                'anos_experiencia': 5,
                'titular_atractivo': 'Amante de los animales',
                'experiencia_cuidado_mascotas': 'Tengo experiencia',
                'rutina_diaria': 'Trabajo desde casa',
                'email_referencia1': 'ref1@email.com',
                'email_referencia2': 'ref2@email.com',
            },
            'should_pass': False
        }
    ]
    
    results = []
    
    for test_case in test_cases:
        print(f"\n📋 Probando: {test_case['name']}")
        form = ABCPetHostForm(data=test_case['data'])
        is_valid = form.is_valid()
        
        if is_valid == test_case['should_pass']:
            print(f"   ✅ PASÓ - Esperado: {'válido' if test_case['should_pass'] else 'inválido'}, Obtenido: {'válido' if is_valid else 'inválido'}")
            results.append(True)
        else:
            print(f"   ❌ FALLÓ - Esperado: {'válido' if test_case['should_pass'] else 'inválido'}, Obtenido: {'válido' if is_valid else 'inválido'}")
            if form.errors:
                print(f"   Errores: {dict(form.errors)}")
            results.append(False)
    
    return results

def test_javascript_selectors():
    """Prueba que los selectores de JavaScript coincidan con los campos del formulario"""
    
    print("\n🔍 VALIDANDO SELECTORES DE JAVASCRIPT")
    print("=" * 60)
    
    # Crear una instancia del formulario para obtener los nombres de campos
    form = ABCPetHostForm()
    
    expected_fields = [
        'servicio_paseo_mascota',
        'paseo_tarifa_manana', 
        'paseo_tarifa_tarde',
        'paseo_tarifa_noche',
        'paseo_lunes',
        'paseo_martes',
        'paseo_miercoles',
        'paseo_jueves',
        'paseo_viernes',
        'paseo_sabado',
        'paseo_domingo',
        'radio_servicio_paseo'
    ]
    
    print("📋 CAMPOS ESPERADOS PARA PASEO DE MASCOTAS:")
    missing_fields = []
    
    for field_name in expected_fields:
        if field_name in form.fields:
            print(f"   ✅ {field_name} - EXISTS")
        else:
            print(f"   ❌ {field_name} - MISSING")
            missing_fields.append(field_name)
    
    if missing_fields:
        print(f"\n❌ CAMPOS FALTANTES: {missing_fields}")
        return False
    else:
        print(f"\n✅ TODOS LOS CAMPOS EXISTEN EN EL FORMULARIO")
        return True

def main():
    """Función principal del script de validación"""
    
    print("🚀 SCRIPT DE VALIDACIÓN - REGISTRO DE HOST ABCPet")
    print("=" * 80)
    
    # Prueba 1: Validación básica del formulario
    basic_valid, basic_errors = test_form_validation()
    
    # Prueba 2: Casos especiales
    edge_case_results = test_edge_cases()
    
    # Prueba 3: Selectores de JavaScript
    js_selectors_valid = test_javascript_selectors()
    
    # Resumen final
    print("\n" + "=" * 80)
    print("📊 RESUMEN DE RESULTADOS")
    print("=" * 80)
    
    print(f"✅ Validación básica: {'PASÓ' if basic_valid else 'FALLÓ'}")
    if not basic_valid:
        print(f"   Errores: {basic_errors}")
    
    passed_edge_cases = sum(edge_case_results)
    total_edge_cases = len(edge_case_results)
    print(f"✅ Casos especiales: {passed_edge_cases}/{total_edge_cases} pasaron")
    
    print(f"✅ Selectores JavaScript: {'VÁLIDOS' if js_selectors_valid else 'INVÁLIDOS'}")
    
    # Resultado final
    all_passed = basic_valid and all(edge_case_results) and js_selectors_valid
    
    print("\n" + "="*80)
    if all_passed:
        print("🎉 TODAS LAS VALIDACIONES PASARON - EL PROBLEMA ESTÁ RESUELTO")
        print("   El formulario de registro de host debería funcionar correctamente")
        print("   El servicio de 'Paseo de mascotas' ahora valida correctamente las tarifas")
    else:
        print("❌ ALGUNAS VALIDACIONES FALLARON - NECESITA CORRECCIÓN")
        print("   Revisa los errores mostrados arriba")
    
    print("="*80)
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
