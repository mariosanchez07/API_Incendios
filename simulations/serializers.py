# simulations/serializers.py

from rest_framework import serializers
from .models import Simulation


class SimulationCreateSerializer(serializers.ModelSerializer):
    """
    Valida los datos de entrada al crear una simulación.
    """
    class Meta:
        model = Simulation
        fields = ["size", "p", "f"]

    def validate_size(self, value):
        if not (20 <= value <= 200):
            raise serializers.ValidationError("El tamaño debe estar entre 20 y 200.")
        return value

    def validate_p(self, value):
        if not (0.0 < value <= 1.0):
            raise serializers.ValidationError("p debe estar entre 0 y 1.")
        return value

    def validate_f(self, value):
        if not (0.0 < value <= 1.0):
            raise serializers.ValidationError("f debe estar entre 0 y 1.")
        return value


class SimulationSerializer(serializers.ModelSerializer):
    """
    Serializa el estado completo de una simulación para devolver en la API.
    """
    tree_density = serializers.FloatField(read_only=True)

    class Meta:
        model = Simulation
        fields = [
            "id",
            "size",
            "p",
            "f",
            "grid",
            "steps",
            "tree_density",
            "fire_histogram",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "grid",
            "steps",
            "tree_density",
            "fire_histogram",
            "created_at",
            "updated_at",
        ]


class StepSerializer(serializers.Serializer):
    """
    Valida cuántos pasos avanzar en la simulación.
    """
    steps = serializers.IntegerField(min_value=1, max_value=1000, default=1)


class SimulationUpdateSerializer(serializers.ModelSerializer):
    """
    Valida los datos al modificar p y f de una simulación existente.
    """
    class Meta:
        model = Simulation
        fields = ["p", "f"]

    def validate_p(self, value):
        if not (0.0 < value <= 1.0):
            raise serializers.ValidationError("p debe estar entre 0 y 1.")
        return value

    def validate_f(self, value):
        if not (0.0 < value <= 1.0):
            raise serializers.ValidationError("f debe estar entre 0 y 1.")
        return value