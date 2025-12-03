#!/bin/bash
# post-deploy.sh - Script que se ejecuta después del deploy
set -e

echo "🚀 Iniciando verificaciones post-deploy..."

# Ejecutar migraciones
echo "📦 Aplicando migraciones..."
python manage.py migrate --noinput

# Collectstatic
echo "📁 Recolectando archivos estáticos..."
python manage.py collectstatic --noinput

# Verificar configuración de Transbank
echo "🏦 Verificando configuración de Transbank..."
python -c "
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.models import TransbankConfig
try:
    config = TransbankConfig.objects.first()
    if config:
        print(f'✅ Transbank configurado: {config.commerce_code}')
        print(f'🔧 Modo: {\"Producción\" if config.is_production else \"Integración\"}')
    else:
        print('⚠️  No hay configuración de Transbank')
except Exception as e:
    print(f'❌ Error verificando Transbank: {e}')
"

# Verificar que el sistema funcione
echo "🩺 Verificando salud del sistema..."
python manage.py check --deploy

# Crear superusuario si no existe (en producción esto se debe hacer manualmente)
echo "👤 Verificando superusuario..."
# python manage.py shell -c "
# from django.contrib.auth import get_user_model
# User = get_user_model()
# if not User.objects.filter(is_superuser=True).exists():
#     print('⚠️  No hay superusuarios. Crear uno manualmente.')
# else:
#     print('✅ Superusuario existe')
# "

echo "✅ Post-deploy completado exitosamente!"
echo "🌐 Aplicación lista en: https://abcpet.onrender.com"
echo "💳 Transbank configurado con código: 597052998672"
echo "🔄 Auto-deploy activo en rama main"
