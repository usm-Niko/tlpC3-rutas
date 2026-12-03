from rest_framework import serializers

from .models import Experiencia


class ExperienciaPublicaSerializer(serializers.ModelSerializer):
    """Define qué datos de una experiencia aparecen en el JSON público."""

    categorias = serializers.StringRelatedField(many=True)
    cupos_disponibles = serializers.IntegerField(read_only=True)
    imagen = serializers.SerializerMethodField()

    def get_imagen(self, experiencia):
        url = experiencia.url_imagen
        request = self.context.get("request")
        return request.build_absolute_uri(url) if request and url else url

    class Meta:
        model = Experiencia
        fields = (
            "id",
            "nombre",
            "descripcion",
            "ubicacion",
            "latitud",
            "longitud",
            "imagen",
            "fecha",
            "duracion_minutos",
            "precio_por_persona",
            "capacidad_maxima",
            "cupos_disponibles",
            "categorias",
        )
