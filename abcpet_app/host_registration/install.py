#!/usr/bin/env python3
"""
Script de Instalación Automática
Host Registration Module
=============================

Este script configura automáticamente el módulo de registro de hosts
en el proyecto ABCPet existente.
"""

import os
import sys
import shutil
from pathlib import Path


class HostRegistrationInstaller:
    def __init__(self, project_root):
        self.project_root = Path(project_root)
        self.module_path = self.project_root / 'abcpet_app' / 'host_registration'
        self.backup_dir = self.project_root / 'backup_host_registration'
        
    def install(self):
        """Instalar el módulo completo"""
        print("🚀 Iniciando instalación del módulo Host Registration...")
        
        try:
            self.create_backup()
            self.update_main_urls()
            self.update_settings()
            self.create_migration_note()
            self.show_completion_message()
            
        except Exception as e:
            print(f"❌ Error durante la instalación: {e}")
            self.restore_backup()
            sys.exit(1)
    
    def create_backup(self):
        """Crear backup de archivos existentes"""
        print("📦 Creando backup de archivos existentes...")
        
        files_to_backup = [
            self.project_root / 'abcpet_project' / 'urls.py',
            self.project_root / 'abcpet_project' / 'settings.py',
        ]
        
        self.backup_dir.mkdir(exist_ok=True)
        
        for file_path in files_to_backup:
            if file_path.exists():
                backup_path = self.backup_dir / file_path.name
                shutil.copy2(file_path, backup_path)
                print(f"   ✓ Backup creado: {backup_path}")
    
    def update_main_urls(self):
        """Actualizar urls.py principal"""
        print("🔗 Actualizando URLs principales...")
        
        urls_file = self.project_root / 'abcpet_project' / 'urls.py'
        
        if not urls_file.exists():
            print("   ⚠️  Archivo urls.py no encontrado, creando uno nuevo...")
            self.create_main_urls()
            return
        
        # Leer contenido actual
        with open(urls_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Verificar si ya está configurado
        if 'host_registration' in content or "path('host/" in content:
            print("   ℹ️  URLs ya configuradas, omitiendo...")
            return
        
        # Agregar importación si no existe
        if 'from django.urls import path, include' not in content:
            content = content.replace(
                'from django.urls import path',
                'from django.urls import path, include'
            )
        
        # Buscar urlpatterns y agregar la nueva ruta
        if 'urlpatterns = [' in content:
            # Encontrar la posición correcta para insertar
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if 'urlpatterns = [' in line:
                    # Insertar después de la línea urlpatterns
                    insert_line = "    path('host/', include('abcpet_app.host_registration.urls')),"
                    lines.insert(i + 1, insert_line)
                    break
            
            content = '\n'.join(lines)
        
        # Escribir el archivo actualizado
        with open(urls_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("   ✓ URLs actualizadas correctamente")
    
    def create_main_urls(self):
        """Crear archivo urls.py principal si no existe"""
        urls_content = '''"""
ABCPet Project URLs Configuration
================================
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('abcpet_app.urls')),
    path('host/', include('abcpet_app.host_registration.urls')),
]

# Archivos estáticos en desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
'''
        
        urls_file = self.project_root / 'abcpet_project' / 'urls.py'
        
        with open(urls_file, 'w', encoding='utf-8') as f:
            f.write(urls_content)
        
        print("   ✓ Archivo urls.py principal creado")
    
    def update_settings(self):
        """Actualizar settings.py"""
        print("⚙️  Actualizando configuración de Django...")
        
        settings_file = self.project_root / 'abcpet_project' / 'settings.py'
        
        if not settings_file.exists():
            print("   ⚠️  Archivo settings.py no encontrado")
            return
        
        # Leer contenido actual
        with open(settings_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Verificar si ya está configurado
        if 'host_registration' in content:
            print("   ℹ️  Settings ya configurados, omitiendo...")
            return
        
        # Agregar configuración al final del archivo
        additional_config = '''

# Host Registration Module Configuration
# =====================================

# Directorios adicionales para templates
import os
TEMPLATES[0]['DIRS'].append(
    os.path.join(BASE_DIR, 'abcpet_app', 'host_registration', 'templates')
)

# Directorios adicionales para archivos estáticos
STATICFILES_DIRS = getattr(globals(), 'STATICFILES_DIRS', [])
STATICFILES_DIRS.append(
    os.path.join(BASE_DIR, 'abcpet_app', 'host_registration', 'static')
)

# Configuración de medios para hosts
HOST_UPLOAD_PATH = 'hosts/'
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5MB
ALLOWED_IMAGE_FORMATS = ['JPEG', 'JPG', 'PNG', 'WEBP']

# Host Registration habilitado
HOST_REGISTRATION_ENABLED = True
'''
        
        # Agregar la configuración
        content += additional_config
        
        # Escribir el archivo actualizado
        with open(settings_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("   ✓ Settings actualizados correctamente")
    
    def create_migration_note(self):
        """Crear nota sobre migraciones"""
        print("📝 Creando nota sobre próximos pasos...")
        
        migration_note = '''
Próximos Pasos - Host Registration Module
========================================

1. Ejecutar migraciones:
   python manage.py makemigrations
   python manage.py migrate

2. Recolectar archivos estáticos:
   python manage.py collectstatic

3. Reiniciar el servidor:
   python manage.py runserver

4. Probar las URLs:
   - http://localhost:8000/host/
   - http://localhost:8000/host/success/
   - http://localhost:8000/host/step1/

5. URLs disponibles:
   - /host/ - Formulario principal de registro
   - /host/success/ - Página de éxito
   - /host/step1/ - Registro paso 1 (información básica)
   - /host/step2/ - Registro paso 2 (servicios y precios)
   - /host/step3/ - Registro paso 3 (fotos y finalización)
   - /host/edit/ - Editar perfil de host
   - /host/dashboard/ - Dashboard del host

Notas Importantes:
- El módulo está completamente modularizado
- Los archivos estáticos se cargan automáticamente
- Las validaciones funcionan en tiempo real
- El diseño es completamente responsive
- Incluye funcionalidades avanzadas como drag & drop para imágenes

En caso de problemas:
- Verificar que Django esté actualizado
- Revisar la consola del navegador para errores JS
- Comprobar que los archivos estáticos se sirvan correctamente
'''
        
        note_file = self.project_root / 'INSTALLATION_COMPLETE.md'
        
        with open(note_file, 'w', encoding='utf-8') as f:
            f.write(migration_note)
        
        print(f"   ✓ Nota creada en: {note_file}")
    
    def restore_backup(self):
        """Restaurar archivos desde backup"""
        print("🔄 Restaurando archivos desde backup...")
        
        if not self.backup_dir.exists():
            print("   ⚠️  No hay backup disponible")
            return
        
        for backup_file in self.backup_dir.glob('*'):
            original_path = self.project_root / 'abcpet_project' / backup_file.name
            shutil.copy2(backup_file, original_path)
            print(f"   ✓ Restaurado: {original_path}")
    
    def show_completion_message(self):
        """Mostrar mensaje de finalización"""
        print("\n" + "="*60)
        print("🎉 INSTALACIÓN COMPLETADA EXITOSAMENTE")
        print("="*60)
        print("\n📋 Host Registration Module ha sido instalado correctamente")
        print("\n📁 Estructura creada:")
        print("   └── abcpet_app/")
        print("       └── host_registration/")
        print("           ├── views/")
        print("           ├── forms/")
        print("           ├── templates/")
        print("           ├── static/")
        print("           └── utils/")
        
        print("\n🔗 URLs configuradas:")
        print("   • /host/ - Formulario principal")
        print("   • /host/success/ - Página de éxito")
        print("   • /host/step1-3/ - Registro multi-paso")
        print("   • /host/edit/ - Editar perfil")
        print("   • /host/dashboard/ - Dashboard")
        
        print("\n⚡ Próximos pasos:")
        print("   1. python manage.py collectstatic")
        print("   2. python manage.py runserver")
        print("   3. Visitar http://localhost:8000/host/")
        
        print("\n📖 Ver INSTALLATION_COMPLETE.md para más detalles")
        print("\n" + "="*60)


def main():
    """Función principal"""
    if len(sys.argv) < 2:
        print("Uso: python install_host_registration.py <ruta_del_proyecto>")
        print("Ejemplo: python install_host_registration.py /Users/user/Desktop/abcpet-master")
        sys.exit(1)
    
    project_root = sys.argv[1]
    
    if not os.path.exists(project_root):
        print(f"❌ El directorio {project_root} no existe")
        sys.exit(1)
    
    installer = HostRegistrationInstaller(project_root)
    installer.install()


if __name__ == '__main__':
    main()
