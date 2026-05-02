\# Preguntas de reflexión



\## Pregunta 1



A primera vista parece raro usar POST si "solo estás pidiendo el siguiente estado". Pero hay una regla en HTTP que dice que GET tiene que ser \*\*seguro e idempotente\*\*. Esto significa que si llamas a GET diez veces seguidas, el servidor tiene que quedar exactamente igual que antes y devolver siempre lo mismo.



Nuestro endpoint step no cumple eso ni de lejos. Cada vez que lo llamas pasan tres cosas en el servidor:



```python

simulation.grid = new\_grid       # la cuadrícula cambia

simulation.steps += n            # el contador sube

simulation.fire\_histogram = histogram  # las estadísticas se actualizan

simulation.save()                # se guarda en base de datos

```



O sea, llamarlo dos veces da resultados distintos y modifica la base de datos. Eso es exactamente lo contrario de lo que se espera de un GET.



POST en cambio significa "ejecuta esta acción y algo va a cambiar". No promete nada sobre idempotencia. Es como decirle al servidor "oye, avanza la simulación" en vez de "oye, dime cómo está la simulación".



La propiedad que se violaría si usáramos GET es la \*\*idempotencia\*\*: la propiedad que dice que hacer la misma petición N veces tiene que ser igual que hacerla una sola vez.



\---



\## Pregunta 2



Las dos opciones tienen sentido dependiendo de lo que quieras hacer, y ninguna es "la correcta".



\*\*Si el estado vive en el navegador\*\* (como en el vídeo de Veritasium) todo va rapidísimo porque no hay que hacer peticiones de red entre paso y paso. El canvas se actualiza al momento y puedes correr cientos de pasos por segundo sin ningún problema. El problema gordo es que si cierras la pestaña, adiós simulación. No puedes compartirla, no puedes recuperarla, no existe fuera de tu navegador.



\*\*Si el estado vive en el servidor\*\* (como hemos hecho nosotros) ganas que la simulación tiene vida propia. Tiene un UUID, puedes cerrar el navegador y volver a ella días después, puedes consultarla desde otro dispositivo o incluso desde otro programa. El precio es que cada paso hace una petición HTTP y eso la hace más lenta:



```javascript

const res = await fetch(`${API}/simulations/${simId}/step/`, {

&#x20;   method: "POST",

&#x20;   body: JSON.stringify({ steps }),

})

```



En nuestro proyecto tiene sentido tenerlo en el servidor porque el objetivo es exactamente ese, \*\*exponerlo como servicio web\*\*. Si solo quisiéramos ver la animación lo haríamos todo en el navegador como Veritasium. Pero al tener endpoints como `PATCH` para cambiar parámetros o `GET` para consultar el estado, necesitamos que ese estado esté en algún sitio accesible desde fuera.



Una idea intermedia sería calcular los pasos en el navegador para que vaya fluido, y cada X pasos sincronizar con el servidor para guardar el estado. Lo mejor de los dos mundos.



\---



\## Pregunta 3



Primero hay que entender qué controla cada uno. `p` es la probabilidad de que crezca un árbol en una celda vacía, y `f` es la probabilidad de que un árbol se queme solo sin tener vecinos en fuego.



\*\*Si subes p manteniendo f fija:\*\*



El bosque se regenera más rápido de lo que se quema. Las zonas vacías se llenan de árboles enseguida y eso hace que los árboles estén más pegados entre sí. Cuando salta un fuego, tiene mucho combustible continuo por donde propagarse, así que los incendios son \*\*más grandes y más espectaculares\*\*. Lo puedes ver en la simulación poniendo por ejemplo `p=0.08, f=0.001` comparado con `p=0.02, f=0.001`. Con p alto el bosque es más denso y los incendios arrasan zonas enteras.



\*\*Si mantienes p/f constante pero subes los dos proporcionalmente:\*\*



Si por ejemplo pasas de `p=0.05, f=0.001` a `p=0.10, f=0.002`, la relación entre crecimiento e ignición es la misma. Pero al ser los dos valores más altos, todo ocurre más rápido: los árboles crecen antes y se queman antes. El resultado es que la densidad media del bosque se mantiene parecida pero los incendios son \*\*más frecuentes y más pequeños\*\*. El sistema no tiene tiempo de acumular grandes masas de árboles antes de que salte una chispa.



Esto tiene mucho sentido si piensas en ello: con valores altos de ambos el sistema es más nervioso y dinámico, con valores bajos es más tranquilo y los cambios son lentos.



\---



\## Pregunta 4



Lo validamos en el \*\*serializer\*\*, concretamente en `SimulationCreateSerializer` dentro de `serializers.py`:



```python

def validate\_size(self, value):

&#x20;   if not (20 <= value <= 200):

&#x20;       raise serializers.ValidationError("El tamaño debe estar entre 20 y 200.")

&#x20;   return value

```



Lo pusimos ahí porque es el sitio que DRF tiene pensado exactamente para esto. Antes de que el dato llegue a la view ni toque la base de datos, el serializer lo para y devuelve un error 400 con un mensaje claro.



\*\*Alternativa 1: en el modelo\*\*



```python

from django.core.validators import MinValueValidator, MaxValueValidator



size = models.PositiveIntegerField(

&#x20;   validators=\[MinValueValidator(20), MaxValueValidator(200)]

)

```



El problema es que esta validación solo salta cuando llamas a `full\_clean()`, y Django no lo hace automáticamente al guardar. Podrías hacer `Simulation.objects.create(size=5)` y se guardaría sin quejarse.



\*\*Alternativa 2: en la view\*\*



```python

if not (20 <= size <= 200):

&#x20;   return Response({"error": "Tamaño inválido"}, status=400)

```



Funciona, pero mezcla lógica de validación con lógica de negocio. La view se vuelve más larga y si tienes otro endpoint que también crea simulaciones tendrías que copiar esa validación, lo cual es un desastre.



El serializer es la mejor opción porque es reutilizable, está en el sitio correcto y DRF lo ejecuta automáticamente antes de que nada más ocurra.



\---



\## Pregunta 5



El problema gordo de `pip freeze` es que vomita \*\*absolutamente todas\*\* las dependencias instaladas en tu entorno, las tuyas y las de las tuyas. Si tu proyecto solo necesita Django y DRF, el requirements.txt puede tener 40 líneas con cosas como `sqlparse==0.4.4` o `asgiref==3.7.2` que tú nunca pediste explícitamente. Eso se llama \*\*dependencias transitivas\*\*: paquetes que instala Django por debajo para funcionar él, no tú.



Con `pyproject.toml` declaras solo lo que realmente necesitas:



```toml

dependencies = \[

&#x20;   "django>=5.0",

&#x20;   "djangorestframework>=3.15",

&#x20;   "httpx>=0.27",

&#x20;   "python-decouple>=3.8",

]

```



Esas cuatro líneas son tus \*\*dependencias directas\*\*. Las transitivas las gestiona uv por su cuenta y las guarda en un archivo `uv.lock` separado que nadie tiene que tocar a mano.



Otra ventaja es que con `pip freeze` los números de versión son exactos y fijos para siempre: `Django==5.0.1`. Si en tres meses sale Django 5.0.2 con un parche de seguridad, tu requirements.txt sigue pidiendo la versión vieja. Con `pyproject.toml` puedes poner `django>=5.0` y uv busca la mejor versión compatible automáticamente.



En resumen: `pip freeze` es una foto de lo que tienes instalado, `pyproject.toml` es una declaración de lo que necesitas. La segunda es mucho más limpia y profesional.

