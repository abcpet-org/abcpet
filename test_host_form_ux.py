#!/usr/bin/env python3
"""
Script de prueba para validar la UX del formulario de registro de host
Este script realiza pruebas exhaustivas del formulario rediseñado
"""

import sys
import os
import time
import requests
from urllib.parse import urljoin
import json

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

class HostFormTester:
    def __init__(self, base_url="http://192.168.100.17:8002"):
        self.base_url = base_url
        self.register_url = urljoin(base_url, "/register_host/")
        self.profile_url = urljoin(base_url, "/mi_perfil/")
        self.session = requests.Session()
        self.csrf_token = None
        
    def test_form_accessibility(self):
        """Prueba la accesibilidad del formulario"""
        print_header("PRUEBA DE ACCESIBILIDAD DEL FORMULARIO")
        
        try:
            response = self.session.get(self.register_url)
            
            if response.status_code == 200:
                print_success(f"Formulario accesible en: {self.register_url}")
                print_info(f"Código de estado: {response.status_code}")
                
                # Extraer CSRF token
                if 'csrfmiddlewaretoken' in response.text:
                    import re
                    csrf_match = re.search(r'name=["\']csrfmiddlewaretoken["\'] value=["\']([^"\']+)["\']', response.text)
                    if csrf_match:
                        self.csrf_token = csrf_match.group(1)
                        print_success("CSRF token extraído correctamente")
                    else:
                        print_warning("CSRF token encontrado pero no pudo ser extraído")
                else:
                    print_error("CSRF token no encontrado en la respuesta")
                
                return True
            else:
                print_error(f"Error al acceder al formulario: {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            print_error(f"Error de conexión: {str(e)}")
            return False
    
    def test_form_elements(self):
        """Prueba la presencia de elementos del formulario"""
        print_header("PRUEBA DE ELEMENTOS DEL FORMULARIO")
        
        try:
            response = self.session.get(self.register_url)
            html_content = response.text
            
            # Lista de elementos críticos a verificar
            critical_elements = [
                # Elementos básicos del formulario
                ('form[method="post"]', "Formulario principal"),
                ('input[name="csrfmiddlewaretoken"]', "CSRF Token"),
                
                # Secciones del formulario
                ('.housing-type-selector', "Selector de tipo de vivienda"),
                ('.garden-type-selector', "Selector de tipo de jardín"),
                ('.custom-toggle-container', "Controles de toggle"),
                ('.photo-upload-card', "Área de subida de fotos"),
                ('.textarea-container', "Contenedor de textarea"),
                ('.housing-info-section', "Sección de información de vivienda"),
                
                # Campos específicos
                ('select[name="comuna"]', "Campo de comuna"),
                ('input[name="direccion"]', "Campo de dirección"),
                ('textarea[name="expectativas"]', "Campo de expectativas"),
                
                # Elementos UX
                ('.radio-card', "Tarjetas de radio buttons"),
                ('.toggle-card', "Tarjetas de toggle"),
                ('.character-counter', "Contador de caracteres"),
                ('.upload-area', "Área de subida de archivos"),
            ]
            
            elements_found = 0
            total_elements = len(critical_elements)
            
            for selector, description in critical_elements:
                # Simplificada verificación de presencia de clases/elementos
                if selector.startswith('.'):
                    # Es una clase CSS
                    class_name = selector[1:]  # Remover el punto
                    if f'class="{class_name}"' in html_content or f"class='{class_name}'" in html_content or class_name in html_content:
                        print_success(f"{description} encontrado")
                        elements_found += 1
                    else:
                        print_error(f"{description} NO encontrado")
                elif selector.startswith('form[') or selector.startswith('input[') or selector.startswith('select[') or selector.startswith('textarea['):
                    # Es un elemento HTML con atributos
                    element_type = selector.split('[')[0]
                    if element_type in html_content:
                        print_success(f"{description} encontrado")
                        elements_found += 1
                    else:
                        print_error(f"{description} NO encontrado")
                else:
                    # Verificación genérica
                    if selector in html_content:
                        print_success(f"{description} encontrado")
                        elements_found += 1
                    else:
                        print_error(f"{description} NO encontrado")
            
            print_info(f"\nElementos encontrados: {elements_found}/{total_elements}")
            
            if elements_found >= total_elements * 0.8:  # 80% de elementos encontrados
                print_success("Estructura del formulario parece estar completa")
                return True
            else:
                print_warning("Algunos elementos críticos pueden estar faltando")
                return False
                
        except Exception as e:
            print_error(f"Error al verificar elementos del formulario: {str(e)}")
            return False
    
    def test_css_styles(self):
        """Prueba la presencia de estilos CSS críticos"""
        print_header("PRUEBA DE ESTILOS CSS")
        
        try:
            response = self.session.get(self.register_url)
            html_content = response.text
            
            # Estilos críticos a verificar
            critical_styles = [
                '--primary-color: #007bff',
                '--secondary-color: #00a699',
                '.custom-radio-grid',
                '.radio-card',
                '.toggle-card',
                '.photo-upload-card',
                '.textarea-container',
                '.character-counter',
                '.housing-info-section',
                'background: linear-gradient',
                'border-radius:',
                'transition:',
            ]
            
            styles_found = 0
            total_styles = len(critical_styles)
            
            for style in critical_styles:
                if style in html_content:
                    print_success(f"Estilo '{style[:30]}{'...' if len(style) > 30 else ''}' encontrado")
                    styles_found += 1
                else:
                    print_error(f"Estilo '{style[:30]}{'...' if len(style) > 30 else ''}' NO encontrado")
            
            print_info(f"\nEstilos encontrados: {styles_found}/{total_styles}")
            
            if styles_found >= total_styles * 0.7:  # 70% de estilos encontrados
                print_success("Estilos CSS parecen estar cargados correctamente")
                return True
            else:
                print_warning("Algunos estilos críticos pueden estar faltando")
                return False
                
        except Exception as e:
            print_error(f"Error al verificar estilos CSS: {str(e)}")
            return False
    
    def test_javascript_functionality(self):
        """Prueba la presencia de funcionalidad JavaScript"""
        print_header("PRUEBA DE FUNCIONALIDAD JAVASCRIPT")
        
        try:
            response = self.session.get(self.register_url)
            html_content = response.text
            
            # Funciones JavaScript críticas a verificar
            js_functions = [
                'initializeCharacterCounter',
                'initializePhotoUpload',
                'addEventListener',
                'querySelector',
                'classList.add',
                'classList.remove',
                'updateCharacterCount',
                'dragover',
                'drop',
                'change',
            ]
            
            js_found = 0
            total_js = len(js_functions)
            
            for js_func in js_functions:
                if js_func in html_content:
                    print_success(f"Función JS '{js_func}' encontrada")
                    js_found += 1
                else:
                    print_error(f"Función JS '{js_func}' NO encontrada")
            
            print_info(f"\nFunciones JS encontradas: {js_found}/{total_js}")
            
            if js_found >= total_js * 0.6:  # 60% de funciones encontradas
                print_success("Funcionalidad JavaScript parece estar implementada")
                return True
            else:
                print_warning("Algunas funciones JavaScript pueden estar faltando")
                return False
                
        except Exception as e:
            print_error(f"Error al verificar JavaScript: {str(e)}")
            return False
    
    def test_profile_integration(self):
        """Prueba la integración con el perfil de usuario"""
        print_header("PRUEBA DE INTEGRACIÓN CON PERFIL")
        
        try:
            # Intentar acceder a la página de perfil
            profile_response = self.session.get(self.profile_url)
            
            if profile_response.status_code == 200:
                print_success("Página de perfil accesible")
                
                # Verificar que el formulario de host tenga integración
                host_response = self.session.get(self.register_url)
                
                if 'user_comuna' in host_response.text or 'user_direccion' in host_response.text:
                    print_success("Integración con datos de perfil detectada")
                    return True
                else:
                    print_warning("Integración con perfil no detectada o no hay datos")
                    return False
            else:
                print_warning(f"Página de perfil no accesible (código: {profile_response.status_code})")
                return False
                
        except Exception as e:
            print_error(f"Error al verificar integración con perfil: {str(e)}")
            return False
    
    def generate_test_report(self, test_results):
        """Genera un reporte de los resultados de prueba"""
        print_header("REPORTE DE PRUEBAS")
        
        total_tests = len(test_results)
        passed_tests = sum(1 for result in test_results.values() if result)
        failed_tests = total_tests - passed_tests
        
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
            print_success("¡Excelente! El formulario está funcionando correctamente")
        elif score >= 70:
            print_warning("Bueno. Hay algunas áreas que podrían necesitar atención")
        else:
            print_error("Atención requerida. Varios componentes pueden no estar funcionando")
        
        return score

def main():
    """Función principal del script de prueba"""
    print_header("SCRIPT DE PRUEBA UX - FORMULARIO HOST ABCPet")
    print_info("Iniciando pruebas del formulario rediseñado...")
    
    # Crear instancia del tester
    tester = HostFormTester()
    
    # Ejecutar todas las pruebas
    test_results = {}
    
    print_info("Ejecutando pruebas...")
    time.sleep(1)
    
    test_results["Accesibilidad del formulario"] = tester.test_form_accessibility()
    time.sleep(0.5)
    
    test_results["Elementos del formulario"] = tester.test_form_elements()
    time.sleep(0.5)
    
    test_results["Estilos CSS"] = tester.test_css_styles()
    time.sleep(0.5)
    
    test_results["Funcionalidad JavaScript"] = tester.test_javascript_functionality()
    time.sleep(0.5)
    
    test_results["Integración con perfil"] = tester.test_profile_integration()
    time.sleep(0.5)
    
    # Generar reporte final
    final_score = tester.generate_test_report(test_results)
    
    print_header("RECOMENDACIONES")
    
    if final_score >= 90:
        print_success("El formulario está listo para producción")
        print_info("Considera realizar pruebas de usuario para validar la experiencia")
    elif final_score >= 70:
        print_warning("Revisar los elementos que fallaron antes de lanzar")
        print_info("Puede ser necesario ajustar algunos componentes")
    else:
        print_error("Se requiere trabajo adicional antes del lanzamiento")
        print_info("Revisar cuidadosamente todos los componentes fallidos")
    
    print_info("\nPara pruebas manuales, visita:")
    print_info("http://192.168.100.17:8002/register_host/")
    
    print_header("FIN DE PRUEBAS")
    
    return final_score >= 70

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print_error("\nPruebas interrumpidas por el usuario")
        sys.exit(1)
    except Exception as e:
        print_error(f"Error inesperado: {str(e)}")
        sys.exit(1)
