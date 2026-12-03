from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("turismo", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="experiencia",
            name="imagen_local",
            field=models.CharField(blank=True, editable=False, max_length=100),
        ),
        migrations.AlterField(
            model_name="experiencia",
            name="imagen",
            field=models.URLField(
                blank=True,
                help_text="URL pública de la imagen. Los tours demo ya traen una foto.",
            ),
        ),
    ]
