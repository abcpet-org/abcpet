# 💳 Sistema de Monedero Profesional ABC Pet

## 🚀 Descripción del Sistema

Hemos implementado un sistema de monedero digital completo y profesional para ABC Pet, inspirado en las mejores prácticas de plataformas como Airbnb. El sistema incluye:

### ✨ Características Principales

- **💰 Compra de Créditos**: Paquetes optimizados con bonus y descuentos
- **🏦 Integración Transbank**: Pagos seguros con tarjetas de crédito/débito
- **🎁 Códigos Promocionales**: Sistema completo de descuentos y bonus
- **📊 Dashboard Avanzado**: Interfaz moderna y estadísticas detalladas
- **📱 Responsive Design**: Optimizado para móviles y desktop
- **🔒 Seguridad**: Encriptación SSL y validaciones robustas
- **📈 Analytics**: Seguimiento de transacciones y uso

## 🛠️ Instalación y Configuración

### 1. Instalar Dependencias

```bash
# En tu entorno virtual activado
pip install -r requirements.txt
```

### 2. Crear y Aplicar Migraciones

```bash
# Crear migraciones para los nuevos modelos
python manage.py makemigrations abcpet_app --name wallet_system

# Aplicar migraciones
python manage.py migrate
```

### 3. Configurar Datos Iniciales

```bash
# Configurar paquetes de créditos y códigos promocionales
python manage.py setup_wallet

# Para ambiente de producción (opcional)
python manage.py setup_wallet --production
```

### 4. Configuración de URLs

Las URLs del monedero ya están incluidas en `abcpet_app/urls.py`:

```python
# Sistema de Monedero Avanzado - URLs
path('wallet/', include('abcpet_app.wallet_urls')),
```

## 🎯 URLs Disponibles

| URL | Descripción |
|-----|-------------|
| `/wallet/` | Dashboard principal del monedero |
| `/wallet/purchase/` | Compra de créditos |
| `/wallet/payment-return/` | Retorno desde Transbank |
| `/wallet/transactions/` | Historial de transacciones |
| `/wallet/settings/` | Configuraciones del monedero |
| `/wallet/api/balance/` | API para consultar saldo |

## 💳 Configuración de Transbank

### ✅ CREDENCIALES OFICIALES DE PRODUCCIÓN (ACTIVAS)
**📧 Recibidas el 12/08/2025 de Transbank para SERVICIOS ABCPET**
- **Tbk-Api-Key-Id (Código de Comercio)**: `597052998672` ✅ OFICIAL
- **Tbk-Api-Key-Secret**: `fe41c6f9-0541-452e-8977-81e38d22d051` ✅ OFICIAL

### ❌ Credenciales Obsoletas (NO USAR)
- **API Key OBSOLETA**: `579B532A7440BB0C9079DED94D31EA1615BACEB56610332264630D42D0A36B1C` ❌ NO USAR

### 🚀 Estado Actual
**✅ PRODUCCIÓN OFICIAL ACTIVADA** - Lista para transacciones reales

### Actualizar configuración
Para aplicar la configuración correcta, ejecuta:

```bash
python manage.py setup_wallet --production
```

**⚠️ IMPORTANTE**: En producción debes:
1. Obtener tu código de comercio real de Transbank
2. Configurar tu API Key de producción
3. Actualizar la URL de retorno en `services.py`
4. Configurar HTTPS en tu servidor

## 🎁 Códigos Promocionales Incluidos

El sistema viene con códigos promocionales de ejemplo:

| Código | Descripción | Descuento |
|--------|-------------|-----------|
| `BIENVENIDO` | Código de bienvenida | 10% |
| `PRIMERAVEZ` | Primera compra | 5 créditos bonus |
| `DESCUENTO5K` | Descuento fijo | $5.000 |
| `VERANO2025` | Promoción de verano | 15% |
| `AMIGO10` | Referido de amigo | 10 créditos bonus |

## 💰 Paquetes de Créditos

| Paquete | Créditos Base | Bonus | Precio | Total |
|---------|---------------|-------|--------|-------|
| Básico | 10 | 0 | $5.000 | 10 |
| Estándar | 25 | 5 | $10.000 | 30 |
| Premium | 50 | 15 | $18.000 | 65 |
| Familiar | 100 | 35 | $30.000 | 135 |
| VIP | 200 | 80 | $50.000 | 280 |

## 🎨 Características de Diseño

### Colores del Sistema
- **Primario**: `#E53935` (Rojo ABC Pet)
- **Secundario**: `#4B0082` (Púrpura)
- **Éxito**: `#4CAF50` (Verde)
- **Advertencia**: `#FF9800` (Naranja)

### Componentes UI
- **Cards con sombras suaves** y animaciones
- **Botones con gradientes** y efectos hover
- **Iconografía consistente** con Font Awesome
- **Responsive design** mobile-first
- **Animaciones fluidas** para mejor UX

## 🔧 Arquitectura del Sistema

### Modelos Principales

1. **TransbankConfig**: Configuración de Transbank
2. **WalletTransaction**: Transacciones del monedero
3. **CreditPackage**: Paquetes de créditos
4. **PromoCode**: Códigos promocionales
5. **UserWalletExtended**: Estadísticas avanzadas

### Servicios

1. **TransbankService**: Manejo de pagos
2. **WalletService**: Operaciones del monedero

### Vistas

1. **wallet_dashboard**: Dashboard principal
2. **purchase_credits**: Compra de créditos
3. **payment_return**: Manejo de respuestas de pago
4. **transaction_history**: Historial
5. **wallet_settings**: Configuraciones

## 🔒 Seguridad

- **Validación de transacciones** con Transbank
- **Tokens únicos** para cada transacción
- **Cifrado de datos sensibles**
- **Validaciones del lado del servidor**
- **Protección CSRF** en formularios
- **Sanitización de inputs**

## 📱 Integración con Reservas

Para integrar el monedero con el sistema de reservas:

```python
from abcpet_app.services import WalletService

# Verificar si el usuario puede pagar
can_afford = WalletService.can_afford(user, reservation_cost)

# Deducir créditos
success, transaction = WalletService.deduct_credits(
    user=user,
    amount=reservation_cost,
    description=f"Reserva para {pet_name}"
)
```

## 🚀 Mejoras Futuras

- [ ] **Recarga automática** cuando el saldo es bajo
- [ ] **Programa de referidos** con bonificaciones
- [ ] **Subscripciones mensuales** con descuentos
- [ ] **Integración con otras pasarelas** de pago
- [ ] **Notificaciones push** para transacciones
- [ ] **Export de historial** a PDF/Excel
- [ ] **Dashboard de analytics** para administradores

## 🐛 Troubleshooting

### Error: "No module named 'transbank'"
```bash
pip install transbank-sdk==4.0.0
```

### Error de migración
```bash
python manage.py makemigrations abcpet_app
python manage.py migrate
```

### Error de configuración Transbank
Verifica que la configuración en `TransbankConfig` sea correcta para tu ambiente.

## 📞 Soporte

Para soporte técnico:
- **Email**: soporte@abcpet.com
- **Teléfono**: +56 2 1234 5678
- **Documentación**: [Transbank Developers](https://www.transbankdevelopers.cl/)

---

## 🎉 ¡Listo para Usar!

Tu sistema de monedero está configurado y listo para usar. Los usuarios pueden:

1. **Ver su saldo** en el dashboard
2. **Comprar créditos** con tarjetas
3. **Aplicar códigos promocionales**
4. **Ver historial de transacciones**
5. **Configurar preferencias**

¡Disfruta de tu nuevo sistema de monedero profesional! 🚀
