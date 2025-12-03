#!/usr/bin/env python3
"""
Script de prueba para la funcionalidad Hotel en Casa
Detecta errores en el formulario, validaciones y funcionalidad JavaScript
"""

import os
import sys
import django
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
import re
import json

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import ABCPetHost, CustomUser
from abcpet_app.forms import ABCPetHostForm

class HotelEnCasaTestSuite:
    """Suite de pruebas para Hotel en Casa"""
    
    def __init__(self):
        self.client = Client()
        self.errors = []
        self.warnings = []
        self.success_count = 0
        self.test_count = 0
        
    def log_error(self, test_name, error_msg):
        """Registra un error encontrado"""
        self.errors.append(f"❌ {test_name}: {error_msg}")
        
    def log_warning(self, test_name, warning_msg):
        """Registra una advertencia"""
        self.warnings.append(f"⚠️  {test_name}: {warning_msg}")
        
    def log_success(self, test_name):
        """Registra un test exitoso"""
        self.success_count += 1
        print(f"✅ {test_name}: PASSED")
        
    def run_test(self, test_name, test_func):
        """Ejecuta un test individual"""
        self.test_count += 1
        try:
            test_func()
            self.log_success(test_name)
        except Exception as e:
            self.log_error(test_name, str(e))
    
    def test_model_fields_exist(self):
        """Verifica que todos los campos del modelo existan"""
        required_fields = [
            'servicio_hotel',
            'hotel_lunes', 'hotel_martes', 'hotel_miercoles', 'hotel_jueves',
            'hotel_viernes', 'hotel_sabado', 'hotel_domingo',
            'hotel_precio_lunes', 'hotel_precio_martes', 'hotel_precio_miercoles',
            'hotel_precio_jueves', 'hotel_precio_viernes', 'hotel_precio_sabado',
            'hotel_precio_domingo',
            'maximo_mascotas_simultaneas', 'tiene_mascotas_propias',
            'paseos_incluidos', 'cantidad_paseos_incluidos', 'valor_paseo_adicional',
            'bano_cepillado_incluido', 'valor_bano_cepillado',
            'veterinaria_referencia', 'experiencia_emergencias'
        ]
        
        model_fields = [field.name for field in ABCPetHost._meta.get_fields()]
        
        for field in required_fields:
            if field not in model_fields:
                raise Exception(f"Campo '{field}' no existe en el modelo ABCPetHost")
    
    def test_form_widgets_exist(self):
        """Verifica que todos los widgets del formulario existan"""
        form = ABCPetHostForm()
        
        required_widgets = [
            'servicio_hotel',
            'hotel_lunes', 'hotel_martes', 'hotel_miercoles', 'hotel_jueves',
            'hotel_viernes', 'hotel_sabado', 'hotel_domingo',
            'hotel_precio_lunes', 'hotel_precio_martes', 'hotel_precio_miercoles',
            'hotel_precio_jueves', 'hotel_precio_viernes', 'hotel_precio_sabado',
            'hotel_precio_domingo',
            'maximo_mascotas_simultaneas', 'tiene_mascotas_propias',
            'paseos_incluidos', 'cantidad_paseos_incluidos', 'valor_paseo_adicional',
            'bano_cepillado_incluido', 'valor_bano_cepillado',
            'veterinaria_referencia', 'experiencia_emergencias'
        ]
        
        for widget_field in required_widgets:
            if widget_field not in form.fields:
                raise Exception(f"Campo '{widget_field}' no existe en el formulario")
    
    def test_price_field_placeholders(self):
        """Verifica que los campos de precio tengan formato chileno"""
        form = ABCPetHostForm()
        
        price_fields = [
            'hotel_precio_lunes', 'hotel_precio_martes', 'hotel_precio_miercoles',
            'hotel_precio_jueves', 'hotel_precio_viernes', 'hotel_precio_sabado',
            'hotel_precio_domingo'
        ]
        
        for field in price_fields:
            widget = form.fields[field].widget
            placeholder = widget.attrs.get('placeholder', '')
            if not placeholder.startswith('$'):
                raise Exception(f"Campo '{field}' no tiene formato chileno en placeholder: '{placeholder}'")
    
    def test_template_structure(self):
        """Verifica la estructura del template"""
        template_path = '/Users/peterfulle/Desktop/abcpet-master/abcpet_app/templates/dashboard/register_host.html'
        
        if not os.path.exists(template_path):
            raise Exception(f"Template no encontrado: {template_path}")
            
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Verificar que existan los IDs de precio dinámicos
        required_price_ids = [
            'precio-lunes', 'precio-martes', 'precio-miercoles',
            'precio-jueves', 'precio-viernes', 'precio-sabado', 'precio-domingo'
        ]
        
        for price_id in required_price_ids:
            if f'id="{price_id}"' not in content:
                raise Exception(f"ID '{price_id}' no encontrado en el template")
        
        # Verificar que los campos de precio estén ocultos inicialmente
        if 'style="display: none;"' not in content:
            self.log_warning("Template Structure", "Los campos de precio podrían no estar ocultos inicialmente")
    
    def test_javascript_functions(self):
        """Verifica que las funciones JavaScript necesarias existan"""
        template_path = '/Users/peterfulle/Desktop/abcpet-master/abcpet_app/templates/dashboard/register_host.html'
        
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        required_js_elements = [
            'toggleHotelPricing',
            'hotelDays',
            'addEventListener',
            'style.display',
            'style.opacity'
        ]
        
        for js_element in required_js_elements:
            if js_element not in content:
                raise Exception(f"Función/elemento JavaScript '{js_element}' no encontrado")
    
    def test_model_validation_ranges(self):
        """Verifica los rangos de validación del modelo"""
        # Crear un usuario de prueba
        try:
            user = CustomUser.objects.get(username='test_hotel_user')
        except CustomUser.DoesNotExist:
            user = CustomUser.objects.create_user(
                username='test_hotel_user',
                email='test@hotel.com',
                password='testpass123'
            )
        
        # Crear instancia de ABCPetHost para pruebas
        host = ABCPetHost(user=user)
        
        # Test valores válidos
        host.hotel_precio_lunes = 30000
        host.maximo_mascotas_simultaneas = 3
        host.cantidad_paseos_incluidos = 2
        host.valor_paseo_adicional = 5000
        host.valor_bano_cepillado = 10000
        
        try:
            host.full_clean()  # Esto ejecuta todas las validaciones
        except Exception as e:
            raise Exception(f"Validación falló con valores válidos: {str(e)}")
        
        # Test valores fuera de rango
        test_cases = [
            ('hotel_precio_lunes', 5000, "Precio muy bajo"),
            ('hotel_precio_lunes', 60000, "Precio muy alto"),
            ('maximo_mascotas_simultaneas', 0, "Mascotas mínimo 1"),
            ('maximo_mascotas_simultaneas', 15, "Mascotas máximo 10"),
        ]
        
        for field, invalid_value, description in test_cases:
            host_copy = ABCPetHost(user=user)
            setattr(host_copy, field, invalid_value)
            try:
                host_copy.full_clean()
                self.log_warning("Model Validation", f"Valor inválido aceptado: {field}={invalid_value} ({description})")
            except:
                pass  # Esperado - la validación debería fallar
    
    def test_css_styles_exist(self):
        """Verifica que los estilos CSS necesarios existan"""
        template_path = '/Users/peterfulle/Desktop/abcpet-master/abcpet_app/templates/dashboard/register_host.html'
        
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        required_css_classes = [
            '.pricing-input-group',
            '.pricing-grid',
            '.days-grid',
            '.config-section',
            'transition:'
        ]
        
        for css_class in required_css_classes:
            if css_class not in content:
                raise Exception(f"Clase/estilo CSS '{css_class}' no encontrado")
    
    def test_form_submission_simulation(self):
        """Simula el envío del formulario con datos válidos"""
        form_data = {
            'servicio_hotel': True,
            'hotel_lunes': True,
            'hotel_martes': True,
            'hotel_precio_lunes': 30000,
            'hotel_precio_martes': 30000,
            'maximo_mascotas_simultaneas': 3,
            'tiene_mascotas_propias': False,
            'paseos_incluidos': True,
            'cantidad_paseos_incluidos': 2,
            'bano_cepillado_incluido': False,
            'veterinaria_referencia': 'Veterinaria Central',
            'experiencia_emergencias': True,
        }
        
        form = ABCPetHostForm(data=form_data)
        if not form.is_valid():
            errors = dict(form.errors)
            raise Exception(f"Formulario inválido con datos correctos: {errors}")
    
    def run_all_tests(self):
        """Ejecuta todas las pruebas"""
        print("🧪 INICIANDO PRUEBAS DE HOTEL EN CASA")
        print("=" * 50)
        
        test_methods = [
            ("Model Fields Exist", self.test_model_fields_exist),
            ("Form Widgets Exist", self.test_form_widgets_exist),
            ("Price Field Placeholders", self.test_price_field_placeholders),
            ("Template Structure", self.test_template_structure),
            ("JavaScript Functions", self.test_javascript_functions),
            ("Model Validation Ranges", self.test_model_validation_ranges),
            ("CSS Styles Exist", self.test_css_styles_exist),
            ("Form Submission Simulation", self.test_form_submission_simulation),
        ]
        
        for test_name, test_method in test_methods:
            self.run_test(test_name, test_method)
        
        self.print_results()
    
    def print_results(self):
        """Imprime el resumen de resultados"""
        print("\n" + "=" * 50)
        print("📊 RESUMEN DE PRUEBAS")
        print("=" * 50)
        
        print(f"✅ Tests exitosos: {self.success_count}/{self.test_count}")
        print(f"❌ Errores encontrados: {len(self.errors)}")
        print(f"⚠️  Advertencias: {len(self.warnings)}")
        
        if self.errors:
            print("\n🚨 ERRORES ENCONTRADOS:")
            for error in self.errors:
                print(f"  {error}")
        
        if self.warnings:
            print("\n⚠️  ADVERTENCIAS:")
            for warning in self.warnings:
                print(f"  {warning}")
        
        if not self.errors and not self.warnings:
            print("\n🎉 ¡TODAS LAS PRUEBAS PASARON EXITOSAMENTE!")
        elif not self.errors:
            print("\n✅ No se encontraron errores críticos, solo advertencias.")
        else:
            print("\n🔧 Se requiere atención para corregir los errores encontrados.")

if __name__ == "__main__":
    test_suite = HotelEnCasaTestSuite()
    test_suite.run_all_tests()
