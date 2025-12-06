# ✅ AWS S3 Configuración Completa

## 🎯 Problema Resuelto
**Antes:** Cada vez que hacías un deploy en Render, todas las fotos se borraban porque Render usa un sistema de archivos efímero (temporal).

**Ahora:** Todas las fotos se guardan en AWS S3, un almacenamiento permanente en la nube. Las fotos **nunca se borrarán** al hacer deploy.

---

## 📦 Lo que se ha configurado

### 1. ✅ AWS S3 Bucket Creado
- **Nombre:** `abcpet`
- **Región:** `us-east-1` (Virginia del Norte)
- **Acceso público:** Configurado para lectura pública de imágenes
- **Política del bucket:** Permite acceso público a los archivos

### 2. ✅ Usuario IAM Creado
- **Usuario:** `abcpet-s3-user`
- **Permisos:** Acceso completo a S3
- **Credenciales:** ⚠️ GUARDADAS DE FORMA SEGURA (no compartir públicamente)

### 3. ✅ Paquetes Python Instalados
- `boto3==1.35.95` (SDK de AWS para Python)
- `django-storages==1.14.4` (Integración de Django con servicios de almacenamiento en la nube)

### 4. ✅ Django Configurado
- Agregado `storages` a `INSTALLED_APPS`
- Configuración de S3 añadida en `settings.py`
- Sistema con flag `USE_S3` para alternar entre local y S3

---

## 🚀 Paso 3: Configurar Variables de Entorno en Render

Ahora debes agregar las credenciales de AWS en el dashboard de Render:

### Accede a tu servicio en Render:
1. Ve a https://dashboard.render.com
2. Selecciona tu servicio `abcpet`
3. Ve a la pestaña **"Environment"** en el menú lateral

### Agrega estas variables de entorno:

⚠️ **IMPORTANTE:** Usa las credenciales que guardaste al crear el usuario IAM

| Variable | Valor |
|----------|-------|
| `USE_S3` | `True` |
| `AWS_ACCESS_KEY_ID` | `Tu Access Key ID de AWS` |
| `AWS_SECRET_ACCESS_KEY` | `Tu Secret Access Key de AWS` |
| `AWS_STORAGE_BUCKET_NAME` | `abcpet` |
| `AWS_S3_REGION_NAME` | `us-east-1` |

### Pasos en Render:
1. Click en **"Add Environment Variable"**
2. Ingresa el **Key** (nombre de la variable)
3. Ingresa el **Value** (valor de la variable)
4. Click en **"Save Changes"**
5. Repite para cada una de las 5 variables

⚠️ **IMPORTANTE:** Después de agregar todas las variables, Render hará un redeploy automático.

---

## 🧪 Paso 4: Probar Localmente (Opcional)

Si quieres probar que S3 funciona antes de hacer deploy:

```bash
# En tu terminal, establece las variables de entorno temporalmente:
export USE_S3=True
export AWS_ACCESS_KEY_ID=TU_ACCESS_KEY_ID_AQUI
export AWS_SECRET_ACCESS_KEY=TU_SECRET_ACCESS_KEY_AQUI
export AWS_STORAGE_BUCKET_NAME=abcpet
export AWS_S3_REGION_NAME=us-east-1

# Ejecuta el servidor:
python manage.py runserver
```

Luego:
1. Ve a tu perfil
2. Sube una foto
3. Ve a tu bucket S3 en AWS: https://s3.console.aws.amazon.com/s3/buckets/abcpet
4. Verifica que la foto aparezca en la carpeta `media/`

---

## 📤 Paso 5: Deploy a Producción

Una vez que hayas configurado las variables en Render:

```bash
# Hacer commit de los cambios:
git add .
git commit -m "feat: Integración con AWS S3 para almacenamiento persistente de archivos"
git push origin main
```

Render detectará el cambio y hará un deploy automático con la nueva configuración.

---

## ✨ ¿Cómo funciona ahora?

### Cuando un usuario sube una foto:

1. **Antes (Render local):**
   ```
   Usuario sube foto → Django guarda en /media/ → Deploy → ❌ Foto borrada
   ```

2. **Ahora (AWS S3):**
   ```
   Usuario sube foto → Django guarda en S3 → Deploy → ✅ Foto permanece en S3
   ```

### URLs de las fotos:

- **Antes:** `https://abcpet.co/media/profile_photos/foto.jpg`
- **Ahora:** `https://abcpet.s3.us-east-1.amazonaws.com/media/profile_photos/foto.jpg`

Django automáticamente usará las URLs de S3 cuando `USE_S3=True`.

---

## 🔍 Verificación Final

Después del deploy en producción:

1. Ve a https://abcpet.co
2. Inicia sesión
3. Sube una foto de perfil
4. Haz otro deploy (commit cualquier cambio)
5. Verifica que la foto **sigue ahí** ✅

---

## 💰 Costos de AWS S3

AWS S3 tiene una capa gratuita muy generosa:

- **Almacenamiento:** Primeros 5 GB gratis al mes
- **Transferencia:** 20,000 solicitudes GET gratis al mes
- **Subidas:** 2,000 solicitudes PUT gratis al mes

Para un sitio como abcpet, probablemente te mantendrás dentro de la capa gratuita por bastante tiempo.

---

## 📝 Notas Importantes

1. **Seguridad:** Las credenciales están en variables de entorno (no en el código), esto es correcto.

2. **Backup:** Todos tus archivos ahora están en S3, que tiene alta disponibilidad y durabilidad (99.999999999%).

3. **Migración de fotos antiguas:** Si tenías fotos antes, necesitarías subirlas manualmente a S3. Las nuevas fotos se guardarán automáticamente en S3.

4. **Desarrollo local:** Por defecto, localmente seguirás usando almacenamiento local a menos que configures las variables de entorno `USE_S3=True`.

---

## 🎉 ¡Listo!

Una vez que configures las variables en Render y hagas el deploy, **nunca más perderás las fotos** al hacer deploy. 🚀

Si tienes algún problema, revisa los logs de Render para ver mensajes de error relacionados con S3.
