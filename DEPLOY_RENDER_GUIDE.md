# 🚀 Guía de Despliegue en Render.com - ABC Pet

## 📋 Resumen del Proyecto

ABC Pet es una plataforma completa para servicios de cuidado de mascotas con un **sistema de wallet profesional** integrado con Transbank SDK 4.0.0 para procesamiento de pagos en Chile.

### ✨ Características Principales
- 🏠 **Registro de Hosts** con verificación de identidad
- 🐕 **Registro de Mascotas** con album de fotos
- 💳 **Sistema de Wallet Profesional** estilo Airbnb
- 💰 **Integración con Transbank** para pagos seguros
- 🎫 **Sistema de Tickets de Soporte**
- 📱 **Diseño Responsive** con Font Awesome
- 🔐 **Autenticación completa** con perfiles de usuario

---

## 🛠️ Configuración en Render.com

### Paso 1: Crear Servicio Web

1. **Ir a [Render.com](https://render.com)** y crear cuenta
2. **Conectar GitHub** y seleccionar el repositorio `abcpet-org/abcpet`
3. **Configurar el servicio**:
   - **Name**: `abcpet-production`
   - **Environment**: `Python 3`
   - **Build Command**: `./build.sh`
   - **Start Command**: `gunicorn abcpet_project.wsgi:application`
   - **Python Version**: `3.11.0`

### Paso 2: Configurar Base de Datos PostgreSQL

1. **Crear PostgreSQL Database**:
   - **Name**: `abcpet-db`
   - **Database Name**: `abcpet`
   - **User**: `abcpet_user`
   - **Region**: Misma que el servicio web

### Paso 3: Variables de Entorno

Configurar estas variables en Render Dashboard:

```bash
# 🔐 Configuración Principal
DEBUG=False
SECRET_KEY=[Auto-generado por Render]
DATABASE_URL=[Auto-conectado desde PostgreSQL]

# 🌐 Configuración de Dominio
RENDER_EXTERNAL_HOSTNAME=[auto-asignado].onrender.com

# 💳 Configuración Transbank (PRODUCCIÓN)
TRANSBANK_ENVIRONMENT=production
TRANSBANK_COMMERCE_CODE=tu_codigo_comercio_produccion
TRANSBANK_API_KEY=tu_api_key_produccion

# 💳 Configuración Transbank (PRODUCCIÓN OFICIAL) - Credenciales recibidas 12/08/2025
TRANSBANK_ENVIRONMENT=production
TRANSBANK_COMMERCE_CODE=597052998672
TRANSBANK_API_KEY=fe41c6f9-0541-452e-8977-81e38d22d051

# 📧 Configuración Email (Opcional)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=tu_email@gmail.com
EMAIL_HOST_PASSWORD=tu_app_password
EMAIL_USE_TLS=True

# 📁 Configuración Media/Static
STATIC_ROOT=/opt/render/project/src/staticfiles
MEDIA_ROOT=/opt/render/project/src/media
```

### Paso 4: Configuración de Dominio Personalizado (Opcional)

1. **En Dashboard de Render**:
   - Settings → Custom Domains
   - Agregar: `abcpet.cl` y `www.abcpet.cl`
   - Configurar DNS según instrucciones de Render

---

## 🎯 URLs del Sistema Desplegado

Una vez desplegado, tendrás acceso a:

```bash
# 🏠 Páginas Principales
https://[tu-app].onrender.com/                    # Página Principal
https://[tu-app].onrender.com/dashboard/          # Dashboard Usuario
https://[tu-app].onrender.com/admin/              # Panel Administrativo

# 💳 Sistema de Wallet
https://[tu-app].onrender.com/wallet/             # Dashboard Wallet
https://[tu-app].onrender.com/wallet/purchase/    # Comprar Créditos
https://[tu-app].onrender.com/wallet/history/     # Historial Transacciones

# 🐕 Gestión de Mascotas
https://[tu-app].onrender.com/register-pet/       # Registrar Mascota
https://[tu-app].onrender.com/my-pets/            # Mis Mascotas

# 🏠 Gestión de Hosts
https://[tu-app].onrender.com/register-host/      # Registro Host
https://[tu-app].onrender.com/host-dashboard/     # Dashboard Host

# 🎫 Sistema de Soporte
https://[tu-app].onrender.com/support/            # Crear Ticket
https://[tu-app].onrender.com/my-tickets/         # Mis Tickets
```

---

## 💾 Datos Iniciales Configurados

El script `build.sh` configura automáticamente:

### 🏦 Paquetes de Créditos
- **Básico**: 100 créditos - $9.990
- **Popular**: 250 créditos + 25 bonus - $19.990
- **Premium**: 500 créditos + 75 bonus - $34.990
- **Familiar**: 1000 créditos + 200 bonus - $59.990
- **Empresarial**: 2500 créditos + 500 bonus - $119.990

### 🎫 Códigos Promocionales
- **BIENVENIDO25**: 25% descuento (mín. $10.000)
- **AHORRA5000**: $5.000 descuento (mín. $20.000)
- **BONUS50**: 50 créditos bonus (mín. $15.000)
- **DESCUENTO15**: 15% descuento (mín. $8.000)
- **REGALO100**: 100 créditos bonus (mín. $30.000)

### 👤 Usuario Administrador
- **Usuario**: `admin`
- **Email**: `admin@abcpet.cl`
- **Contraseña**: `AdminABC2025!`

---

## 🔧 Configuración de Transbank

### ❌ CÓDIGO OBSOLETO (NO USAR):
```python
# CÓDIGO TESTING OBSOLETO - NO USAR EN PRODUCCIÓN
TRANSBANK_ENVIRONMENT=test
TRANSBANK_COMMERCE_CODE=597055555532  # ❌ CÓDIGO OBSOLETO
TRANSBANK_API_KEY=579B532A7440BB0C9079DED94D31EA1615BACEB56610332264630D42D0A36B1C  # ❌ API KEY OBSOLETA
```

### ✅ CREDENCIALES OFICIALES DE PRODUCCIÓN (USAR ESTAS):
```python
# CREDENCIALES OFICIALES RECIBIDAS 12/08/2025
TRANSBANK_ENVIRONMENT=production
TRANSBANK_COMMERCE_CODE=597052998672
TRANSBANK_API_KEY=fe41c6f9-0541-452e-8977-81e38d22d051
```

**⚠️ Importante**: Para producción debes:
1. Obtener credenciales reales de Transbank
2. Configurar certificados SSL válidos
3. Cambiar `TRANSBANK_ENVIRONMENT=production`

---

## 🚨 Checklist de Despliegue

### ✅ Pre-Despliegue
- [x] Código subido a GitHub
- [x] Archivos de configuración creados
- [x] Variables de entorno documentadas
- [x] Script de build configurado

### 🔄 Durante el Despliegue
- [ ] Servicio web creado en Render
- [ ] Base de datos PostgreSQL configurada
- [ ] Variables de entorno establecidas
- [ ] Build exitoso completado

### ✅ Post-Despliegue
- [ ] Sitio web accesible
- [ ] Panel admin funcionando
- [ ] Sistema de wallet operativo
- [ ] Pagos de prueba funcionando
- [ ] URLs principales verificadas

---

## 🐛 Troubleshooting

### Error de Static Files
```bash
# Verificar en logs de Render:
python manage.py collectstatic --no-input
```

### Error de Base de Datos
```bash
# Verificar migración:
python manage.py migrate
```

### Error de Transbank
```bash
# Verificar variables de entorno:
echo $TRANSBANK_ENVIRONMENT
echo $TRANSBANK_COMMERCE_CODE
```

---

## 📞 Soporte

- **Documentación**: Ver archivos en `/docs/`
- **Logs**: Disponibles en Dashboard de Render
- **Issues**: Crear en repositorio GitHub

---

## 🎉 ¡Listo para Producción!

Tu plataforma ABC Pet está ahora configurada profesionalmente con:
- ✅ **Sistema de pagos seguro** con Transbank
- ✅ **Wallet profesional** estilo Airbnb  
- ✅ **Base de datos PostgreSQL** escalable
- ✅ **Hosting profesional** en Render
- ✅ **Variables de entorno** seguras
- ✅ **Dominio personalizable**

**¡Tu startup está lista para recibir usuarios y procesar pagos reales!** 🚀
