# 🚀 AUTO-DEPLOY CONFIGURATION - ABCPET

## ✅ CONFIGURACIÓN COMPLETADA

### 📋 Archivos Creados/Modificados
1. **`.github/workflows/deploy-render.yml`** - Deploy simple a Render
2. **`.github/workflows/ci-cd-pipeline.yml`** - Pipeline completo CI/CD
3. **`render.yaml`** - Configuración de auto-deploy para Render
4. **`post-deploy.sh`** - Script de verificación post-deploy
5. **`build.sh`** - Actualizado con mejor logging y post-deploy

---

## 🔧 CONFIGURACIÓN EN RENDER

### 1. Habilitar Auto-Deploy
En tu dashboard de Render:
1. Ve a tu servicio ABCPET
2. Settings → Build & Deploy
3. Verificar que **Auto-Deploy** esté **ON**
4. Branch: `main`

### 2. Variables de Entorno Requeridas
```bash
DEBUG=False
DJANGO_SETTINGS_MODULE=abcpet_project.settings
TRANSBANK_COMMERCE_CODE=597052998672
TRANSBANK_ENVIRONMENT=integration
```

### 3. Deploy Hook (Para GitHub Actions)
1. En Render: Settings → Webhooks
2. Crear nuevo webhook
3. Copiar la URL del webhook
4. En GitHub: Settings → Secrets → Actions
5. Agregar secret: `RENDER_DEPLOY_HOOK_URL`

---

## 🔄 FLUJO DE AUTO-DEPLOY

### Trigger del Deploy
```bash
git add .
git commit -m "feat: nueva funcionalidad"
git push origin main
```

### Proceso Automatizado
1. **GitHub detecta el push a main**
2. **GitHub Actions ejecuta pipeline**
   - ✅ Tests y validaciones
   - 🔍 Security checks
   - 📦 Build verification
3. **Render detecta el commit automáticamente**
   - 📥 Pull del código
   - 🔨 Ejecuta build.sh
   - 🚀 Deploy de la aplicación
   - 🔧 Ejecuta post-deploy.sh
4. **Verificaciones post-deploy**
   - 📦 Migraciones aplicadas
   - 🏦 Transbank configurado
   - 🩺 Health checks

---

## 📊 ESTADOS DE DEPLOY

### ✅ Deploy Exitoso
- Aplicación disponible en: https://abcpet.onrender.com
- Transbank configurado: Código 597052998672
- Dashboard: `/dashboard/`
- Wallet: `/wallet/`
- Admin: `/admin/`

### ❌ Deploy Fallido
- Revisa logs en Render dashboard
- Revisa GitHub Actions logs
- Verifica variables de entorno

---

## 🛠️ COMANDOS ÚTILES

### Forzar Deploy Manual
```bash
# Trigger manual desde GitHub Actions
gh workflow run "🚀 Deploy to Render"

# O usando el webhook directamente
curl -X POST "$RENDER_DEPLOY_HOOK_URL"
```

### Verificar Estado del Deploy
```bash
# Render CLI (si está instalado)
render services list
render logs --service abcpet

# Health check manual
curl -f https://abcpet.onrender.com/
```

---

## 🚨 CONSIDERACIONES IMPORTANTES

### Variables de Producción
- ⚠️ **SECRET_KEY**: Se genera automáticamente
- ⚠️ **DATABASE_URL**: Se configura automáticamente
- ✅ **TRANSBANK_COMMERCE_CODE**: Ya configurado (597052998672)
- 🔐 **API Keys**: Configurar manualmente en Render

### Logs y Monitoreo
- 📊 Logs disponibles en Render dashboard
- 🔍 GitHub Actions logs para pipeline
- 📈 Monitoring automático de Render

### Rollback
- 🔄 Render mantiene deploys anteriores
- ⏮️ Rollback disponible desde dashboard
- 🔄 Re-deploy desde commit específico

---

## 📞 TROUBLESHOOTING

### Deploy No Se Activa
1. Verificar auto-deploy en Render
2. Verificar rama configurada (main)
3. Verificar webhooks en GitHub

### Build Fails
1. Revisar requirements.txt
2. Verificar build.sh
3. Revisar logs de Render

### App No Funciona Post-Deploy
1. Verificar variables de entorno
2. Revisar migraciones
3. Verificar static files

---

**Configurado el**: 12 de agosto de 2025  
**Estado**: ✅ Listo para auto-deploy  
**Próximo paso**: Hacer commit y verificar que funcione
