#!/usr/bin/env python3
"""
Script de validación para probar los cambios en la reorganización de información de vivienda
para ABCPet host registration.

Este script verifica:
1. Los campos de recargo fueron eliminados del modelo
2. Los campos de información de vivienda aún existen
3. El formulario ya no incluye los campos de recargo
4. La página se carga correctamente
"""

import os
import sys
import django
from django.test import TestCase, Client
from django.contrib.auth import get_user_model

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import ABCPetHost
from abcpet_app.forms import ABCPetHostForm

def test_modelo_cambios():
    """Verifica que los campos de recargo fueron eliminados del modelo"""
    print("🔍 VALIDANDO CAMBIOS EN EL MODELO...")
    
    # Obtener todos los campos del modelo ABCPetHost
    campos_modelo = [field.name for field in ABCPetHost._meta.get_fields()]
    
    # Verificar que los campos de recargo fueron eliminados
    campos_eliminados = ['hotel_recargo_nocturno', 'hotel_recargo_fin_semana']
    for campo in campos_eliminados:
        if campo in campos_modelo:
            print(f"❌ ERROR: El campo '{campo}' todavía existe en el modelo")
            return False
        else:
            print(f"✅ Campo '{campo}' eliminado correctamente del modelo")
    
    # Verificar que los campos de vivienda aún existen
    campos_vivienda = [
        'tipo_vivienda', 'tipo_jardin', 'expectativas_casa',
        'patio_cercado', 'tamano_patio', 'altura_cerco',
        'piso_departamento', 'balcon_disponible', 'balcon_con_malla', 'ascensor_disponible',
        'terreno_tamano', 'areas_verdes', 'acceso_vehicular',
        'album_foto_1', 'album_foto_2', 'album_foto_3', 'album_foto_4'
    ]
    
    for campo in campos_vivienda:
        if campo in campos_modelo:
            print(f"✅ Campo de vivienda '{campo}' presente en el modelo")
        else:
            print(f"❌ ERROR: Campo de vivienda '{campo}' no encontrado en el modelo")
            return False
    
    return True

def test_formulario_cambios():
    """Verifica que el formulario no incluye los campos de recargo"""
    print("\n🔍 VALIDANDO CAMBIOS EN EL FORMULARIO...")
    
    try:
        form = ABCPetHostForm()
        
        # Verificar que los widgets de recargo fueron eliminados
        widgets_eliminados = ['hotel_recargo_nocturno', 'hotel_recargo_fin_semana']
        
        for widget in widgets_eliminados:
            if widget in form.fields:
                print(f"❌ ERROR: El widget '{widget}' todavía existe en el formulario")
                return False
            else:
                print(f"✅ Widget '{widget}' eliminado correctamente del formulario")
        
        # Verificar que los campos de vivienda aún están presentes
        campos_vivienda_form = [
            'tipo_vivienda', 'tipo_jardin', 'expectativas_casa',
            'album_foto_1', 'album_foto_2', 'album_foto_3', 'album_foto_4'
        ]
        
        for campo in campos_vivienda_form:
            if campo in form.fields:
                print(f"✅ Campo de vivienda '{campo}' presente en el formulario")
            else:
                print(f"❌ ERROR: Campo de vivienda '{campo}' no encontrado en el formulario")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ ERROR al crear el formulario: {e}")
        return False

def test_pagina_carga():
    """Verifica que la página de registro host se carga correctamente"""
    print("\n🔍 VALIDANDO CARGA DE LA PÁGINA...")
    
    try:
        from django.test import Client
        from django.contrib.auth import get_user_model
        
        User = get_user_model()
        
        # Crear cliente de prueba
        client = Client()
        
        # Crear usuario de prueba
        test_user = User.objects.create_user(
            username='test_host_vivienda',
            email='test_host_vivienda@test.com',
            password='testpass123'
        )
        
        # Hacer login
        client.login(username='test_host_vivienda', password='testpass123')
        
        # Acceder a la página de registro host
        response = client.get('/register_host/')
        
        if response.status_code == 200:
            print("✅ Página de registro host carga correctamente")
            
            # Verificar que no aparecen los campos de recargo en el HTML
            content = response.content.decode('utf-8')
            
            if 'hotel_recargo_nocturno' in content:
                print("❌ ERROR: 'hotel_recargo_nocturno' todavía aparece en el HTML")
                return False
            else:
                print("✅ 'hotel_recargo_nocturno' eliminado del HTML")
            
            if 'hotel_recargo_fin_semana' in content:
                print("❌ ERROR: 'hotel_recargo_fin_semana' todavía aparece en el HTML")
                return False
            else:
                print("✅ 'hotel_recargo_fin_semana' eliminado del HTML")
            
            # Verificar que los campos de vivienda aparecen en el toggle de hotel
            if 'tipo_vivienda' in content and 'housing-specific-questions-hotel' in content:
                print("✅ Información de vivienda movida al toggle de hotel correctamente")
            else:
                print("❌ ERROR: Información de vivienda no encontrada en el toggle de hotel")
                return False
            
            return True
        else:
            print(f"❌ ERROR: La página devolvió código {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ ERROR al cargar la página: {e}")
        return False
    finally:
        # Limpiar usuario de prueba
        try:
            test_user.delete()
        except:
            pass

def main():
    """Función principal que ejecuta todas las validaciones"""
    print("=" * 60)
    print("🚀 VALIDACIÓN DE CAMBIOS EN INFORMACIÓN DE VIVIENDA")
    print("=" * 60)
    
    # Ejecutar todas las pruebas
    pruebas = [
        ("Modelo ABCPetHost", test_modelo_cambios),
        ("Formulario ABCPetHostForm", test_formulario_cambios),
        ("Página de registro host", test_pagina_carga),
    ]
    
    resultados = []
    
    for nombre, test_func in pruebas:
        try:
            resultado = test_func()
            resultados.append((nombre, resultado))
        except Exception as e:
            print(f"❌ ERROR CRÍTICO en {nombre}: {e}")
            resultados.append((nombre, False))
    
    # Resumen de resultados
    print("\n" + "=" * 60)
    print("📊 RESUMEN DE VALIDACIONES")
    print("=" * 60)
    
    exitosas = 0
    for nombre, resultado in resultados:
        if resultado:
            print(f"✅ {nombre}: EXITOSA")
            exitosas += 1
        else:
            print(f"❌ {nombre}: FALLÓ")
    
    print(f"\n🎯 RESULTADO FINAL: {exitosas}/{len(resultados)} pruebas exitosas")
    
    if exitosas == len(resultados):
        print("\n🎉 ¡TODOS LOS CAMBIOS IMPLEMENTADOS CORRECTAMENTE!")
        print("✨ La información de vivienda ahora está dentro del toggle de 'Hotel en casa'")
        print("✨ Los campos de recargo fueron eliminados exitosamente")
        print("✨ El formulario y la página funcionan correctamente")
        return True
    else:
        print(f"\n⚠️  HAY {len(resultados) - exitosas} PROBLEMAS QUE REQUIEREN ATENCIÓN")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
