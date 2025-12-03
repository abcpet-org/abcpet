#!/bin/bash
# Script para desarrollo HTTP - SIN RESTRICCIONES

echo "🚀 Activando entorno virtual..."
source nuevo_env/bin/activate

echo "🔧 Configurando variables de entorno para HTTP..."
export DEBUG=True
export DJANGO_SETTINGS_MODULE=abcpet_project.settings

echo "🔧 Ejecutando migraciones pendientes..."
python3 manage.py migrate

echo "🌐 INICIANDO SERVIDOR HTTP SIN RESTRICCIONES..."
echo "📡 Acceso disponible en:"
echo "   - http://127.0.0.1:8080/"
echo "   - http://localhost:8080/"
echo ""
echo "🔓 CONFIGURACIÓN DE DESARROLLO - HTTP PERMITIDO"

# Iniciar servidor con configuración permisiva
python3 manage.py runserver 127.0.0.1:8080 --insecure
