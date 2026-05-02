# tests/test_engine.py

import pytest
from simulations.engine import (
    create_grid, step, run_steps, compute_histogram,
    EMPTY, TREE, FIRE
)


def test_create_grid_size():
    """La cuadrícula tiene el tamaño correcto."""
    grid = create_grid(50)
    assert len(grid) == 50
    assert all(len(row) == 50 for row in grid)


def test_create_grid_values():
    """Todas las celdas son EMPTY o TREE al crear."""
    grid = create_grid(30)
    for row in grid:
        for cell in row:
            assert cell in (EMPTY, TREE)


def test_fire_becomes_empty():
    """Una celda en fuego pasa a vacío en el siguiente paso."""
    grid = [[FIRE]]
    result = step(grid, p=0.0, f=0.0)
    assert result[0][0] == EMPTY


def test_tree_ignites_from_neighbor():
    """Un árbol con vecino en fuego siempre se quema."""
    grid = [
        [TREE, FIRE],
        [EMPTY, EMPTY],
    ]
    result = step(grid, p=0.0, f=0.0)
    assert result[0][0] == FIRE


def test_empty_grows_tree():
    """Una celda vacía crece árbol con p=1.0."""
    grid = [[EMPTY]]
    result = step(grid, p=1.0, f=0.0)
    assert result[0][0] == TREE


def test_empty_stays_empty():
    """Una celda vacía permanece vacía con p=0.0."""
    grid = [[EMPTY]]
    result = step(grid, p=0.0, f=0.0)
    assert result[0][0] == EMPTY


def test_tree_spontaneous_ignition():
    """Un árbol aislado se quema espontáneamente con f=1.0."""
    grid = [[TREE]]
    result = step(grid, p=0.0, f=1.0)
    assert result[0][0] == FIRE


def test_run_steps_returns_grid():
    """run_steps devuelve una cuadrícula del mismo tamaño."""
    grid = create_grid(20)
    result = run_steps(grid, p=0.05, f=0.001, n=10)
    assert len(result) == 20


def test_compute_histogram_keys():
    """El histograma tiene las tres claves correctas."""
    grid = create_grid(10)
    h = compute_histogram(grid)
    assert "0" in h
    assert "1" in h
    assert "2" in h


def test_compute_histogram_total():
    """La suma del histograma es igual al total de celdas."""
    size = 15
    grid = create_grid(size)
    h = compute_histogram(grid)
    assert sum(h.values()) == size * size