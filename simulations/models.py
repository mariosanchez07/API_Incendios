# simulations/models.py

import uuid
from django.db import models


class Simulation(models.Model):
    """
    Representa una simulación de incendio forestal (modelo Drossel-Schwabl).
    Guarda el estado completo de la cuadrícula y las estadísticas acumuladas.
    """

    # --- Identidad ---
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    # --- Configuración ---
    size = models.PositiveIntegerField()
    p = models.FloatField()
    f = models.FloatField()

    # --- Estado de la cuadrícula ---
    grid = models.JSONField()

    # --- Estadísticas ---
    steps = models.PositiveIntegerField(default=0)
    fire_histogram = models.JSONField(default=dict)

    # --- Metadatos ---
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Simulation {self.id} — {self.size}x{self.size} (paso {self.steps})"

    @property
    def tree_density(self):
        """Proporción de celdas con árbol sobre el total. Entre 0.0 y 1.0."""
        total = self.size * self.size
        if total == 0:
            return 0.0
        trees = sum(cell == 1 for row in self.grid for cell in row)
        return round(trees / total, 4)