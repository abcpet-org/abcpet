#!/bin/bash

echo "🔧 CONFIGURADOR DE DEPLOY ALTERNATIVO"
echo "====================================="
echo ""

echo "❌ Problema detectado: GitHub → Render access denied"
echo "✅ Configurando método alternativo..."
echo ""

# Verificar repositorio
echo "🔍 Verificando repositorio..."
REPO_URL=$(git remote get-url origin)
echo "📁 Repositorio: $REPO_URL"
echo ""

# Crear configuración Render manual
echo "📝 Creando configuración Render manual..."

cat > render-manual-config.json << 'EOF'
{
  "services": [
    {
      "type": "web",
      "name": "abcpet",
      "env": "python",
      "repo": "https://github.com/abcpet-org/abcpet",
      "branch": "main",
      "buildCommand": "pip install -r requirements.txt && python manage.py collectstatic --noinput",
      "startCommand": "gunicorn abcpet_project.wsgi:application --bind 0.0.0.0:$PORT",
      "envVars": [
        {
          "key": "PYTHON_VERSION",
          "value": "3.11.0"
        },
        {
          "key": "ENVIRONMENT",
          "value": "production"
        }
      ]
    }
  ]
}
EOF

echo "✅ Configuración creada: render-manual-config.json"
echo ""

echo "🔗 PASOS PARA CONFIGURAR MANUALMENTE:"
echo "1. 🌐 Ve a: https://dashboard.render.com"
echo "2. ➕ Click 'New +' → 'Web Service'"
echo "3. 📁 Selecciona 'Public Git repository'"
echo "4. 🔗 URL: https://github.com/abcpet-org/abcpet"
echo "5. ⚙️  Usa la configuración en render-manual-config.json"
echo ""

echo "⚡ CONFIGURACIÓN RÁPIDA:"
echo "────────────────────────"
echo "Name: abcpet"
echo "Environment: Python 3"
echo "Branch: main"
echo "Build Command: pip install -r requirements.txt && python manage.py collectstatic --noinput"
echo "Start Command: gunicorn abcpet_project.wsgi:application --bind 0.0.0.0:\$PORT"
echo ""

echo "🌐 URLs después del deploy:"
echo "• App: https://abcpet.onrender.com"
echo "• Dashboard: https://dashboard.render.com"
echo ""

echo "✅ Configuración lista. ¡Ve a Render Dashboard para continuar!"
