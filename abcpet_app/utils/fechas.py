MESES = ('enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre',
         'octubre', 'noviembre', 'diciembre')
DIAS = ('lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo')


def fecha_larga(d):
    """'Jueves 21 de noviembre de 2026' (sin depender del idioma del servidor)."""
    if not d:
        return ''
    return f'{DIAS[d.weekday()].capitalize()} {d.day} de {MESES[d.month - 1]} de {d.year}'
