import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('tienda', '0002_taqueria'),
    ]

    operations = [
        migrations.AddField(
            model_name='producto',
            name='foto_version',
            field=models.PositiveBigIntegerField(default=0),
        ),
        migrations.CreateModel(
            name='FotoProducto',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('imagen', models.BinaryField()),
                ('producto', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='foto', to='tienda.producto')),
            ],
            options={
                'verbose_name': 'Foto de producto',
                'verbose_name_plural': 'Fotos de productos',
            },
        ),
    ]
