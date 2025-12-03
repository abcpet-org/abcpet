#!/usr/bin/env python3
"""
Script de prueba simplificado para validar la UX del formulario de registro de host
Este script valida los archivos locales sin necesidad de conexión HTTP
"""

import os
import sys
import re

# Color codes for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header(title):
    """Imprime un encabezado formateado"""
    print(f"\n{Colors.BLUE}{Colors.BOLD}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}{Colors.BOLD}{title.center(60)}{Colors.END}")
    print(f"{Colors.BLUE}{Colors.BOLD}{'='*60}{Colors.END}\n")

def print_success(message):
    """Imprime mensaje de éxito"""
    print(f"{Colors.GREEN}✅ {message}{Colors.END}")

def print_error(message):
    """Imprime mensaje de error"""
    print(f"{Colors.RED}❌ {message}{Colors.END}")

def print_warning(message):
    """Imprime mensaje de advertencia"""
    print(f"{Colors.YELLOW}⚠️  {message}{Colors.END}")

def print_info(message):
    """Imprime mensaje informativo"""
    print(f"{Colors.BLUE}ℹ️  {message}{Colors.END}")

class LocalFormTester:
    def __init__(self):
        self.template_path = "abcpet_app/templates/dashboard/register_host.html"
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.full_template_path = os.path.join(self.base_dir, self.template_path)
        
    def test_file_exists(self):
        """Prueba que el archivo de template existe"""
        print_header("PRUEBA DE EXISTENCIA DE ARCHIVOS")
        
        if os.path.exists(self.full_template_path):
            print_success(f"Template encontrado: {self.template_path}")
            file_size = os.path.getsize(self.full_template_path)
            print_info(f"Tamaño del archivo: {file_size:,} bytes")
            return True, file_size
        else:
            print_error(f"Template NO encontrado: {self.template_path}")
            print_info(f"Ruta buscada: {self.full_template_path}")
            return False, 0
    
    def test_html_structure(self, content):
        """Prueba la estructura HTML del formulario"""
        print_header("PRUEBA DE ESTRUCTURA HTML")
        
        html_elements = [
            (r'<form[^>]*method=["\']post["\']', "Formulario POST"),
            (r'name=["\']csrfmiddlewaretoken["\']', "CSRF Token"),
            (r'<select[^>]*name=["\']comuna["\']', "Campo Comuna"),
            (r'<input[^>]*name=["\']direccion["\']', "Campo Dirección"),
            (r'<textarea[^>]*name=["\']expectativas["\']', "Campo Expectativas"),
            (r'class=["\'][^"\']*housing-type-selector[^"\']*["\']', "Selector Tipo Vivienda"),
            (r'class=["\'][^"\']*garden-type-selector[^"\']*["\']', "Selector Tipo Jardín"),
            (r'class=["\'][^"\']*photo-upload-card[^"\']*["\']', "Área Subida Fotos"),
            (r'class=["\'][^"\']*textarea-container[^"\']*["\']', "Contenedor Textarea"),
        ]
        
        elements_found = 0
        total_elements = len(html_elements)
        
        for pattern, description in html_elements:
            if re.search(pattern, content, re.IGNORECASE | re.DOTALL):
                print_success(f"{description} encontrado")
                elements_found += 1
            else:
                print_error(f"{description} NO encontrado")
        
        print_info(f"\nElementos HTML encontrados: {elements_found}/{total_elements}")
        return elements_found >= total_elements * 0.8
    
    def test_css_styles(self, content):
        """Prueba la presencia de estilos CSS críticos"""
        print_header("PRUEBA DE ESTILOS CSS")
        
        css_patterns = [
            (r'--primary-color:\s*#[0-9a-fA-F]{6}', "Variable CSS Primary Color"),
            (r'--secondary-color:\s*#[0-9a-fA-F]{6}', "Variable CSS Secondary Color"),
            (r'\.custom-radio-grid\s*{', "Clase custom-radio-grid"),
            (r'\.radio-card\s*{', "Clase radio-card"),
            (r'\.toggle-card\s*{', "Clase toggle-card"),
            (r'\.photo-upload-card\s*{', "Clase photo-upload-card"),
            (r'\.textarea-container\s*{', "Clase textarea-container"),
            (r'\.character-counter\s*{', "Clase character-counter"),
            (r'\.housing-info-section\s*{', "Clase housing-info-section"),
            (r'background:\s*linear-gradient', "Gradientes CSS"),
            (r'border-radius:\s*var\(--border-radius', "Border radius variables"),
            (r'transition:\s*var\(--transition', "Transiciones CSS"),
        ]
        
        styles_found = 0
        total_styles = len(css_patterns)
        
        for pattern, description in css_patterns:
            if re.search(pattern, content, re.IGNORECASE | re.DOTALL):
                print_success(f"{description} encontrado")
                styles_found += 1
            else:
                print_error(f"{description} NO encontrado")
        
        print_info(f"\nEstilos CSS encontrados: {styles_found}/{total_styles}")
        return styles_found >= total_styles * 0.7
    
    def test_javascript_functionality(self, content):
        """Prueba la presencia de funcionalidad JavaScript"""
        print_header("PRUEBA DE FUNCIONALIDAD JAVASCRIPT")
        
        js_patterns = [
            (r'function\s+initializeCharacterCounter', "Función initializeCharacterCounter"),
            (r'function\s+initializePhotoUpload', "Función initializePhotoUpload"),
            (r'addEventListener\s*\(["\']', "Event Listeners"),
            (r'querySelector\s*\(["\']', "Query Selectors"),
            (r'classList\.add\s*\(', "Manipulación de clases CSS"),
            (r'classList\.remove\s*\(', "Remoción de clases CSS"),
            (r'updateCharacterCount', "Función actualizar contador"),
            (r'dragover|drop|dragenter|dragleave', "Eventos drag & drop"),
            (r'onchange|onChange', "Eventos de cambio"),
            (r'DOMContentLoaded', "Inicialización del DOM"),
        ]
        
        js_found = 0
        total_js = len(js_patterns)
        
        for pattern, description in js_patterns:
            if re.search(pattern, content, re.IGNORECASE | re.DOTALL):
                print_success(f"{description} encontrado")
                js_found += 1
            else:
                print_error(f"{description} NO encontrado")
        
        print_info(f"\nFunciones JavaScript encontradas: {js_found}/{total_js}")
        return js_found >= total_js * 0.6
    
    def test_form_fields(self, content):
        """Prueba los campos específicos del formulario"""
        print_header("PRUEBA DE CAMPOS DE FORMULARIO")
        
        form_fields = [
            (r'name=["\']tipo_vivienda["\']', "Campo tipo_vivienda"),
            (r'name=["\']jardin["\']', "Campo jardín"),
            (r'name=["\']comuna["\']', "Campo comuna"),
            (r'name=["\']direccion["\']', "Campo dirección"),
            (r'name=["\']expectativas["\']', "Campo expectativas"),
            (r'name=["\']fotos_album_host["\']', "Campo fotos album"),
            (r'name=["\']permite_cachorros["\']', "Campo permite cachorros"),
            (r'name=["\']permite_perros_grandes["\']', "Campo permite perros grandes"),
            (r'name=["\']tiene_experiencia["\']', "Campo tiene experiencia"),
        ]
        
        fields_found = 0
        total_fields = len(form_fields)
        
        for pattern, description in form_fields:
            if re.search(pattern, content, re.IGNORECASE):
                print_success(f"{description} encontrado")
                fields_found += 1
            else:
                print_error(f"{description} NO encontrado")
        
        print_info(f"\nCampos de formulario encontrados: {fields_found}/{total_fields}")
        return fields_found >= total_fields * 0.8
    
    def test_ux_enhancements(self, content):
        """Prueba las mejoras de UX implementadas"""
        print_header("PRUEBA DE MEJORAS UX")
        
        ux_features = [
            (r'<i\s+class=["\'][^"\']*fa[^"\']*["\']', "Iconos FontAwesome"),
            (r'maxlength=["\']', "Límites de caracteres"),
            (r'placeholder=["\']', "Textos placeholder"),
            (r'drag.*drop|drop.*drag', "Funcionalidad drag & drop"),
            (r'hover|:hover', "Efectos hover"),
            (r'focus|:focus', "Efectos focus"),
            (r'@media\s*\([^)]*max-width', "Responsive design"),
            (r'box-shadow:', "Sombras CSS"),
            (r'animation:|@keyframes', "Animaciones CSS"),
        ]
        
        ux_found = 0
        total_ux = len(ux_features)
        
        for pattern, description in ux_features:
            if re.search(pattern, content, re.IGNORECASE | re.DOTALL):
                print_success(f"{description} encontrado")
                ux_found += 1
            else:
                print_warning(f"{description} no encontrado")
        
        print_info(f"\nCaracterísticas UX encontradas: {ux_found}/{total_ux}")
        return ux_found >= total_ux * 0.6
    
    def generate_test_report(self, test_results, file_size):
        """Genera un reporte de los resultados de prueba"""
        print_header("REPORTE DE PRUEBAS")
        
        total_tests = len(test_results)
        passed_tests = sum(1 for result in test_results.values() if result)
        failed_tests = total_tests - passed_tests
        
        print(f"Archivo analizado: {self.template_path}")
        print(f"Tamaño del archivo: {file_size:,} bytes")
        print(f"Total de pruebas: {total_tests}")
        print_success(f"Pruebas pasadas: {passed_tests}")
        if failed_tests > 0:
            print_error(f"Pruebas fallidas: {failed_tests}")
        
        print("\nDetalle de resultados:")
        for test_name, result in test_results.items():
            status = "✅ PASÓ" if result else "❌ FALLÓ"
            color = Colors.GREEN if result else Colors.RED
            print(f"{color}{status}{Colors.END} - {test_name}")
        
        # Calcular puntuación general
        score = (passed_tests / total_tests) * 100
        
        print(f"\n{Colors.BOLD}PUNTUACIÓN GENERAL: {score:.1f}%{Colors.END}")
        
        if score >= 90:
            print_success("¡Excelente! El formulario está completamente implementado")
        elif score >= 70:
            print_warning("Bueno. La mayoría de características están implementadas")
        else:
            print_error("Atención requerida. Varios componentes pueden estar faltando")
        
        return score

def main():
    """Función principal del script de prueba"""
    print_header("SCRIPT DE VALIDACIÓN LOCAL - FORMULARIO HOST ABCPet")
    print_info("Analizando archivo de template local...")
    
    # Crear instancia del tester
    tester = LocalFormTester()
    
    # Verificar que el archivo existe
    file_exists, file_size = tester.test_file_exists()
    
    if not file_exists:
        print_error("No se puede continuar sin el archivo de template")
        return False
    
    # Leer el contenido del archivo
    try:
        with open(tester.full_template_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print_error(f"Error al leer el archivo: {str(e)}")
        return False
    
    # Ejecutar todas las pruebas
    test_results = {}
    
    print_info("Ejecutando pruebas de validación...")
    
    test_results["Estructura HTML"] = tester.test_html_structure(content)
    test_results["Estilos CSS"] = tester.test_css_styles(content)
    test_results["Funcionalidad JavaScript"] = tester.test_javascript_functionality(content)
    test_results["Campos de formulario"] = tester.test_form_fields(content)
    test_results["Mejoras UX"] = tester.test_ux_enhancements(content)
    
    # Generar reporte final
    final_score = tester.generate_test_report(test_results, file_size)
    
    print_header("RECOMENDACIONES")
    
    if final_score >= 90:
        print_success("El formulario está completamente implementado y listo")
        print_info("Todas las mejoras UX están en su lugar")
    elif final_score >= 70:
        print_warning("La mayoría de funcionalidades están implementadas")
        print_info("Revisar las características faltantes si es necesario")
    else:
        print_error("Se requiere trabajo adicional en varios componentes")
        print_info("Revisar cuidadosamente todos los elementos fallidos")
    
    print_info("\nPara pruebas en vivo, asegúrate de que el servidor Django esté ejecutándose y visita:")
    print_info("http://192.168.100.17:8002/register_host/")
    
    print_header("FIN DE VALIDACIÓN")
    
    return final_score >= 70

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print_error("\nValidación interrumpida por el usuario")
        sys.exit(1)
    except Exception as e:
        print_error(f"Error inesperado: {str(e)}")
        sys.exit(1)
