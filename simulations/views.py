# simulations/views.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView

from .models import Simulation
from .serializers import (
    SimulationSerializer,
    SimulationCreateSerializer,
    SimulationUpdateSerializer,
    StepSerializer,
)
from .engine import create_grid, run_steps, compute_histogram
from .weather import get_weather_params


class SimulationViewSet(ModelViewSet):
    """
    ViewSet para gestionar simulaciones de incendios forestales.
    """
    queryset = Simulation.objects.all()

    def get_serializer_class(self):
        if self.action == "create":
            return SimulationCreateSerializer
        if self.action == "partial_update":
            return SimulationUpdateSerializer
        return SimulationSerializer

    def create(self, request):
        """
        POST /api/simulations/
        Crea una nueva simulación con cuadrícula inicial aleatoria.
        """
        serializer = SimulationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        size = serializer.validated_data["size"]
        p    = serializer.validated_data["p"]
        f    = serializer.validated_data["f"]

        grid = create_grid(size)
        histogram = compute_histogram(grid)

        simulation = Simulation.objects.create(
            size=size,
            p=p,
            f=f,
            grid=grid,
            fire_histogram=histogram,
        )

        return Response(
            SimulationSerializer(simulation).data,
            status=status.HTTP_201_CREATED,
        )

    def retrieve(self, request, pk=None):
        """
        GET /api/simulations/{id}/
        Devuelve el estado actual de una simulación.
        """
        simulation = self.get_object()
        return Response(SimulationSerializer(simulation).data)

    def partial_update(self, request, pk=None):
        """
        PATCH /api/simulations/{id}/
        Modifica p y/o f de una simulación existente.
        """
        simulation = self.get_object()
        serializer = SimulationUpdateSerializer(
            simulation, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(SimulationSerializer(simulation).data)

    def destroy(self, request, pk=None):
        """
        DELETE /api/simulations/{id}/
        Elimina una simulación.
        """
        simulation = self.get_object()
        simulation.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="step")
    def step(self, request, pk=None):
        """
        POST /api/simulations/{id}/step/
        Avanza N pasos la simulación.
        """
        simulation = self.get_object()
        serializer = StepSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        n = serializer.validated_data["steps"]

        new_grid = run_steps(simulation.grid, simulation.p, simulation.f, n)
        histogram = compute_histogram(new_grid)

        simulation.grid = new_grid
        simulation.steps += n
        simulation.fire_histogram = histogram
        simulation.save()

        return Response(SimulationSerializer(simulation).data)


class WeatherView(APIView):
    """
    GET /api/weather/?city=Madrid
    Devuelve p y f calculados a partir del clima actual de la ciudad.
    """
    def get(self, request):
        city = request.query_params.get("city", "").strip()
        if not city:
            return Response(
                {"error": "El parámetro 'city' es obligatorio."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            params = get_weather_params(city)
            return Response(params)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_404_NOT_FOUND)
        except Exception:
            return Response(
                {"error": "No se pudo obtener el clima. Intenta más tarde."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )