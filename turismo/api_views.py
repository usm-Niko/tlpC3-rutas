"""Vistas de la API pública en JSON."""
from django.shortcuts import get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Experiencia
from .serializers import ExperienciaPublicaSerializer


class SoloGETAPIView(APIView):
    """Permite consultar sin iniciar sesión. Los demás métodos devuelven 405."""

    permission_classes = [AllowAny]
    authentication_classes = []
    http_method_names = ["get"]


class ExperienciaListaAPIView(SoloGETAPIView):
    def get(self, request):
        experiencias = Experiencia.objects.filter(publicada=True).prefetch_related("categorias")
        categoria_id = request.query_params.get("categoria")

        if categoria_id:
            try:
                categoria_id = int(categoria_id)
            except ValueError:
                return Response([])
            experiencias = experiencias.filter(categorias__id=categoria_id).distinct()

        serializer = ExperienciaPublicaSerializer(experiencias, many=True, context={"request": request})
        return Response(serializer.data)


class ExperienciaDetalleAPIView(SoloGETAPIView):
    def get(self, request, pk):
        experiencia = get_object_or_404(
            Experiencia.objects.filter(publicada=True).prefetch_related("categorias"),
            pk=pk,
        )
        serializer = ExperienciaPublicaSerializer(experiencia, context={"request": request})
        return Response(serializer.data)
