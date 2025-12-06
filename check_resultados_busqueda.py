#!/usr/bin/env python
"""
Script para revisar la página de resultados_busqueda
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abcpet_project.settings')
django.setup()

from abcpet_app.host_registration.models import (
    ProgresoRegistroHost,
    InformacionBasicaHost,
    FotoGaleriaHost,
    ConfiguracionHospedaje,
    ConfiguracionCuidadoCasa,
    ConfiguracionVisitas,
    ConfiguracionGuarderia,
    ConfiguracionPaseos,
    ConfiguracionEntrenamiento
)
from django.contrib.auth.models import User

print("=" * 80)
print("DIAGNÓSTICO: Resultados de Búsqueda")
print("=" * 80)

# 1. Verificar SuperAmigos aprobados
print("\n1. SuperAmigos Aprobados:")
print("-" * 80)
aprobados = ProgresoRegistroHost.objects.filter(estado_actual='aprobado')
print(f"Total de SuperAmigos aprobados: {aprobados.count()}")

if aprobados.count() == 0:
    print("\n⚠️  NO HAY SUPERAMIGOS APROBADOS")
    print("   La página de resultados_busqueda estará vacía porque no hay hosts aprobados.")
    print("\n   Verificando todos los estados disponibles:")
    todos_estados = ProgresoRegistroHost.objects.values_list('estado_actual', flat=True).distinct()
    for estado in todos_estados:
        count = ProgresoRegistroHost.objects.filter(estado_actual=estado).count()
        print(f"   - {estado}: {count}")
else:
    print()
    for prog in aprobados:
        print(f"\n  Usuario: {prog.user.username} ({prog.user.get_full_name()})")
        print(f"  Email: {prog.user.email}")
        print(f"  Estado: {prog.estado_actual}")
        
        # Verificar información básica
        try:
            info = InformacionBasicaHost.objects.get(user=prog.user)
            print(f"  ✅ Información Básica:")
            print(f"     - Comuna: {info.comuna}")
            print(f"     - Región: {info.region}")
            print(f"     - Título: {info.titulo_perfil}")
            print(f"     - Años experiencia: {info.anos_experiencia}")
        except InformacionBasicaHost.DoesNotExist:
            print(f"  ❌ NO tiene InformacionBasicaHost")
        
        # Verificar fotos
        fotos = FotoGaleriaHost.objects.filter(user=prog.user)
        foto_principal = FotoGaleriaHost.objects.filter(user=prog.user, es_foto_principal=True).first()
        print(f"  {'✅' if fotos.exists() else '❌'} Fotos: {fotos.count()}")
        if foto_principal:
            print(f"     - Foto principal: {foto_principal.imagen.url}")
        
        # Verificar servicios
        print(f"  Servicios activos:")
        if prog.servicio_hospedaje:
            try:
                config = ConfiguracionHospedaje.objects.get(user=prog.user)
                print(f"     ✅ Hospedaje: ${config.tarifa_base_noche}/noche")
            except ConfiguracionHospedaje.DoesNotExist:
                print(f"     ⚠️  Hospedaje activado pero sin configuración")
        
        if prog.servicio_cuidado_casa:
            try:
                config = ConfiguracionCuidadoCasa.objects.get(user=prog.user)
                print(f"     ✅ Cuidado en Casa: ${config.tarifa_base_noche}/noche")
            except ConfiguracionCuidadoCasa.DoesNotExist:
                print(f"     ⚠️  Cuidado en Casa activado pero sin configuración")
        
        if prog.servicio_visitas:
            try:
                config = ConfiguracionVisitas.objects.get(user=prog.user)
                print(f"     ✅ Visitas: ${config.tarifa_por_visita}/visita")
            except ConfiguracionVisitas.DoesNotExist:
                print(f"     ⚠️  Visitas activado pero sin configuración")
        
        if prog.servicio_guarderia:
            try:
                config = ConfiguracionGuarderia.objects.get(user=prog.user)
                print(f"     ✅ Guardería: ${config.tarifa_base_dia}/día")
            except ConfiguracionGuarderia.DoesNotExist:
                print(f"     ⚠️  Guardería activado pero sin configuración")
        
        if prog.servicio_paseos:
            try:
                config = ConfiguracionPaseos.objects.get(user=prog.user)
                print(f"     ✅ Paseos: ${config.tarifa_base_paseo}/paseo")
            except ConfiguracionPaseos.DoesNotExist:
                print(f"     ⚠️  Paseos activado pero sin configuración")
        
        if prog.servicio_entrenamiento:
            try:
                config = ConfiguracionEntrenamiento.objects.get(user=prog.user)
                print(f"     ✅ Entrenamiento: ${config.tarifa_base_sesion}/sesión")
            except ConfiguracionEntrenamiento.DoesNotExist:
                print(f"     ⚠️  Entrenamiento activado pero sin configuración")

# 2. Verificar todos los progresos de registro
print("\n" + "=" * 80)
print("2. Todos los Progresos de Registro:")
print("-" * 80)
todos_progresos = ProgresoRegistroHost.objects.all()
print(f"Total de registros: {todos_progresos.count()}")
estados = {}
for prog in todos_progresos:
    estado = prog.estado_actual
    estados[estado] = estados.get(estado, 0) + 1

for estado, count in estados.items():
    print(f"  - {estado}: {count}")

# 3. Recomendaciones
print("\n" + "=" * 80)
print("3. Recomendaciones:")
print("-" * 80)
if aprobados.count() == 0:
    print("  ⚠️  Para ver resultados en la página de búsqueda, necesitas:")
    print("     1. Crear usuarios host")
    print("     2. Completar el registro de host")
    print("     3. Aprobar el registro (cambiar estado a 'aprobado')")
    print("\n  Script sugerido: create_superadmin_dashboard.py")
else:
    print("  ✅ Hay SuperAmigos aprobados")
    print("  ✅ La página debería mostrar resultados")
    
    # Verificar si falta información
    faltan_fotos = 0
    falta_info = 0
    for prog in aprobados:
        if not FotoGaleriaHost.objects.filter(user=prog.user).exists():
            faltan_fotos += 1
        try:
            InformacionBasicaHost.objects.get(user=prog.user)
        except InformacionBasicaHost.DoesNotExist:
            falta_info += 1
    
    if faltan_fotos > 0:
        print(f"\n  ⚠️  {faltan_fotos} SuperAmigo(s) sin fotos")
    if falta_info > 0:
        print(f"  ⚠️  {falta_info} SuperAmigo(s) sin información básica")

print("\n" + "=" * 80)
print("Fin del diagnóstico")
print("=" * 80)
