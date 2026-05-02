\# 🔥 Simulación de Incendios Forestales como Servicio Web



Proyecto desarrollado con Django + Django REST Framework.

Implementa el modelo de autómata celular de Drossel-Schwabl para simular

la dinámica de incendios forestales, expuesto como API REST con frontend web.



\---



\## ¿Qué es el modelo Drossel-Schwabl?



Es un autómata celular que simula cómo se propaga el fuego en un bosque.

La cuadrícula es una matriz NxN donde cada celda puede estar en uno de tres estados:



| Valor | Estado | Color |

|-------|--------|-------|

| 0     | Vacío  | Negro |

| 1     | Árbol  | Verde |

| 2     | Fuego  | Naranja |



\### Reglas de transición (se aplican todas a la vez en cada paso):



1\. \*\*Fuego → Vacío\*\*: una celda en llamas se apaga al siguiente paso

2\. \*\*Vacío → Árbol\*\*: con probabilidad `p` crece un árbol nuevo

3\. \*\*Árbol con vecino en fuego → Fuego\*\*: el fuego se propaga a árboles adyacentes

4\. \*\*Árbol sin vecino en fuego → Fuego\*\*: con probabilidad `f` ignición espontánea



Los parámetros `p` y `f` controlan el comportamiento del sistema:

\- `p` alto → el bosque se regenera rápido

\- `f` alto → los incendios son más frecuentes

\- Si `p >> f` → el bosque es denso y los incendios son grandes

\- Si `p ≈ f` → equilibrio dinámico con incendios pequeños continuos



\---



\## Arquitectura del proyecto

forest\_fire/

│

├── config/                  # Configuración global de Django

│   ├── settings.py

│   ├── urls.py

│   └── wsgi.py

│

├── simulations/             # App principal

│   ├── models.py            # Modelo Simulation (UUID, grid, estadísticas)

│   ├── serializers.py       # Validación y serialización de datos

│   ├── views.py             # Endpoints REST

│   ├── urls.py              # Rutas de la API

│   ├── engine.py            # Lógica pura del autómata (sin Django)

│   ├── weather.py           # Integración con Open-Meteo

│   └── migrations/

│

├── frontend/

│   └── templates/

│       └── index.html       # Interfaz web con Canvas

│

├── tests/

│   ├── test\_engine.py       # Tests de la lógica pura

│   └── test\_api.py          # Tests de los endpoints

│

├── .env                     # Variables de entorno (no subir a git)

├── pyproject.toml           # Dependencias (uv)

└── README.md



\---



\## Instalación y puesta en marcha



\### Requisitos

\- Python 3.11+

\- \[uv](https://github.com/astral-sh/uv)



\### Pasos



```bash

\# 1. Clonar el repositorio

git clone <url-del-repo>

cd forest\_fire



\# 2. Instalar dependencias

uv sync



\# 3. Crear el archivo .env

cp .env.example .env

\# Editar .env con los valores correctos



\# 4. Aplicar migraciones

uv run python manage.py migrate



\# 5. Arrancar el servidor

uv run python manage.py runserver

```



Abrir en el navegador: http://127.0.0.1:8000



\---



\## API REST — Endpoints



\### POST `/api/simulations/`

Crea una nueva simulación.



\*\*Body:\*\*

```json

{

&#x20; "size": 50,

&#x20; "p": 0.05,

&#x20; "f": 0.001

}

```



\*\*Respuesta:\*\* estado completo de la simulación con UUID, grid y estadísticas.



\*\*Validaciones:\*\*

\- `size` entre 20 y 200

\- `p` y `f` entre 0.0 y 1.0



\---



\### GET `/api/simulations/{id}/`

Obtiene el estado actual de una simulación.



\---



\### POST `/api/simulations/{id}/step/`

Avanza N pasos la simulación.



\*\*Body:\*\*

```json

{ "steps": 10 }

```



\---



\### PATCH `/api/simulations/{id}/`

Modifica `p` y/o `f` sin reiniciar la simulación.



\*\*Body:\*\*

```json

{ "p": 0.03, "f": 0.002 }

```



\---



\### DELETE `/api/simulations/{id}/`

Elimina la simulación de la base de datos.



\---



\### GET `/api/weather/?city=Madrid`

Consulta el clima actual de una ciudad y calcula `p` y `f` automáticamente.



\*\*Respuesta:\*\*

```json

{

&#x20; "city": "Madrid",

&#x20; "temperature": 22.5,

&#x20; "humidity": 40,

&#x20; "wind\_speed": 15.3,

&#x20; "p": 0.052,

&#x20; "f": 0.00213

}

```



\*\*Lógica de ajuste:\*\*

\- `p` sube con la humedad (más humedad → más crecimiento vegetal)

\- `f` sube con la temperatura y el viento (más calor y viento → más igniciones)



\---



\## Frontend



La interfaz web permite:

\- \*\*Crear\*\* una simulación nueva con parámetros personalizados

\- \*\*Paso a paso\*\*: avanzar manualmente N pasos

\- \*\*Modo automático\*\*: avanza continuamente cada 200ms

\- \*\*Clima\*\*: obtiene `p` y `f` reales desde Open-Meteo para cualquier ciudad

\- \*\*Estadísticas en tiempo real\*\*: paso actual, densidad de árboles, celdas en fuego



La cuadrícula se renderiza en un `<canvas>` HTML5. Cada celda es un píxel coloreado:

\- 🟢 Verde → árbol

\- 🟠 Naranja → fuego  

\- ⚫ Negro → vacío



\---



\## Decisiones técnicas



| Decisión | Alternativa | Razón |

|----------|-------------|-------|

| `engine.py` separado | Lógica en views.py | Testeable sin Django, más limpio |

| `JSONField` para el grid | TextField con JSON manual | Validado por Django, más seguro |

| UUID como PK | Integer autoincrement | No predecible, estándar en APIs REST |

| `httpx` para Open-Meteo | `requests` | Mejor API, soporte async futuro |

| DRF Router | URLs manuales | Genera los endpoints automáticamente |

| `python-decouple` | `os.environ` | Separa configuración del código |



\---



\## Tests



```bash

uv run pytest

```

