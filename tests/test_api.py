# tests/test_api.py

import pytest
from rest_framework.test import APIClient
from simulations.models import Simulation


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def simulation(client):
    """Crea una simulación de prueba y la devuelve."""
    res = client.post("/api/simulations/", {
        "size": 20,
        "p": 0.05,
        "f": 0.001,
    }, format="json")
    return res.data


@pytest.mark.django_db
def test_create_simulation(client):
    res = client.post("/api/simulations/", {
        "size": 30, "p": 0.05, "f": 0.001
    }, format="json")
    assert res.status_code == 201
    assert "id" in res.data
    assert res.data["size"] == 30


@pytest.mark.django_db
def test_create_simulation_invalid_size(client):
    res = client.post("/api/simulations/", {
        "size": 10, "p": 0.05, "f": 0.001
    }, format="json")
    assert res.status_code == 400


@pytest.mark.django_db
def test_create_simulation_invalid_p(client):
    res = client.post("/api/simulations/", {
        "size": 20, "p": 1.5, "f": 0.001
    }, format="json")
    assert res.status_code == 400


@pytest.mark.django_db
def test_retrieve_simulation(client, simulation):
    sim_id = simulation["id"]
    res = client.get(f"/api/simulations/{sim_id}/")
    assert res.status_code == 200
    assert res.data["id"] == sim_id


@pytest.mark.django_db
def test_retrieve_not_found(client):
    res = client.get("/api/simulations/00000000-0000-0000-0000-000000000000/")
    assert res.status_code == 404


@pytest.mark.django_db
def test_step(client, simulation):
    sim_id = simulation["id"]
    res = client.post(f"/api/simulations/{sim_id}/step/", {
        "steps": 5
    }, format="json")
    assert res.status_code == 200
    assert res.data["steps"] == 5


@pytest.mark.django_db
def test_step_invalid(client, simulation):
    sim_id = simulation["id"]
    res = client.post(f"/api/simulations/{sim_id}/step/", {
        "steps": 0
    }, format="json")
    assert res.status_code == 400


@pytest.mark.django_db
def test_patch_simulation(client, simulation):
    sim_id = simulation["id"]
    res = client.patch(f"/api/simulations/{sim_id}/", {
        "p": 0.03
    }, format="json")
    assert res.status_code == 200
    assert res.data["p"] == 0.03


@pytest.mark.django_db
def test_delete_simulation(client, simulation):
    sim_id = simulation["id"]
    res = client.delete(f"/api/simulations/{sim_id}/")
    assert res.status_code == 204
    assert not Simulation.objects.filter(id=sim_id).exists()