#!/bin/bash
# start_local.sh - Script para iniciar el servidor en modo desarrollo

echo "🚀 Iniciando ABC Pet en modo DESARROLLO LOCAL"
echo "====================================================="
echo "📍 Dirección: http://192.168.100.17:8003/"
echo "📍 Dashboard: http://192.168.100.17:8003/dashboard/"
echo "📍 Wallet: http://192.168.100.17:8003/wallet/"
echo "📍 Admin: http://192.168.100.17:8003/admin/"
echo "====================================================="
echo "🔧 Usando configuración LOCAL (no afecta producción)"
echo ""

# Activar entorno virtual
source nuevo_env/bin/activate

# Exportar variable para usar configuración local
export DJANGO_SETTINGS_MODULE="abcpet_project.local_settings"

# Ejecutar migraciones en base local
echo "📦 Ejecutando migraciones en base de datos local..."
python3 manage.py migrate

# Crear superusuario si no existe (opcional)
# python3 manage.py createsuperuser --noinput || true

# Iniciar servidor
echo "🌐 Iniciando servidor de desarrollo..."
python3 manage.py runserver 192.168.100.17:8003
