#!/usr/bin/env python3
"""
Script de verificación estática para Hotel en Casa
Detecta errores en archivos sin ejecutar Django
"""

import os
import re

class HotelEnCasaStaticAnalyzer:
    def __init__(self):
        self.base_path = '/Users/peterfulle/Desktop/abcpet-master'
        self.errors = []
        self.warnings = []
        self.success_count = 0
        
    def log_error(self, test_name, error_msg):
        print(f"❌ {test_name}: {error_msg}")
        self.errors.append(f"{test_name}: {error_msg}")
        
    def log_warning(self, test_name, warning_msg):
        print(f"⚠️  {test_name}: {warning_msg}")
        self.warnings.append(f"{test_name}: {warning_msg}")
        
    def log_success(self, test_name):
        print(f"✅ {test_name}: PASSED")
        self.success_count += 1
    
    def check_model_fields(self):
        """Verifica que los campos del modelo estén definidos"""
        models_path = os.path.join(self.base_path, 'abcpet_app/models.py')
        
        if not os.path.exists(models_path):
            self.log_error("Model Check", f"Archivo models.py no encontrado: {models_path}")
            return
            
        with open(models_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        required_fields = [
            'servicio_hotel', 'hotel_lunes', 'hotel_martes', 'hotel_miercoles',
            'hotel_jueves', 'hotel_viernes', 'hotel_sabado', 'hotel_domingo',
            'hotel_precio_lunes', 'hotel_precio_martes', 'hotel_precio_miercoles',
            'hotel_precio_jueves', 'hotel_precio_viernes', 'hotel_precio_sabado',
            'hotel_precio_domingo', 'maximo_mascotas_simultaneas', 'tiene_mascotas_propias',
            'paseos_incluidos', 'cantidad_paseos_incluidos', 'valor_paseo_adicional',
            'bano_cepillado_incluido', 'valor_bano_cepillado',
            'veterinaria_referencia', 'experiencia_emergencias'
        ]
        
        missing_fields = []
        for field in required_fields:
            if f'{field} = models.' not in content:
                missing_fields.append(field)
        
        if missing_fields:
            self.log_error("Model Fields", f"Campos faltantes: {missing_fields}")
        else:
            self.log_success("Model Fields")
    
    def check_form_widgets(self):
        """Verifica que los widgets del formulario estén definidos"""
        forms_path = os.path.join(self.base_path, 'abcpet_app/forms.py')
        
        if not os.path.exists(forms_path):
            self.log_error("Form Check", f"Archivo forms.py no encontrado: {forms_path}")
            return
            
        with open(forms_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Verificar placeholders con formato chileno
        price_fields = [
            'hotel_precio_lunes', 'hotel_precio_martes', 'hotel_precio_miercoles',
            'hotel_precio_jueves', 'hotel_precio_viernes', 'hotel_precio_sabado',
            'hotel_precio_domingo'
        ]
        
        placeholder_issues = []
        for field in price_fields:
            # Buscar el widget del campo
            pattern = f"'{field}'.*?placeholder.*?'([^']+)'"
            match = re.search(pattern, content, re.DOTALL)
            if match:
                placeholder = match.group(1)
                if not placeholder.startswith('$'):
                    placeholder_issues.append(f"{field}: '{placeholder}'")
            else:
                placeholder_issues.append(f"{field}: no encontrado")
        
        if placeholder_issues:
            self.log_error("Form Placeholders", f"Problemas con placeholders: {placeholder_issues}")
        else:
            self.log_success("Form Placeholders")
    
    def check_template_structure(self):
        """Verifica la estructura del template"""
        template_path = os.path.join(self.base_path, 'abcpet_app/templates/dashboard/register_host.html')
        
        if not os.path.exists(template_path):
            self.log_error("Template Check", f"Template no encontrado: {template_path}")
            return
            
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Verificar IDs de precio dinámicos
        required_price_ids = [
            'precio-lunes', 'precio-martes', 'precio-miercoles',
            'precio-jueves', 'precio-viernes', 'precio-sabado', 'precio-domingo'
        ]
        
        missing_ids = []
        for price_id in required_price_ids:
            if f'id="{price_id}"' not in content:
                missing_ids.append(price_id)
        
        if missing_ids:
            self.log_error("Template IDs", f"IDs faltantes: {missing_ids}")
        else:
            self.log_success("Template IDs")
        
        # Verificar campos ocultos inicialmente
        hidden_count = content.count('style="display: none;"')
        if hidden_count < 7:  # Deberían ser 7 campos de precio ocultos
            self.log_warning("Template Display", f"Solo {hidden_count} campos ocultos, esperados 7")
        else:
            self.log_success("Template Display")
    
    def check_javascript_functions(self):
        """Verifica las funciones JavaScript"""
        template_path = os.path.join(self.base_path, 'abcpet_app/templates/dashboard/register_host.html')
        
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        required_js_elements = [
            'toggleHotelPricing',
            'hotelDays',
            'addEventListener',
            'style.display',
            'style.opacity'
        ]
        
        missing_js = []
        for js_element in required_js_elements:
            if js_element not in content:
                missing_js.append(js_element)
        
        if missing_js:
            self.log_error("JavaScript Functions", f"Elementos faltantes: {missing_js}")
        else:
            self.log_success("JavaScript Functions")
        
        # Verificar mapeo de días
        days_mapping = [
            'checkbox: \'id_hotel_lunes\', priceField: \'precio-lunes\'',
            'checkbox: \'id_hotel_martes\', priceField: \'precio-martes\'',
            'checkbox: \'id_hotel_miercoles\', priceField: \'precio-miercoles\'',
        ]
        
        mapping_issues = []
        for mapping in days_mapping:
            if mapping not in content:
                mapping_issues.append(mapping.split(',')[0])  # Solo el día
        
        if mapping_issues:
            self.log_warning("JavaScript Mapping", f"Posibles problemas en mapeo: {mapping_issues}")
        else:
            self.log_success("JavaScript Mapping")
    
    def check_css_styles(self):
        """Verifica que los estilos CSS existan"""
        template_path = os.path.join(self.base_path, 'abcpet_app/templates/dashboard/register_host.html')
        
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        required_css = [
            '.pricing-input-group',
            '.pricing-grid',
            '.days-grid',
            'transition:',
            'display: none'
        ]
        
        missing_css = []
        for css in required_css:
            if css not in content:
                missing_css.append(css)
        
        if missing_css:
            self.log_error("CSS Styles", f"Estilos faltantes: {missing_css}")
        else:
            self.log_success("CSS Styles")
        
        # Verificar estilos específicos para campos dinámicos
        if '[id^="precio-"]' not in content:
            self.log_warning("CSS Dynamic", "Estilos específicos para campos dinámicos podrían faltar")
        else:
            self.log_success("CSS Dynamic Styles")
    
    def check_field_consistency(self):
        """Verifica consistencia entre archivos"""
        # Leer models.py
        models_path = os.path.join(self.base_path, 'abcpet_app/models.py')
        with open(models_path, 'r', encoding='utf-8') as f:
            models_content = f.read()
        
        # Leer forms.py
        forms_path = os.path.join(self.base_path, 'abcpet_app/forms.py')
        with open(forms_path, 'r', encoding='utf-8') as f:
            forms_content = f.read()
        
        # Leer template
        template_path = os.path.join(self.base_path, 'abcpet_app/templates/dashboard/register_host.html')
        with open(template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        # Verificar días de la semana
        days = ['lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado', 'domingo']
        
        consistency_issues = []
        for day in days:
            model_field = f'hotel_{day}'
            price_field = f'hotel_precio_{day}'
            
            # Verificar en modelo
            if f'{model_field} = models.' not in models_content:
                consistency_issues.append(f"Modelo: {model_field} faltante")
            if f'{price_field} = models.' not in models_content:
                consistency_issues.append(f"Modelo: {price_field} faltante")
            
            # Verificar en formulario
            if f"'{model_field}'" not in forms_content:
                consistency_issues.append(f"Formulario: {model_field} faltante")
            if f"'{price_field}'" not in forms_content:
                consistency_issues.append(f"Formulario: {price_field} faltante")
            
            # Verificar en template
            if f'form.{model_field}' not in template_content:
                consistency_issues.append(f"Template: {model_field} faltante")
            if f'form.{price_field}' not in template_content:
                consistency_issues.append(f"Template: {price_field} faltante")
        
        if consistency_issues:
            self.log_error("Field Consistency", f"Inconsistencias: {consistency_issues[:5]}...")  # Solo mostrar primeras 5
        else:
            self.log_success("Field Consistency")
    
    def run_all_checks(self):
        """Ejecuta todas las verificaciones"""
        print("🔍 ANÁLISIS ESTÁTICO DE HOTEL EN CASA")
        print("=" * 50)
        
        self.check_model_fields()
        self.check_form_widgets()  
        self.check_template_structure()
        self.check_javascript_functions()
        self.check_css_styles()
        self.check_field_consistency()
        
        print("\n" + "=" * 50)
        print("📊 RESUMEN DEL ANÁLISIS")
        print("=" * 50)
        print(f"✅ Verificaciones exitosas: {self.success_count}")
        print(f"❌ Errores encontrados: {len(self.errors)}")
        print(f"⚠️  Advertencias: {len(self.warnings)}")
        
        if not self.errors and not self.warnings:
            print("\n🎉 ¡ANÁLISIS COMPLETADO SIN PROBLEMAS!")
        elif not self.errors:
            print("\n✅ No se encontraron errores críticos.")
        else:
            print("\n🔧 Se requiere atención para los errores encontrados.")
        
        return len(self.errors) == 0

if __name__ == "__main__":
    analyzer = HotelEnCasaStaticAnalyzer()
    analyzer.run_all_checks()
