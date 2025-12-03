#!/bin/bash
# Script para ejecutar el servidor Django en localhost (para evitar problemas HTTPS)

echo "🚀 Activando entorno virtual..."
source nuevo_env/bin/activate

echo "🔧 Ejecutando migraciones pendientes..."
python3 manage.py migrate

echo "🌐 Iniciando servidor en http://localhost:8003..."
python3 manage.py runserver localhost:8003
