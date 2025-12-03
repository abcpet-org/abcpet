#!/bin/bash
# Script para ejecutar el servidor Django en puerto 8080 (alternativo)

echo "🚀 Activando entorno virtual..."
source nuevo_env/bin/activate

echo "🔧 Ejecutando migraciones pendientes..."
python3 manage.py migrate

echo "🌐 Iniciando servidor en http://127.0.0.1:8080..."
python3 manage.py runserver 127.0.0.1:8080
