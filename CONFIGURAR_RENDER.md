# 🚀 Configuración de Variables de Entorno en Render

Para que el **Agente de IA ABCPet** funcione en producción, debes configurar la variable de entorno `GEMINI_API_KEY` en Render.

## 📋 Pasos para Configurar en Render

### 1️⃣ Accede a Render Dashboard
- Ve a: https://dashboard.render.com
- Inicia sesión con tu cuenta

### 2️⃣ Selecciona tu Servicio
- Busca y haz clic en **"abcpet"** (tu Web Service)

### 3️⃣ Ve a Environment
- En el menú lateral izquierdo, haz clic en **"Environment"**

### 4️⃣ Agrega la Variable de Entorno
Haz clic en **"Add Environment Variable"** y agrega:

**Variable 1: GEMINI_API_KEY**
```
Key:   GEMINI_API_KEY
Value: <tu clave de Gemini, solo en las variables de entorno del servidor>
```

### 5️⃣ Guarda los Cambios
- Haz clic en **"Save Changes"**
- Render **reiniciará automáticamente** el servicio con la nueva configuración

---

## ✅ Variables de Entorno Recomendadas

Si aún no las tienes configuradas, agrega también estas variables:

### Transbank (Pagos)
```
Key:   TRANSBANK_COMMERCE_CODE
Value: 597055555532

Key:   TRANSBANK_API_KEY
Value: 579B532A7440BB0C9079DED94D31EA1615BACEB56610332264630D42D0A36B1C
```

### Django Secret Key (Seguridad)
```
Key:   SECRET_KEY
Value: [genera una clave segura con: python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"]
```

---

## 🧪 Verificar que Funciona

Una vez configurado y desplegado:

1. Ve a tu sitio: https://abcpet.onrender.com
2. Inicia sesión
3. Ve al **Dashboard**
4. Haz clic en el botón **"IA ABCPet"** en el menú
5. Escribe un mensaje de prueba: "Hola, ¿cómo funciona ABCPet?"

Si el agente responde correctamente, ¡todo está funcionando! 🎉

---

## 🔍 Troubleshooting

**Si el chat no funciona:**

1. Verifica que la variable `GEMINI_API_KEY` esté configurada en Render
2. Revisa los logs en Render Dashboard → Logs
3. Busca errores relacionados con "Gemini" o "AI"
4. Asegúrate de que el servicio se reinició después de agregar la variable

**Comando para probar localmente:**
```bash
cd /Users/peterfulle/Desktop/abcpet
python test_gemini_api.py
```

---

## 📝 Notas de Seguridad

⚠️ **IMPORTANTE**: 
- Nunca compartas tu `GEMINI_API_KEY` públicamente
- No la subas a GitHub en archivos como `settings.py`
- Usa siempre variables de entorno para claves sensibles
- El archivo `.env.example` documenta las variables pero NO contiene valores reales

✅ **Buena práctica**: El código ahora usa `os.environ.get('GEMINI_API_KEY')` para leer de variables de entorno.
