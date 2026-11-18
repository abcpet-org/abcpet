import datetime

from django import forms

from .models import Mascota

OPCIONALES = ('sobre_tu_mascota', 'algo_mas_ninera_deba_saber', 'informacion_veterinaria', 'medicamentos',
              'detalles_medicacion', 'proveedor_seguro_mascotas', 'nivel_energia', 'puede_dejar_solo',
              'horario_alimentacion')
MAX_FOTOS = 6
MAX_MB = 8


class MascotaWizardForm(forms.ModelForm):
    """Alta y edición de mascotas en pocos pasos. Lo indispensable es obligatorio; el resto suma
    información útil para el SuperAmigo y trae valores sugeridos."""

    class Meta:
        model = Mascota
        fields = ['tipo_mascota', 'nombre_mascota', 'raza', 'sexo', 'fecha_adopcion_nacimiento', 'peso',
                  'esterilizado_castrado', 'con_microchip', 'amigable_con_ninos', 'amigable_con_perros',
                  'nivel_energia', 'horario_alimentacion', 'puede_dejar_solo', 'sobre_tu_mascota',
                  'consume_medicacion', 'medicamentos', 'detalles_medicacion', 'algo_mas_ninera_deba_saber',
                  'informacion_veterinaria', 'proveedor_seguro_mascotas']
        error_messages = {
            'tipo_mascota': {'required': '¿Es perro o gato?'},
            'nombre_mascota': {'required': '¿Cómo se llama?'},
            'raza': {'required': 'Indica la raza (o "Mestizo").'},
            'sexo': {'required': '¿Macho o hembra?'},
            'fecha_adopcion_nacimiento': {'required': 'Indica una fecha aproximada.', 'invalid': 'Revisa la fecha.'},
            'peso': {'required': 'Indica un peso aproximado.', 'invalid': 'Escribe el peso en kilos, por ejemplo 12,5.'},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in OPCIONALES:
            self.fields[f].required = False

    def clean_nombre_mascota(self):
        return (self.cleaned_data.get('nombre_mascota') or '').strip()[:60]

    def clean_raza(self):
        raza = (self.cleaned_data.get('raza') or '').strip()
        if raza.lower().startswith('selecciona') or raza.lower().startswith('seleciona'):
            raise forms.ValidationError('Indica la raza (o "Mestizo").')
        return raza[:120]

    def clean_fecha_adopcion_nacimiento(self):
        f = self.cleaned_data.get('fecha_adopcion_nacimiento')
        hoy = datetime.date.today()
        if f and f > hoy:
            raise forms.ValidationError('La fecha no puede estar en el futuro.')
        if f and f.year < hoy.year - 35:
            raise forms.ValidationError('Revisa el año, parece muy antiguo.')
        return f

    def clean_peso(self):
        p = self.cleaned_data.get('peso')
        if p is not None and not (0 < p <= 120):
            raise forms.ValidationError('El peso debe estar entre 0,1 y 120 kg.')
        return p

    def save(self, commit=True):
        m = super().save(commit=False)
        hoy = datetime.date.today()
        f = m.fecha_adopcion_nacimiento
        m.edad = max(0, hoy.year - f.year - ((hoy.month, hoy.day) < (f.month, f.day))) if f else 0
        m.nivel_energia = m.nivel_energia or 'Medio'
        m.puede_dejar_solo = m.puede_dejar_solo or '2_4_horas'
        if not m.horario_alimentacion:
            m.horario_alimentacion = ['Manana', 'Noche']
        for campo in ('sobre_tu_mascota', 'algo_mas_ninera_deba_saber', 'informacion_veterinaria',
                      'medicamentos', 'proveedor_seguro_mascotas'):
            setattr(m, campo, (getattr(m, campo) or '').strip())
        if not m.consume_medicacion:
            m.medicamentos = ''
            m.detalles_medicacion = ''
        if commit:
            m.save()
        return m


def validar_fotos(archivos, ya_tiene=0):
    """Devuelve (fotos_validas, error)."""
    archivos = [a for a in archivos if a]
    if len(archivos) + ya_tiene > MAX_FOTOS:
        return [], f'Puedes tener hasta {MAX_FOTOS} fotos por mascota.'
    for a in archivos:
        if not (getattr(a, 'content_type', '') or '').startswith('image/'):
            return [], f'"{a.name}" no es una imagen.'
        if a.size > MAX_MB * 1024 * 1024:
            return [], f'"{a.name}" pesa más de {MAX_MB} MB.'
    return archivos, None
