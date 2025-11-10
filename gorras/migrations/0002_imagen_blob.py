"""Add imagen_blob and imagen_mime fields to Gorra

Generated migration to store images in DB as base64 strings.
"""
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('gorras', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='gorra',
            name='imagen_blob',
            field=models.TextField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='gorra',
            name='imagen_mime',
            field=models.CharField(blank=True, max_length=50, null=True),
        ),
    ]
