from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('host_registration', '0019_solicitudreserva_cliente_escribiendo_at_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='verificacionhost',
            name='hogar_certificado_veterinaria',
            field=models.BooleanField(default=False, verbose_name='Hogar certificado por veterinaria'),
        ),
        migrations.AddField(
            model_name='verificacionhost',
            name='veterinaria_certificadora',
            field=models.CharField(blank=True, max_length=150, verbose_name='Veterinaria que certificó'),
        ),
        migrations.AddField(
            model_name='verificacionhost',
            name='fecha_certificacion_hogar',
            field=models.DateField(blank=True, null=True, verbose_name='Fecha de certificación del hogar'),
        ),
    ]
