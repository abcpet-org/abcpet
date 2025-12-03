#!/bin/bash

echo "🔍 MONITOR DE AUTO-DEPLOY"
echo "========================="
echo "📅 $(date)"
echo ""

echo "🌿 Estado del repositorio:"
echo "Branch actual: $(git branch --show-current)"
echo "Último commit: $(git log -1 --oneline)"
echo ""

echo "🔗 Enlaces importantes:"
echo "• GitHub Actions: https://github.com/abcpet-org/abcpet/actions"
echo "• Render Dashboard: https://dashboard.render.com"
echo "• App en producción: https://abcpet.onrender.com"
echo ""

echo "🧪 Verificando conectividad a la app..."
if command -v curl >/dev/null 2>&1; then
    echo "Probando conexión a https://abcpet.onrender.com..."
    curl -s -o /dev/null -w "Status: %{http_code} | Tiempo: %{time_total}s\n" https://abcpet.onrender.com || echo "❌ No se pudo conectar"
else
    echo "ℹ️  curl no disponible, omitiendo test de conectividad"
fi

echo ""
echo "📋 Para verificar el deploy:"
echo "1. 🔍 Revisa GitHub Actions: https://github.com/abcpet-org/abcpet/actions"
echo "2. 🌐 Visita la app: https://abcpet.onrender.com"
echo "3. 📊 Revisa logs en Render Dashboard"
echo ""
echo "✅ Monitor completado"
