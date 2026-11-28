
================================================================================
[USER MSG #1 · líneas 3-10 · 152 B]
# you asked

message time: 2026-11-13 15:06:59

Puedes identificar que problemas tiene el addon? https://github.com/Devangel-gonzalez/blender-sync

---


================================================================================
[USER MSG #2 · líneas 96-109 · 1236 B]
# you asked

message time: 2026-11-13 15:33:28

1. Yo digo que el funcionamiento es correcto porque no siempre al hacer R/G/S el usuario va querer esa transformación, la confirmación de que el usuario si quiere esa transformación es que el inserte el Keyframe en el host, si no inserta el keyframe, entonces se interpreta que el usuario no se quiere quedar con esa pose, ten en cuenta que el addon es para animadores 3D, el addon debe ayudar al animador, no ponerle trabas.
2. Hay un documento DesicionesDeDiseno.md que redacta sobre los keyframes fantasma y que en realidad se quiere dejar ese bug para transformarlo en una feature futura.
3. Eso no lo tenía contemplado, aunque si hice tests con 2 armaduras y si funcionó bien el cambiar de armadura y no me encontré fallos, aún no he testeado con más de 2 armaduras así que puede que si encuentre fallos en un futuro 
4. No lo había tenido en cuenta porque los tests y las animaciones las hago en frames de números enteros, pero buen hallazgo.
5. buen hallazgo.
6. buen hallazgo.
Todos los demás son buenos hallazgos, la carpeta replication/ solo está para que el IDE en el que estoy programando encuentre los métodos de replication, el addon real usa los wheels.

---


================================================================================
[USER MSG #3 · líneas 174-186 · 1366 B]
# you asked

message time: 2026-11-13 15:55:39

1. No había tenido en cuenta lo del auto-keying activado porque nunca lo uso pero tienes razón, pero la razón por la que no se hacen commits cuando dragging  sigue  True, es porque dragear es una operación que actualiza el Depsgraph constantemente y enviar muchos commits frezea al computadora, así que las transformaciones R/G/S se envían en crudo por otro canal por TCP, haciendolo instantáneo.
2. Tu crítica es real, el comportamiento actual es muy distante al 'phantom keyframe mode', ya que primero quiero lanzar el addon sin el, y luego en un futuro quiero lanzar la 'Phantom Keyframe Update', quiero sacar varias updates futuras y seguir manteniendo el código, solo quiere tenerlo documentado para tenerlo en cuenta y que el código esté preparado para futuras updates. Lo importante ahora es corregir los bugs actuales mientras se tiene en cuenta futuras features, por eso en DesicionesDeDiseno.md aún no se especifica del todo el comportamiento final.
3. Tienes razón, no había tenido en cuenta que podías tener múltiples armaduras seleccionadas, y si, tienes razón también pueden haber rigs duplicados, y de hecho mi tests si tenía en cuenta rigs duplicados y el tests salió bien porque los nombres a pesar de ser los mismos tienen diferentes UUID.
4. Okay.
5 y 6. Okay.
7. Okay.

---


================================================================================
[USER MSG #4 · líneas 283-293 · 533 B]
# you asked

message time: 2026-11-13 18:22:40

1. Okay
2. Respondiendo a tu pregunta, si te refieres por la parte del host, los fantasmas deberian quedar guardados en memoria, asi cuando cierres el .blend y en otro momento, se abra el .blend y el host vuelva a abrir sesion, cuando el cliente se conecte, pueda volver a ver esos frames fantasma. Por parte del cliente, si el cliente se desconecta, los frames fantasma deberian desaparecer hasta reconectarse y  hasta que el host active 'Phantom Keyframe Mode'.
3. okay
4. Okay

---


================================================================================
[USER MSG #5 · líneas 433-440 · 666 B]
# you asked

message time: 2026-11-13 18:34:55

Aun no he hecho ningun cambio en el codigo de todo lo que llevamos de conversasion, primero quiero consolidar todo en un .md despues de tomar las decisiones. Todavia quedan decisiones que tomar asi que todavia no hagas el documento, yo dire cuando lo hagamos. Respecto a la forward-compatibility, actualmente persisten los keyframes fantasmas, para la primera  release no deberian haber keyframes fantasmas, pero el codigo deberia estar ahi para cuando se haga la update y no reescribir ni descubrir nada. Me gusta tu propesta de ID Properties.  Hay algun otro cabo suelto que todavia no le he dado una decision?

---


================================================================================
[USER MSG #6 · líneas 488-511 · 2429 B]
# you asked

message time: 2026-11-13 20:04:06

En realidad puedes seguir haciendo codigo, nada mas que conforme vayamos iterando puede que ese codigo ya no sirva, ademas al final cuando hagamos el documento, tambien debe de llevar codigo (ilustrativo o funcional).
Respecto a las decisiones:
1. Tengo previsto que el addon funcione tanto en LAN como a traves de internet, pero siendo honesto, solo he hecho tests en mi maquina, tengo otra computadora pero todavia no he hecho tests con ella en LAN ni tampoco he hecho tests con amigos en otras redes para probar a traves de internet. Se supone que solo el host pueda inyectar informacion a los clientes y los clientes al host no. Necesito ayuda para tomar decisiones aqui porque tengo poca experiencia en esta area.
2. No entendí, explicame. No tiene nada que ver con los keyframes fantasmas.
3. Actualmente es solo un bug, los keyframes fantasmas surgen al transformar un hueso, seleccionar otro hueso y cambiar de frame en el host, luego al volver al hueso vas a ver el keyframe fantasma en el cliente en el frame previo al que el host estaba trabajando, puedes repetir el proceso y generar multiples frames fantasma en el cliente, la idea para la 'Phantom Keyframe Update' es que puedas generarlos pero sin la necesidad de las molestias de tener que estar cambiando de hueso y luego volver, y tambien poder activar y desactivar el 'Phantom Keyframe mode' para que cuando este activado puedas insertar los keyframes fantasma, cuando lo desactives, los keyframes se quedan guardados en host y cuando lo vuelvas a activar, los keyframes fantasma vuelvan a aparecer en el cliente, otro boton para borrar los keyframes fantasma y otro boton para confirmar los keyframes fantasma y que se vean en el Dope Sheet del host. Y respecto a como mantener el bug en el codigo pero que no exista en la primera release para el usuario, te lo dejo a ti.
4. Renombrarlo a True Level: Playblast
5. Mantenerlos, ese repo es mio y en la release no van a estar.
6. No entendi.
7. Explicate.
8.  Los clientes no pueden ni deben pushear nada.
9. No entendi.
10. No
11. Lo decidiremos cuando hagamos la update, primero la primera release, pero guarda esas preguntas.
12. Igual dejemoslo para el futuro.
13. guardalo para el futuro.
14. Ignoraremos los autokeys en la primera release.
15. Lo estoy probando en la 5.2.2, dejalo como esta, cuando haga pruebas con versiones anteriores, decidiré.

---


================================================================================
[USER MSG #7 · líneas 595-607 · 528 B]
# you asked

message time: 2026-11-13 20:21:35

#2 Aceptar flicker menor pero guardar como know issue
#6 Entiendo, aunque no se si el que este harcodeado sea por una buena razon y que bpy.context.window_manager pueda romper otra cosa en silencio.
#7 Okay.
#9 Si es facil de fixear, adelante.
#1 Entendido, me gusta tu plan. 
#14 Como no uso autokey, me gustaria arreglarlo como bugfix cuando este haciendo la Phantom Keyframe Update, no quiero romperme la cabeza para una feature que no quiero usar. Primero lo importante.

---


================================================================================
[USER MSG #8 · líneas 699-708 · 92 B]
# you asked

message time: 2026-11-13 20:41:35

#6 Okay
#9 Okay
Hay algun cabo suelto?

---


================================================================================
[USER MSG #9 · líneas 740-752 · 311 B]
# you asked

message time: 2026-11-13 20:50:40

1. LICENCE queda pendiente, la version va a ser 1.0.0, tienes razon, pon Soilent.
2. b).
3. Okay, el test.
4. Tailscale, aunque no conozco ninguna de las 2, asi que puede que cambie, pero Tailscale esta bien.
5. Dejar, eso no estara en la release.
Algo mas?

---


================================================================================
[USER MSG #10 · líneas 792-799 · 483 B]
# you asked

message time: 2026-11-13 21:01:11

Okay, ahora hagamos el .md lee absolutamente toda la conversacion, reune y consolida toda la informacion revabada, incluye cualquier minimo detalle y reunela en un solo documento Technical Design Document (TDD), mas o menos que tenga un formato similar al README.MD, que sea extremadamente detallado. Tomate todo el tiempo que sea necesario, no me importa que tardes 10 o 15 minutos, lo que importa es que todo quede consolidado.

---


================================================================================
[USER MSG #11 · líneas 1521-1529 · 491 B]
# you asked

message time: 2026-11-13 21:58:14

En el punto 2.1 Roles y archivos el cliente no siempre puede tener la copia del archivo, tambien podria conectarse con un .blend recien abierto, esto deberia quedar cubierto en la primera release, actualmente el addon funciona de las 2 formas, con copia o sin copia, pero cada una genera distintos problemas ya mencionados y documentados en 
DesicionesDeDiseno.md, deberian de quedar resueltas para la release uno, pero faltan decisiones

---


================================================================================
[USER MSG #12 · líneas 1592-1610 · 2042 B]
# you asked

message time: 2026-11-14 00:42:37

DD-XX Teniendo en cuenta que el addon va a funcionar a traves de internet y que tiene que ser lo mas facil posible de usar, teniendo que ser plug and play (hostear-conectarse y editar), no se como le vamos a hacer para llevar a cabo algo tan grande e importante, por un lado puede que el usuario quiera conectarse y que lo que tenga haya en el host se transfiera a su .blend (por ejemplo, un paisaje, y pueda ver el personaje moviendose en ese paisaje mientras que en el host solo esta el personaje, o tambien el cliente querria limpiar la escena al abrir el .blend ya que tendria el cubo, la luz y la camara estorbando).
D-39 Honestamente no se, necesito ayuda para tomar desiciones, en el comportamiento actual, cuando los nombre coinciden no da errores para el usuario, a veces en el cliente los objetos se renombran con un .001 y otras veces como la armadura se quedan con el nombre original, no se si tenga que ver con D-39 pero igual lo menciono.
D-40 Necesito ayuda para decidir, pero diria que depende de lo que el usuario elija.
D-41 Diria que una sola.
D-42 Necesito ayuda.
D-43 No lo se.
D-44 No lo se.
D-45 El usuario puede elegir entre un .blend con cosas ya hechas (como un paisaje u otros personajes con sus rigs) teniendo en cuenta que tambien puede ser una copia del .blend original, y un .blend recien abierto, en este caso yo diria que tendria que decidir el usuario si purgar la escena, o escribir en la misma escena, o incluso tambien abrir en una nueva escena.
D-46 No entendi
D-47 Te proporcionaré los documentos.

Espero que estés preparado para una gran cantidad de datos porque te daré DesicionesDeDiseno.md y tambien los registros de cada caso mencionados en el documento. Y si, esto va a impactar masivamente al TDD asi que enfoquémonos primero en dejar claro todo esto primero porque son muchos los problemas derivados de esto y deben quedar cubiertos para la primera reléase, analiza absolutamente todo con rigurozidad, da igual el tiempo que te tardes.

---


================================================================================
[USER MSG #13 · líneas 1980-2027 · 3884 B]
# you asked

message time: 2026-11-14 02:25:03

H1 no se a que te refieres con [(vg.name, vg.index)]. Pero si te refieres a que si en ambos tanto cliente como host tienen los mismos nombres, si, los nombres coinciden, estos son los grupos de vertices afectados de un objeto [DEF-Shaft_01, DEF-Shaft_02, DEF-Shaft_03, DEF-Shaft_04, DEF-Shaft_05, DEF-Shaft_06, DEF-Shaft_07] en la ventana de los grupos de vertices aparecen en orden, antes de DEF-Shaft_01 aparece el grupo DEF-Sheath el cual esta correcto y detras de ese aparecen los demas grupos que tambien estan correctos, despues del DEF-Shaft_07 aparecen otros grupos que tambien estan correctos. Si elimino los grupos conflictivos en el cliente pues los huesos ya no controlan esa parte y las transformaciones raras desaparecen.  
H2 Si te soy sincero no pienso que sea sintoma de un inverse mal aplicado, siento que es un problema similar a H1, solo que en vez de escalar, mueve a otra zona, solo afecta a la cabeza, ojos, cabello y pestañas. Lo raro es que parece que solo afecta a la malla principal, el low poly del personaje si sigue correctamente al hueso, aunque en el otro objeto la transformacion rara si le afectaba a los 2 objetos el real y low poly.
H3 El modificador apunta correctamente a la armadura con exactamente el mismo nombre.
H4 Acabo de volverlo a testear y ahora si se transmiten las transformaciones y la malla tambien los sigue. sin importar si estuviera en quaternion, euler XYZ o XZY, no cambie nada, ni hice nada diferente, simplemente en este test si funciono.
H5 solo seleccione una armadura, aunque es cierto que si seleccionas varias, si existe conflicto.
H6 Irrelevante ya que en este test ahora si se transmitieron.
H7 Ahora si se deformo y los huesos se movieron.
Hay otra cosa que no habia mencionado antes, y es que la carpeta cache creo que la comparten ambos host y cliente, no se si sea por diseño, pero obviamente en internet no se va a compartir la carpeta, asi que en lan tampoco deberia compartirse, el cliente deberia tener su propia carpeta dentro de la carpeta cache del host si es lan, si es a traves de internet pues seria como antes.

H3 En blender el modificador apunta correctamente al rig

5.1 Entendido
5.2 Me gusta tu propuesta
6.1 Asi es, me gusta tu propuesta.
6.2 Si eliges la opcion de Reemplazar de 6.1, entonces si te conectas desde un .blend recien abierto pues nomas hay una escena y solo quedaria una, pero tienes razon, solo se deberia reemplazar la escena en la que esta actualmente el cliente, lo de una sola escena no se debe tomar literal, si reemplazas y el cliente tiene varias escenas, solo reemplaza la escena en la que se esta.
6.3 Entendido. 7. No se a que te refieres con esto y actualmente no tengo problemas con perdidas de keyfraems reales. 8. Entendido, entonces descartamos Tailscale e internet para la primera release, y lo pasamos para una update despues de la `Phantom Keyframe Update`. Si el addon es extremadamente popular, tendre la capacidad de infraestructura para que sea realmente plug and play en internet, no quiero que el usuario tenga que hacer ninguna cuenta, eso añade friccion y la filosofia es que no se le debe añadir friccion al usuario.

9. Te lo dejo a ti.
10. DD-01 recuerdame las invariantes
    DD-02 recuerdame y dime por que es importante
    D-39 Si
    D-39b Decide
    D-39c Decide
    D-40 Si
    D-41 Corregido en el punto 6.2
    D-42 Decide
    D-43 Si
    D-44 Decide
    D-45 Decide
    D-46 Decide
    DD-03 Explicame
    DD-04 Si
    DD-05 Si
    DD-06 Si
    DD-07 Creo que es innecesario
    DD-08 Si
    DD-09 Si
    DD-10 Ver Punto 8
    DD-11 Ver Punto 8
11. Ver respuesta de H4.
12. No te preocupes, yo ya sabia que ibamos a tener que reestructurar de forma masiva el TDD, vamos a tener que consolidar toda la informacion de nuevo, pero antes hay que tener todo claro aun no hagamos el TDD.md.

---


================================================================================
[USER MSG #14 · líneas 2224-2245 · 751 B]
# you asked

message time: 2026-11-14 03:01:11

1. DD-01 Okay, nada mas que, refiriendonos al I-3 si se tiene contemplado que el cliente si puede seleccionar las armaduras y los huesos para que pueda ver en vivo los keyframes que se generan en vivo.
2. DD-02 correcto
3. 
H1 No se como comprobarlo.
H8 el orden de los modificadores no cambia.
H9 No se como comprobarlo.
3.3 Te lo dejo a ti.
4.1 Entendido, te lo dejo a ti.
4.2 DD-03 Okay
6. Correcto, me gusta que tu hayas tomado una decision que yo no habia mencionado.
7. Correcto
D-45 ignora el README.md es una archivo de legado.
8. Resultados del Script
en los archivos horsehost.txt horseclient.txt lilliacliente.txt y  lilliahost.txt
Hay mas cabos sueltos o discepancias entre decisiones?

---


================================================================================
[USER MSG #15 · líneas 2447-2465 · 805 B]
# you asked

message time: 2026-11-14 03:24:33

4. Medi la cabeza de Lilia porque tambien tenia ese problema y todas las cosas cerca, como el cabello, ojos, cejas etc tambien tenian ese problema.
5. Es posible, buena observacion.
6. Archivos con resultados verticescliente.txt y verticeshost.txt
7. Excelente hallazgo.
8. #1 Acepto 
#2  acepto, pero me da miedo que sea pesado el calculo de que son compatibles.
#3 No es un README.md real para el usuario, tambien es spec interna de legado, el README.md real se hara despues cuando la release este verdaderamente lista.
#4 Es correcto, multiuser promete internet, pero mi addon no tiene probado nada de eso, asi que se retomara todo en la update futura. 
#5 aprobado
#6 Aprobado (solo explicame que quieres decir)
#7 aprobado (explicame)
#8 aprobado

---


================================================================================
[USER MSG #16 · líneas 2673-2687 · 363 B]
# you asked

message time: 2026-11-14 03:36:39

4. Al ejecutar el script me salio este error: Python: Traceback (most recent call last):
  File "C:\Users\israe\Documents\Blender\Proyectos\L\5.2.2\LA0206 - Buttfuck - 5.2.0 - copia.blend\Vertices 2", line 22, in <module>
AttributeError: 'Bone' object has no attribute 'roll'

5.  Okay
#6 Okay
#7 Okay
6. Okay

---


================================================================================
[USER MSG #17 · líneas 2780-2787 · 95 B]
# you asked

message time: 2026-11-14 03:42:31

Quedan mas cabos sueltos o discrepancias?

---


================================================================================
[USER MSG #18 · líneas 2938-2945 · 83 B]
# you asked

message time: 2026-11-14 03:57:19

5. Aqui tienes los resultados

---


================================================================================
[USER MSG #19 · líneas 3048-3055 · 96 B]
# you asked

message time: 2026-11-14 04:07:11

Resultado del minitest en cliente vacio: 5

---


================================================================================
[USER MSG #20 · líneas 3150-3715 · 8672 B]
# you asked

message time: 2026-11-14 14:52:52

Resultado del minitest en cliente vacio: 5
[('Shaft_start', []), ('Shaft_start01', []), ('Shaft_mid01', []), ('Shaft_end01', []), ('Shaft_end', [])]

Resultados del test Spline en cliente vacio:
{
  "hooks": [
    {
      "name": "Shaft_start",
      "sub": "Shaft_start",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.21724
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_start01",
      "sub": "MCH-Shaft_start01.hook",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.21748
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_mid01",
      "sub": "Shaft_mid01",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          0.0,
          -0.0,
          0.0
        ],
        [
          -0.0,
          -1.0,
          -0.0,
          -0.458
        ],
        [
          -0.0,
          -0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end01",
      "sub": "MCH-Shaft_end01.hook",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.69851
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end",
      "sub": "Shaft_end",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          0.0,
          -0.0,
          0.0
        ],
        [
          -0.0,
          -1.0,
          -0.0,
          -0.69876
        ],
        [
          -0.0,
          -0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    }
  ],
  "curva_evaluada": {
    "error": "Object.to_curve(): required parameter \"depsgraph\" not specified"
  }
}

Resultados del test en host:
{
  "hooks": [
    {
      "name": "Shaft_start",
      "sub": "Shaft_start",
      "n_idx": 3,
      "idx": [
        0,
        1,
        2
      ],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.21724
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_start01",
      "sub": "MCH-Shaft_start01.hook",
      "n_idx": 3,
      "idx": [
        3,
        4,
        5
      ],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.21748
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_mid01",
      "sub": "Shaft_mid01",
      "n_idx": 3,
      "idx": [
        6,
        7,
        8
      ],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          0.0,
          -0.0,
          0.0
        ],
        [
          -0.0,
          -1.0,
          -0.0,
          -0.458
        ],
        [
          -0.0,
          -0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end01",
      "sub": "MCH-Shaft_end01.hook",
      "n_idx": 3,
      "idx": [
        9,
        10,
        11
      ],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.69851
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end",
      "sub": "Shaft_end",
      "n_idx": 3,
      "idx": [
        12,
        13,
        14
      ],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          0.0,
          -0.0,
          0.0
        ],
        [
          -0.0,
          -1.0,
          -0.0,
          -0.69876
        ],
        [
          -0.0,
          -0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    }
  ],
  "curva_evaluada": {
    "error": "Object.to_curve(): required parameter \"depsgraph\" not specified"
  }
}

Resultados del test en cliente copia:
{
  "hooks": [
    {
      "name": "Shaft_start",
      "sub": "Shaft_start",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          0.51622
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -1.07068
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_start01",
      "sub": "MCH-Shaft_start01.hook",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          0.51598
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -1.07068
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_mid01",
      "sub": "Shaft_mid01",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.08786,
          0.0,
          -0.0,
          0.0
        ],
        [
          -0.0,
          -1.08786,
          -0.0,
          0.29966
        ],
        [
          -0.0,
          -0.0,
          1.08786,
          -1.14462
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end01",
      "sub": "MCH-Shaft_end01.hook",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -15.82365,
          0.0,
          -1e-05,
          1e-05
        ],
        [
          -0.0,
          -15.82366,
          0.0,
          0.55292
        ],
        [
          -1e-05,
          0.0,
          15.82365,
          -16.39847
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end",
      "sub": "Shaft_end",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -15.82366,
          0.0,
          -1e-05,
          1e-05
        ],
        [
          -0.0,
          -15.82366,
          -0.0,
          0.54911
        ],
        [
          -1e-05,
          -0.0,
          15.82366,
          -16.39848
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    }
  ],
  "curva_evaluada": {
    "error": "Object.to_curve(): required parameter \"depsgraph\" not specified"
  }
}

---


================================================================================
[USER MSG #21 · líneas 3722-4287 · 8672 B]
# you asked

message time: 2026-11-14 14:53:37

Resultado del minitest en cliente vacio: 5
[('Shaft_start', []), ('Shaft_start01', []), ('Shaft_mid01', []), ('Shaft_end01', []), ('Shaft_end', [])]

Resultados del test Spline en cliente vacio:
{
  "hooks": [
    {
      "name": "Shaft_start",
      "sub": "Shaft_start",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.21724
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_start01",
      "sub": "MCH-Shaft_start01.hook",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.21748
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_mid01",
      "sub": "Shaft_mid01",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          0.0,
          -0.0,
          0.0
        ],
        [
          -0.0,
          -1.0,
          -0.0,
          -0.458
        ],
        [
          -0.0,
          -0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end01",
      "sub": "MCH-Shaft_end01.hook",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.69851
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end",
      "sub": "Shaft_end",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          0.0,
          -0.0,
          0.0
        ],
        [
          -0.0,
          -1.0,
          -0.0,
          -0.69876
        ],
        [
          -0.0,
          -0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    }
  ],
  "curva_evaluada": {
    "error": "Object.to_curve(): required parameter \"depsgraph\" not specified"
  }
}

Resultados del test en host:
{
  "hooks": [
    {
      "name": "Shaft_start",
      "sub": "Shaft_start",
      "n_idx": 3,
      "idx": [
        0,
        1,
        2
      ],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.21724
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_start01",
      "sub": "MCH-Shaft_start01.hook",
      "n_idx": 3,
      "idx": [
        3,
        4,
        5
      ],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.21748
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_mid01",
      "sub": "Shaft_mid01",
      "n_idx": 3,
      "idx": [
        6,
        7,
        8
      ],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          0.0,
          -0.0,
          0.0
        ],
        [
          -0.0,
          -1.0,
          -0.0,
          -0.458
        ],
        [
          -0.0,
          -0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end01",
      "sub": "MCH-Shaft_end01.hook",
      "n_idx": 3,
      "idx": [
        9,
        10,
        11
      ],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.69851
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end",
      "sub": "Shaft_end",
      "n_idx": 3,
      "idx": [
        12,
        13,
        14
      ],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          0.0,
          -0.0,
          0.0
        ],
        [
          -0.0,
          -1.0,
          -0.0,
          -0.69876
        ],
        [
          -0.0,
          -0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    }
  ],
  "curva_evaluada": {
    "error": "Object.to_curve(): required parameter \"depsgraph\" not specified"
  }
}

Resultados del test en cliente copia:
{
  "hooks": [
    {
      "name": "Shaft_start",
      "sub": "Shaft_start",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          0.51622
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -1.07068
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_start01",
      "sub": "MCH-Shaft_start01.hook",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          0.51598
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -1.07068
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_mid01",
      "sub": "Shaft_mid01",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.08786,
          0.0,
          -0.0,
          0.0
        ],
        [
          -0.0,
          -1.08786,
          -0.0,
          0.29966
        ],
        [
          -0.0,
          -0.0,
          1.08786,
          -1.14462
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end01",
      "sub": "MCH-Shaft_end01.hook",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -15.82365,
          0.0,
          -1e-05,
          1e-05
        ],
        [
          -0.0,
          -15.82366,
          0.0,
          0.55292
        ],
        [
          -1e-05,
          0.0,
          15.82365,
          -16.39847
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end",
      "sub": "Shaft_end",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -15.82366,
          0.0,
          -1e-05,
          1e-05
        ],
        [
          -0.0,
          -15.82366,
          -0.0,
          0.54911
        ],
        [
          -1e-05,
          -0.0,
          15.82366,
          -16.39848
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    }
  ],
  "curva_evaluada": {
    "error": "Object.to_curve(): required parameter \"depsgraph\" not specified"
  }
}

---


================================================================================
[USER MSG #22 · líneas 4294-4859 · 8672 B]
# you asked

message time: 2026-11-14 14:53:46

Resultado del minitest en cliente vacio: 5
[('Shaft_start', []), ('Shaft_start01', []), ('Shaft_mid01', []), ('Shaft_end01', []), ('Shaft_end', [])]

Resultados del test Spline en cliente vacio:
{
  "hooks": [
    {
      "name": "Shaft_start",
      "sub": "Shaft_start",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.21724
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_start01",
      "sub": "MCH-Shaft_start01.hook",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.21748
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_mid01",
      "sub": "Shaft_mid01",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          0.0,
          -0.0,
          0.0
        ],
        [
          -0.0,
          -1.0,
          -0.0,
          -0.458
        ],
        [
          -0.0,
          -0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end01",
      "sub": "MCH-Shaft_end01.hook",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.69851
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end",
      "sub": "Shaft_end",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          0.0,
          -0.0,
          0.0
        ],
        [
          -0.0,
          -1.0,
          -0.0,
          -0.69876
        ],
        [
          -0.0,
          -0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    }
  ],
  "curva_evaluada": {
    "error": "Object.to_curve(): required parameter \"depsgraph\" not specified"
  }
}

Resultados del test en host:
{
  "hooks": [
    {
      "name": "Shaft_start",
      "sub": "Shaft_start",
      "n_idx": 3,
      "idx": [
        0,
        1,
        2
      ],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.21724
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_start01",
      "sub": "MCH-Shaft_start01.hook",
      "n_idx": 3,
      "idx": [
        3,
        4,
        5
      ],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.21748
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_mid01",
      "sub": "Shaft_mid01",
      "n_idx": 3,
      "idx": [
        6,
        7,
        8
      ],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          0.0,
          -0.0,
          0.0
        ],
        [
          -0.0,
          -1.0,
          -0.0,
          -0.458
        ],
        [
          -0.0,
          -0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end01",
      "sub": "MCH-Shaft_end01.hook",
      "n_idx": 3,
      "idx": [
        9,
        10,
        11
      ],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          -0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          -0.69851
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end",
      "sub": "Shaft_end",
      "n_idx": 3,
      "idx": [
        12,
        13,
        14
      ],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          0.0,
          -0.0,
          0.0
        ],
        [
          -0.0,
          -1.0,
          -0.0,
          -0.69876
        ],
        [
          -0.0,
          -0.0,
          1.0,
          0.0
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    }
  ],
  "curva_evaluada": {
    "error": "Object.to_curve(): required parameter \"depsgraph\" not specified"
  }
}

Resultados del test en cliente copia:
{
  "hooks": [
    {
      "name": "Shaft_start",
      "sub": "Shaft_start",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          0.51622
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -1.07068
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_start01",
      "sub": "MCH-Shaft_start01.hook",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.0,
          -0.0,
          -0.0,
          0.0
        ],
        [
          0.0,
          -1.0,
          -0.0,
          0.51598
        ],
        [
          -0.0,
          -0.0,
          1.0,
          -1.07068
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_mid01",
      "sub": "Shaft_mid01",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -1.08786,
          0.0,
          -0.0,
          0.0
        ],
        [
          -0.0,
          -1.08786,
          -0.0,
          0.29966
        ],
        [
          -0.0,
          -0.0,
          1.08786,
          -1.14462
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end01",
      "sub": "MCH-Shaft_end01.hook",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -15.82365,
          0.0,
          -1e-05,
          1e-05
        ],
        [
          -0.0,
          -15.82366,
          0.0,
          0.55292
        ],
        [
          -1e-05,
          0.0,
          15.82365,
          -16.39847
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    },
    {
      "name": "Shaft_end",
      "sub": "Shaft_end",
      "n_idx": 0,
      "idx": [],
      "strength": 1.0,
      "falloff": "SMOOTH",
      "inv": [
        [
          -15.82366,
          0.0,
          -1e-05,
          1e-05
        ],
        [
          -0.0,
          -15.82366,
          -0.0,
          0.54911
        ],
        [
          -1e-05,
          -0.0,
          15.82366,
          -16.39848
        ],
        [
          0.0,
          0.0,
          0.0,
          1.0
        ]
      ]
    }
  ],
  "curva_evaluada": {
    "error": "Object.to_curve(): required parameter \"depsgraph\" not specified"
  }
}

---


================================================================================
[USER MSG #23 · líneas 4952-4959 · 132 B]
# you asked

message time: 2026-11-15 12:55:09

Antes de darte los resultados, hay otras decisiones que tomar o cabos sueltos?

---


================================================================================
[USER MSG #24 · líneas 5139-5158 · 1996 B]
# you asked

message time: 2026-11-15 13:39:21

1. Tienes razon, tengo instalado Wiggle Bones, pero en la original y en la copia el addon estaba muteado en la escena, asi que no se estaba ejecutando ninguna simulacion al conectarse. Sin embargo, que el usuario quiera usar Wiggle Bones mientras usa True Level: Playback deberia ser tratado como un caso limite que el addon deberia manejar correctamente, permitiendo compatibilidad entre addons. El cliente deberia poder activar/desactivar wiggle bones para evaluar la animacion junto con fisicas mientras TL:Playback funciona perfectamente. Asimismo, el host da igual si lo tiene activado o no porque como solo esta posando en un frame, no hay simulacion porque esta pausado.
2. Como es un addon planeado para uso masivo, el addon deberia tener en cuenta rigs complejos.
3. Entendido.
4. Entendido.
5. Entendido, si necesitas que ejecute scripts para recopilar informacion, con gusto lo hago.
6.
#a Como ya mencioné, es un caso limite que el addon pueda manejar correctamente.
#b Buena observacion, solo que hay que distinguir que significa reconectarse exactamente, te refieres a que si se salio de la sesion y se quiere volver a conectar? o si perdio la conexion y el addon se reconecta automaticamente?
#c No entendi
#d Es costoso? Se agregara mas memoria al canal del TCP rapido? o solo se hara en el momento de la conexión tipo handshake?
#e Ten en cuenta que en el futuro, se prevee que se pueda conectar a traves de internet, asi que lo de copiar y tener que pasar el .blend a tu amigo a traves de otro canal como discord, google drive, etc. es friccion. 
7. Resultados del script (gracias por unificarlo), lo ejecute en el host antes de hostear, despues de hostear y que el cliente se conectase, y en el cliente copia despues de conectarse, asi que son 3 archivos (tambien me di la libertad de incluir el log de cuando el host inicia la sesion y el cliente se conecta):
test_host_pre.txt test_host_post.txt y test_cliente_post.txt

---


================================================================================
[USER MSG #25 · líneas 5352-5368 · 807 B]
# you asked

message time: 2026-11-15 14:04:35

1.
6b Me gustan las propuestas.
6c Honestamente no entendi pero si tu propuesta nos ahorra problemas en el futuro pues adelante.
6d Entendido.
6e Entendido.
I-5 Entendido
2. Entendido.
3. Entendido. Teniendo en cuenta que este addon no solo es para mi, sino para cualquier usuario de internet que lo descubra, puede que hayan rigs mas complejos que el mio (el mio es el rig de una cervitaura), asi que el addon debe estar preparado, incluso si para la release creemos que esta al 100% preparado para cualquier rig, el codigo deberia estar preparado para futuras fixes que seran necesarias cuando un usuario reporte que no funciona con su rig.
4. Entendido. Si necesitas que ejecute mas scripts, dime.
5.  test_cliente_reporte.txt y test_host_reporte.txt

---


================================================================================
[USER MSG #26 · líneas 5520-5530 · 325 B]
# you asked

message time: 2026-11-15 14:15:37

4. DD-24 Me gusta.
DD-25 Okay
6c Okay
5. Cuando lo ejecuto? En el host antes de hostear? en el host instantes despues de hostear? o despues de hostear y que el cliente ya se haya unido y despues de que las texturas del host hayan cambiado cuando el cliente se haya unido?

---


================================================================================
[USER MSG #27 · líneas 5632-5642 · 258 B]
# you asked

message time: 2026-11-15 15:20:47

1. Okay.
2. Okay.
3. Okay.
En M4, como la consola solo permite 9000 lineas, solo se guardaron las ultimas 9000 y se perdieron las demas porque no se escribieron en un .txt, fueron puros prints en consola.

---


================================================================================
[USER MSG #28 · líneas 5773-5780 · 88 B]
# you asked

message time: 2026-11-15 17:08:15

En que momentos ejecuto el script?

---


================================================================================
[USER MSG #29 · líneas 5861-5868 · 163 B]
# you asked

message time: 2026-11-15 17:32:20

En P4 vi que la textura del objeto JawsHorseCock desaparecio y se volvio todo rosa por lo de textura perdida.

---


================================================================================
[USER MSG #30 · líneas 5968-5975 · 110 B]
# you asked

message time: 2026-11-15 17:37:02

6. Lo hago antes o despues de que el cliente se conecte?

---


================================================================================
[USER MSG #31 · líneas 6032-6041 · 351 B]
# you asked

message time: 2026-11-15 17:49:41

Correcto, 2 bugs distintos y que bueno que lo tienes en cuenta, porque en horse, el problema de escalado ocurre tanto en el mesh original como el low poly, mientras que en Lillia, solo ocurre en el mesh original.
Resultado de togglear Preservar volumen:
Lo desactive y el problema no desapareció,

---


================================================================================
[USER MSG #32 · líneas 6154-6161 · 132 B]
# you asked

message time: 2026-11-15 18:16:18

No hice los tests en horse porque chat qwen no me deja subir mas de 5 archivos

---


================================================================================
[USER MSG #33 · líneas 6302-6312 · 427 B]
# you asked

message time: 2026-11-15 18:25:08

Python: Traceback (most recent call last):
  File "C:\Users\israe\Documents\Blender\Proyectos\L\5.2.2\LA0206 - Buttfuck - 5.2.0 - copia.blend\test P", line 107, in <module>
numpy._core._exceptions._UFuncNoLoopError: ufunc 'subtract' did not contain a loop with signature matching types (dtype('<U60'), dtype('<U60')) -> None
Los del host si se hicieron bien pero salio esto

---


================================================================================
[USER MSG #34 · líneas 6389-6396 · 77 B]
# you asked

message time: 2026-11-15 18:26:22

Dame el codigo completo

---


================================================================================
[USER MSG #35 · líneas 6633-6640 · 118 B]
# you asked

message time: 2026-11-15 18:30:31

Aqui tienes, si tampoco lo puedes leer, dime y te lo paso a .txt

---


================================================================================
[USER MSG #36 · líneas 6754-7496 · 7597 B]
# you asked

message time: 2026-11-15 18:37:01

Lilia Host 
pose numérico: list | shape keys: 0 | drivers: 0 | mods: 1
{
 "obj": "Lilia",
 "frame": 573,
 "keys": {
  "Base": [
   0.0,
   false,
   "Base"
  ],
  "FixV": [
   0.0,
   false,
   "Base"
  ],
  "Anus": [
   0.0,
   false,
   "Base"
  ],
  "Push HARD": [
   0.0,
   false,
   "Base"
  ],
  "In": [
   0.0,
   false,
   "Base"
  ],
  "Push Out": [
   0.0,
   false,
   "Base"
  ],
  "Push": [
   0.0,
   false,
   "Base"
  ],
  "Annie Edit": [
   1.0,
   false,
   "Base"
  ],
  "Annie Press": [
   1.0,
   false,
   "Base"
  ],
  "Annie In": [
   1.0,
   false,
   "Base"
  ],
  "Annie InX": [
   0.999169,
   false,
   "Base"
  ],
  "Annie InX 269": [
   0.122984,
   false,
   "Base"
  ],
  "Annie Push Out": [
   -0.999992,
   false,
   "Base"
  ],
  "Annie Prolapse": [
   0.0,
   false,
   "Base"
  ],
  "Frame 321": [
   0.0,
   false,
   "Base"
  ],
  "Frame 323": [
   0.0,
   false,
   "Base"
  ],
  "Frame 392": [
   0.261518,
   false,
   "Base"
  ],
  "Frame 421": [
   0.0,
   false,
   "Base"
  ],
  "Frame 804": [
   0.0,
   false,
   "Base"
  ],
  "Respiro": [
   0.610766,
   false,
   "Base"
  ],
  "Face": [
   1.0,
   false,
   "Base"
  ],
  "O": [
   1.0,
   false,
   "Base"
  ],
  "Parpado": [
   0.980368,
   false,
   "Base"
  ]
 },
 "drivers": [
  [
   "key_blocks[\"Parpado\"].value",
   0,
   "(z+x)*-100",
   true,
   [
    [
     "x",
     "TRANSFORMS",
     "rig",
     "c_eyelid_top.r",
     "LOC_Z",
     "LOCAL_SPACE",
     "AUTO",
     ""
    ],
    [
     "z",
     "TRANSFORMS",
     "rig",
     "c_eyelid_top.l",
     "LOC_Z",
     "LOCAL_SPACE",
     "AUTO",
     ""
    ]
   ]
  ]
 ],
 "bones": {
  "c_eyelid_top.r": {
   "loc": [
    0.0,
    0.0,
    -0.009112
   ],
   "rot_e": [
    0.0,
    0.0,
    0.0
   ],
   "rot_q": [
    1.0,
    0.0,
    0.0,
    0.0
   ],
   "scale": [
    1.0,
    1.0,
    1.0
   ]
  },
  "c_eyelid_top.l": {
   "loc": [
    0.0,
    0.0,
    -0.00695
   ],
   "rot_e": [
    0.0,
    -0.0,
    0.0
   ],
   "rot_q": [
    1.0,
    0.0,
    0.0,
    0.0
   ],
   "scale": [
    1.0,
    1.0,
    1.0
   ]
  }
 },
 "arms": {
  "rig": {
   "parent": "char_grp",
   "parent_type": "OBJECT",
   "parent_bone": "",
   "loc": [
    0.0,
    0.23125,
    0.0
   ],
   "scale": [
    1.0,
    1.0,
    1.0
   ],
   "delta_loc": [
    0.0,
    0.0,
    0.0
   ],
   "delta_scale": [
    1.0,
    1.0,
    1.0
   ],
   "matrix_world": [
    [
     1.0,
     0.0,
     0.0,
     0.0
    ],
    [
     0.0,
     1.0,
     0.0,
     0.23125
    ],
    [
     0.0,
     0.0,
     1.0,
     0.0
    ],
    [
     0.0,
     0.0,
     0.0,
     1.0
    ]
   ],
   "matrix_parent_inverse": [
    [
     1.0,
     -0.0,
     0.0,
     -0.0
    ],
    [
     -0.0,
     1.0,
     -0.0,
     0.0
    ],
    [
     0.0,
     -0.0,
     1.0,
     -0.0
    ],
    [
     -0.0,
     0.0,
     -0.0,
     1.0
    ]
   ]
  }
 },
 "use_relative": true
}
Lilia low Host
{
 "obj": "Lilia Low",
 "frame": 573,
 "keys": {},
 "drivers": [],
 "bones": {},
 "arms": {
  "rig": {
   "parent": "char_grp",
   "parent_type": "OBJECT",
   "parent_bone": "",
   "loc": [
    0.0,
    0.23125,
    0.0
   ],
   "scale": [
    1.0,
    1.0,
    1.0
   ],
   "delta_loc": [
    0.0,
    0.0,
    0.0
   ],
   "delta_scale": [
    1.0,
    1.0,
    1.0
   ],
   "matrix_world": [
    [
     1.0,
     0.0,
     0.0,
     0.0
    ],
    [
     0.0,
     1.0,
     0.0,
     0.23125
    ],
    [
     0.0,
     0.0,
     1.0,
     0.0
    ],
    [
     0.0,
     0.0,
     0.0,
     1.0
    ]
   ],
   "matrix_parent_inverse": [
    [
     1.0,
     -0.0,
     0.0,
     -0.0
    ],
    [
     -0.0,
     1.0,
     -0.0,
     0.0
    ],
    [
     0.0,
     -0.0,
     1.0,
     -0.0
    ],
    [
     -0.0,
     0.0,
     -0.0,
     1.0
    ]
   ]
  }
 }
}

Lilia Cliente
{
 "obj": "Lilia",
 "frame": 573,
 "keys": {
  "Base": [
   0.0,
   false,
   "Base"
  ],
  "FixV": [
   0.0,
   false,
   "Base"
  ],
  "Anus": [
   0.0,
   false,
   "Base"
  ],
  "Push HARD": [
   0.0,
   false,
   "Base"
  ],
  "In": [
   0.0,
   false,
   "Base"
  ],
  "Push Out": [
   0.0,
   false,
   "Base"
  ],
  "Push": [
   0.0,
   false,
   "Base"
  ],
  "Annie Edit": [
   1.0,
   false,
   "Base"
  ],
  "Annie Press": [
   1.0,
   false,
   "Base"
  ],
  "Annie In": [
   1.0,
   false,
   "Base"
  ],
  "Annie InX": [
   0.999169,
   false,
   "Base"
  ],
  "Annie InX 269": [
   0.122984,
   false,
   "Base"
  ],
  "Annie Push Out": [
   -0.999992,
   false,
   "Base"
  ],
  "Annie Prolapse": [
   0.0,
   false,
   "Base"
  ],
  "Frame 321": [
   0.0,
   false,
   "Base"
  ],
  "Frame 323": [
   0.0,
   false,
   "Base"
  ],
  "Frame 392": [
   0.261518,
   false,
   "Base"
  ],
  "Frame 421": [
   0.0,
   false,
   "Base"
  ],
  "Frame 804": [
   0.0,
   false,
   "Base"
  ],
  "Respiro": [
   0.610766,
   false,
   "Base"
  ],
  "Face": [
   1.0,
   false,
   "Base"
  ],
  "O": [
   1.0,
   false,
   "Base"
  ],
  "Parpado": [
   0.980361,
   false,
   "Base"
  ]
 },
 "drivers": [
  [
   "key_blocks[\"Parpado\"].value",
   0,
   "(z+x)*-100",
   true,
   [
    [
     "x",
     "TRANSFORMS",
     "rig",
     "c_eyelid_top.r",
     "LOC_Z",
     "LOCAL_SPACE",
     "AUTO",
     ""
    ],
    [
     "z",
     "TRANSFORMS",
     "rig",
     "c_eyelid_top.l",
     "LOC_Z",
     "LOCAL_SPACE",
     "AUTO",
     ""
    ]
   ]
  ]
 ],
 "bones": {
  "c_eyelid_top.r": {
   "loc": [
    0.0,
    0.0,
    -0.009112
   ],
   "rot_e": [
    0.0,
    0.0,
    0.0
   ],
   "rot_q": [
    1.0,
    0.0,
    0.0,
    0.0
   ],
   "scale": [
    1.0,
    1.0,
    1.0
   ]
  },
  "c_eyelid_top.l": {
   "loc": [
    0.0,
    0.0,
    -0.00695
   ],
   "rot_e": [
    0.0,
    -0.0,
    0.0
   ],
   "rot_q": [
    1.0,
    0.0,
    0.0,
    0.0
   ],
   "scale": [
    1.0,
    1.0,
    1.0
   ]
  }
 },
 "arms": {
  "rig": {
   "parent": "char_grp",
   "parent_type": "OBJECT",
   "parent_bone": "",
   "loc": [
    0.0,
    0.23125,
    0.0
   ],
   "scale": [
    1.0,
    1.0,
    1.0
   ],
   "delta_loc": [
    0.0,
    0.0,
    0.0
   ],
   "delta_scale": [
    1.0,
    1.0,
    1.0
   ],
   "matrix_world": [
    [
     1.0,
     0.0,
     0.0,
     0.0
    ],
    [
     0.0,
     1.0,
     0.0,
     0.23125
    ],
    [
     0.0,
     0.0,
     1.0,
     0.0
    ],
    [
     0.0,
     0.0,
     0.0,
     1.0
    ]
   ],
   "matrix_parent_inverse": [
    [
     1.0,
     -0.0,
     0.0,
     -0.0
    ],
    [
     -0.0,
     1.0,
     -0.0,
     0.0
    ],
    [
     0.0,
     -0.0,
     1.0,
     -0.0
    ],
    [
     -0.0,
     0.0,
     -0.0,
     1.0
    ]
   ]
  }
 },
 "use_relative": true
}
Lilia low cliente
{
 "obj": "Lilia Low",
 "frame": 573,
 "keys": {},
 "drivers": [],
 "bones": {},
 "arms": {
  "rig": {
   "parent": "char_grp",
   "parent_type": "OBJECT",
   "parent_bone": "",
   "loc": [
    0.0,
    0.23125,
    0.0
   ],
   "scale": [
    1.0,
    1.0,
    1.0
   ],
   "delta_loc": [
    0.0,
    0.0,
    0.0
   ],
   "delta_scale": [
    1.0,
    1.0,
    1.0
   ],
   "matrix_world": [
    [
     1.0,
     0.0,
     0.0,
     0.0
    ],
    [
     0.0,
     1.0,
     0.0,
     0.23125
    ],
    [
     0.0,
     0.0,
     1.0,
     0.0
    ],
    [
     0.0,
     0.0,
     0.0,
     1.0
    ]
   ],
   "matrix_parent_inverse": [
    [
     1.0,
     -0.0,
     0.0,
     -0.0
    ],
    [
     -0.0,
     1.0,
     -0.0,
     0.0
    ],
    [
     0.0,
     -0.0,
     1.0,
     -0.0
    ],
    [
     -0.0,
     0.0,
     -0.0,
     1.0
    ]
   ]
  }
 }
}

---


================================================================================
[USER MSG #37 · líneas 7607-7614 · 322 B]
# you asked

message time: 2026-11-15 18:43:58

2. Yo creo que ese no es el problema, si yo hago alt G para restaurar la posicion, no arregla nada, ademas, si yo borro los shapekeys, tampoco elimina el problema, si elimino los grupos de vertices, ahi si se elimina el problema, pero los huesos no controlan la malla.

---


================================================================================
[USER MSG #38 · líneas 7719-8094 · 16467 B]
# you asked

message time: 2026-11-15 18:53:10

Okay aqui van los resultados, tambien te voy a pegar los del script anterior:
host:
Lilia | parent=rig type=OBJECT bone=''
   world: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Lilia Low | parent=rig type=OBJECT bone=''
   world: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Hair | parent=rig type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Hair Low | parent=rig type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Eyes Low | parent=rig type=OBJECT bone=''
   world: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Eyebrows | parent=rig type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Eyebrows Low | parent=rig type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Eyelashes | parent=rig type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Eyelashes Low | parent=rig type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Teeth | parent=rig type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Teeth Low | parent=rig type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
this | parent=rig type=OBJECT bone=''
   world: (-0.22654, 0.14824, -0.96266, -0.41705, 0.97322, 0.07395, -0.21764, -0.34951, 0.03892, -0.98618, -0.16102, 0.03484, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.22654, 0.14824, -0.96266, -0.41705, 0.97322, 0.07395, -0.21764, -0.34951, 0.03892, -0.98618, -0.16102, 0.03484, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
this.001 | parent=None type=OBJECT bone=''
   world: (-0.24281, 0.15942, -0.95689, -0.41705, 0.96925, 0.08059, -0.23252, -0.34951, 0.04005, -0.98392, -0.17408, 0.03484, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, 0.24193, -0.0, 1.0, -0.0, 0.46126, -0.0, 0.0, 1.0, -1.47851, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.24281, 0.15942, -0.95689, -0.41705, 0.96925, 0.08059, -0.23252, -0.34951, 0.04005, -0.98392, -0.17408, 0.03484, 0.0, 0.0, 0.0, 1.0)
   pw   : None
char_grp | parent=None type=OBJECT bone=''
   world: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   basis: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : None
rig | parent=char_grp type=OBJECT bone=''
   world: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, 0.0, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)

{
 "action": "rigAction",
 "frame": 573,
 "n_fcurves": 262,
 "n_keys_total": 3276,
 "canales": {
  "pose.bones[\"c_head.x\"].rotation_euler": [
   [
    0,
    -0.151098,
    43
   ],
   [
    1,
    -1.056775,
    42
   ],
   [
    2,
    0.170141,
    42
   ]
  ],
  "pose.bones[\"c_head.x\"].location": [
   [
    0,
    0.0,
    3
   ],
   [
    1,
    0.0,
    3
   ],
   [
    2,
    0.0,
    3
   ]
  ],
  "pose.bones[\"c_neck.x\"].rotation_euler": [
   [
    0,
    0.019861,
    10
   ],
   [
    1,
    0.046715,
    10
   ],
   [
    2,
    -0.068485,
    10
   ]
  ],
  "pose.bones[\"c_neck.x\"].location": [
   [
    0,
    0.0,
    2
   ],
   [
    1,
    -0.037512,
    2
   ],
   [
    2,
    0.007678,
    2
   ]
  ],
  "pose.bones[\"c_eyelid_top.r\"].location": [
   [
    2,
    -0.009112,
    57
   ]
  ],
  "pose.bones[\"c_eyelid_top.l\"].location": [
   [
    2,
    -0.00695,
    54
   ]
  ],
  "pose.bones[\"c_eyelid_top_01.r\"].location": [
   [
    0,
    -0.005,
    1
   ],
   [
    1,
    0.0,
    1
   ],
   [
    2,
    0.0,
    1
   ]
  ]
 }
}

Cliente:
Lilia | parent=rig.001 type=OBJECT bone=''
   world: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, -0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Lilia Low | parent=rig type=OBJECT bone=''
   world: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Hair | parent=rig.001 type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, -0.23125, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Hair Low | parent=rig type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Eyes Low | parent=rig type=OBJECT bone=''
   world: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Eyebrows | parent=rig.001 type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, -0.23125, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Eyebrows Low | parent=rig type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Eyelashes | parent=rig.001 type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, -0.23125, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Eyelashes Low | parent=rig type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Teeth | parent=rig.001 type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, -0.23125, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
Teeth Low | parent=rig type=OBJECT bone=''
   world: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.99868, -0.0508, -0.00793, 0.0, -0.00714, 0.28986, -0.95704, 0.0, 0.05091, -0.95572, -0.28984, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
this | parent=rig.001 type=OBJECT bone=''
   world: (-0.22654, 0.14824, -0.96266, -0.41705, 0.97322, 0.07395, -0.21764, -0.58077, 0.03892, -0.98618, -0.16102, 0.03484, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, -0.23125, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.22654, 0.14824, -0.96266, -0.41705, 0.97322, 0.07395, -0.21764, -0.34951, 0.03892, -0.98618, -0.16102, 0.03484, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
this.001 | parent=None type=OBJECT bone=''
   world: (-0.24281, 0.15942, -0.95689, -0.41705, 0.96925, 0.08059, -0.23252, -0.34951, 0.04005, -0.98392, -0.17408, 0.03484, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, 0.24193, -0.0, 1.0, -0.0, 0.46126, -0.0, 0.0, 1.0, -1.47851, -0.0, 0.0, -0.0, 1.0)
   basis: (-0.24281, 0.15942, -0.95689, -0.41705, 0.96925, 0.08059, -0.23252, -0.34951, 0.04005, -0.98392, -0.17408, 0.03484, 0.0, 0.0, 0.0, 1.0)
   pw   : None
char_grp | parent=None type=OBJECT bone=''
   world: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   basis: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : None
rig | parent=char_grp type=OBJECT bone=''
   world: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pinv : (1.0, -0.0, 0.0, -0.0, -0.0, 1.0, -0.0, 0.0, 0.0, -0.0, 1.0, -0.0, -0.0, 0.0, -0.0, 1.0)
   basis: (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.23125, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
   pw   : (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
{
 "action": "rigAction.001",
 "frame": 573,
 "n_fcurves": 262,
 "n_keys_total": 3276,
 "canales": {
  "pose.bones[\"c_head.x\"].rotation_euler": [
   [
    0,
    -0.151098,
    43
   ],
   [
    1,
    -1.056775,
    42
   ],
   [
    2,
    0.170141,
    42
   ]
  ],
  "pose.bones[\"c_head.x\"].location": [
   [
    0,
    0.0,
    3
   ],
   [
    1,
    0.0,
    3
   ],
   [
    2,
    0.0,
    3
   ]
  ],
  "pose.bones[\"c_neck.x\"].rotation_euler": [
   [
    0,
    0.019861,
    10
   ],
   [
    1,
    0.046715,
    10
   ],
   [
    2,
    -0.068485,
    10
   ]
  ],
  "pose.bones[\"c_neck.x\"].location": [
   [
    0,
    0.0,
    2
   ],
   [
    1,
    -0.037512,
    2
   ],
   [
    2,
    0.007678,
    2
   ]
  ],
  "pose.bones[\"c_eyelid_top.r\"].location": [
   [
    2,
    -0.009112,
    57
   ]
  ],
  "pose.bones[\"c_eyelid_top.l\"].location": [
   [
    2,
    -0.00695,
    54
   ]
  ],
  "pose.bones[\"c_eyelid_top_01.r\"].location": [
   [
    0,
    -0.005,
    1
   ],
   [
    1,
    0.0,
    1
   ],
   [
    2,
    0.0,
    1
   ]
  ]
 }
}

---


================================================================================
[USER MSG #39 · líneas 8202-8221 · 801 B]
# you asked

message time: 2026-11-15 19:01:33

Salida host:
Lilia parent: rig | mods: [('Armature', 'rig'), ('Subdivisión', None)]
Lilia Low parent: rig | mods: [('Armature', 'rig')]
Hair parent: rig | mods: [('Armature', 'rig'), ('Subdivision', None)]
Eyelashes parent: rig | mods: [('Mirror', None), ('Armature', 'rig'), ('Subdivision', None)]
rig.001 existe: False | en escenas: [] | data: None | action: None

Salida cliente:
Lilia parent: rig.001 | mods: [('Armature', 'rig'), ('Subdivisión', None)]
Lilia Low parent: rig | mods: [('Armature', 'rig')]
Hair parent: rig.001 | mods: [('Armature', 'rig'), ('Subdivision', None)]
Eyelashes parent: rig.001 | mods: [('Mirror', None), ('Armature', 'rig'), ('Subdivision', None)]
rig.001 existe: True | en escenas: [] | data: rig | action: None

---


================================================================================
[USER MSG #40 · líneas 8309-8316 · 142 B]
# you asked

message time: 2026-11-15 19:05:33

Entendido, antes de consolidar todo el TDD, hay alguna discrepancia o decision faltante?

---


================================================================================
[USER MSG #41 · líneas 8394-8412 · 1119 B]
# you asked

message time: 2026-11-15 19:19:26

Ten en cuenta que cuando consolides el TDD, no solo va a ir lo del ledge, vas a tener que consolidar toda la informacion recabada durante todo el chat. Con lujo de detalle por mas minimo que sea. Absolutamente todo el chat. Ten en cuenta absolutamente todo lo aprobado y por que. 
1. D-44 Para R1
2. No se deberia crear una coleccion de sesion, no debe cambiar la jerarquia.
3. Okay.
4. Okay.
5. Es el comportamiento deseado, de hecho, el comportamiento actual del addon ya cubre el SRS (anteriormente README.MD), lo que importa ahora es corregir bugs o casos limite antes de la release 1 y tambien preparar la release 1 con features que no estaban contempladas en el SRS.
Te recomiendo leer el repositorio otra vez: https://github.com/Devangel-gonzalez/blender-sync
Huecos de cobertura:
#6 Okay.
#7 Si bien ahora funciona bien, es cierto que  el overlay debe escribir en la Action que realmente gobierna la armadura, vía el slot correcto
#8 El bug creo que viene de que el cliente escribe en el host.
#9 Creo que la informacion recabada ya responde a esa pregunta

---


================================================================================
[USER MSG #42 · líneas 9214-9224 · 535 B]
# you asked

message time: 2026-11-15 19:46:35

Esto no es un TDD, lo escribiste como una respuesta de una IA, por ejemplo en el punto 0.2 dijiste "l usuario confirmó que el addon actual ya cubre el SRS. Por tanto" En ningun TDD no vas a ver algo asi.
El README.MD va a ser renombrado a SRS.md asi que no hace falta mencionar README.MD.
Tampoco escribiste el punto 0.2 Audiencia que estaba en el TDD original.
Asegurate de consolidar absolutamente todo lo hablado en esta auditoria, todo con lujo de detalle. Que sea un TDD real

---


================================================================================
[USER MSG #43 · líneas 10823-10830 · 164 B]
# you asked

message time: 2026-11-15 21:07:12

Tengo una pregunta, aun no he leido todo el TDD, incluiste que la carpeta cache no debe ser la misma en local?

---


================================================================================
[USER MSG #44 · líneas 10863-10876 · 1424 B]
# you asked

message time: 2026-11-15 22:09:51

A que te refieres con: 4.8 Gestión de Actions en Blender 5.x
bl_types/bl_action.py implementa las siguientes salvaguardas en load():

Guard de recarga vacía: si el dump entrante contiene cero curvas y el Action local posee curvas, se conservan las existentes y se emite warning. El recuento se realiza sobre curvas, no sobre slots, dado que un payload con un slot de lista fcurves vacía supera una comprobación basada en presencia de slots.
Recuento de pérdida: keys_before = count_action_keyframes(datablock) permite registrar pérdidas silenciosas. La salvaguarda anterior solo cubre el caso de cero curvas; un payload parcial suprime lo que no transporta.
Reuso de slots: emparejamiento por (target_id_type, name_display). El identificador no sobrevive el round-trip porque slots.new() genera uno nuevo. El reuso evita el desmontaje y reconstrucción que dejaba la armadura sin animación evaluable y congelaba visiblemente el hueso en cada apply.
Rama de versión bpy.app.version >= (5,0,0): anim_utils.action_ensure_channelbag_for_slot, fcurves.find/new y poda de las curvas ausentes del dump, bajo el criterio de que el dump constituye la verdad completa del slot. La poda evita que sobreviva una curva inventada por el overlay —location y scale cuando el Host solo keyeó rotation— que quedaría orphanada tras el descarte del registro sin restauración.

---


================================================================================
[USER MSG #45 · líneas 10982-10989 · 183 B]
# you asked

message time: 2026-11-15 22:13:45

Pero eso es solo para el inicio? si al actualizar los keyframes por ejemplo al presionar la I para insertar, no genera problemas?

---


================================================================================
[USER MSG #46 · líneas 11066-11073 · 161 B]
# you asked

message time: 2026-11-15 22:16:37

Honestamente no entiendo que quieres arreglar si el addon ya funciona bien al momento de insertar keyframes

---


================================================================================
[USER MSG #47 · líneas 11111-11118 · 316 B]
# you asked

message time: 2026-11-15 22:20:58

Por favor, no adivines. Basate en la documentacion ya existente o en las decisiones tomadas. Estuve leyendo y corrigiendo algunas cosas del TDD hasta el 4.8. Investiga discrepancias existentes y actualiza el TDD, vamos a ir iterando hasta tener el TDD definitivo

---


================================================================================
[USER MSG #48 · líneas 11244-11725 · 41926 B]
# you asked

message time: 2026-11-15 22:26:00

Este es el texto antes de 4.8, dime si hay discrepancias y decisiones que deba tomar:
# Technical Design Document

# True Level: Playblast — Sistema de Live Sync para revisión de animación en Blender

| Campo                        | Valor                                                     |
| ---------------------------- | --------------------------------------------------------- |
| Documento                    | TDD-PLAYBLAST-001                                         |
| Versión del documento        | 1.0                                                       |
| Producto                     | True Level: Playblast                                     |
| Identificador de extensión   | `true_level_playblast`                                    |
| Versión objetivo             | 1.0.0                                                     |
| Maintainer                   | Soilent                                                   |
| Repositorio                  | `github.com/Devangel-gonzalez/blender-sync` · rama `main` |
| Revisión de código auditada  | `00b90a2` (12 nov 2026) · 28 commits                      |
| Especificación de requisitos | `SRS.md`                                                  |
| Plataforma de referencia     | Blender 5.2.2 · Windows 10                                |
| Plataforma mínima declarada  | Blender 4.5.0                                             |
| Licencia                     | `SPDX:GPL-3.0-or-later`                                   |
| Estado                       | Aprobado para implementación de la release 1.0.0          |
| Fecha de emisión             | 16 nov 2026                                               |

---

## 0. Control del documento

### 0.1 Propósito y alcance

Este documento especifica la arquitectura, los defectos identificados, las decisiones de diseño y los requisitos de implementación de la release 1.0.0 de True Level: Playblast, así como el diseño preservado para la actualización Phantom Keyframe Update.

El alcance cubre:

- Descripción del sistema tal como existe en la revisión auditada.
- Auditoría técnica completa con clasificación de severidad.
- Análisis de causa raíz de los tres defectos funcionales visibles, con evidencia numérica.
- Registro de hipótesis evaluadas y descartadas, con la evidencia que las invalida.
- Protocolo de verificación y errores de medición conocidos que deben evitarse.
- Registro de decisiones de diseño con justificación y alternativas consideradas.
- Especificación de implementación, criterios de aceptación y estrategia de validación.

Queda fuera del alcance de la release 1.0.0 la operación a través de internet, el modo Phantom Keyframe y el soporte de auto-keying, todos ellos especificados como trabajo diferido.

### 0.2 Audiencia

- **Mantenedor del proyecto**: responsable de la implementación, del orden de ejecución y de la aceptación de la release.
- **Colaboradores futuros**: requieren el mapa de arquitectura, el registro de decisiones y el registro de hipótesis descartadas para no reinvestigaciones.
- **Ingeniería de soporte**: requiere el protocolo de verificación y el operador de diagnóstico para atender reportes de rigs no contemplados.
- **Revisores técnicos**: requieren la trazabilidad entre defecto, evidencia, decisión y criterio de aceptación.

El documento asume conocimiento de la API de Blender (`bpy`), del grafo de dependencias y de Python. Los apartados de seguridad y de mecánica de deformación se desarrollan sin asumir experiencia previa en esas áreas.

### 0.3 Relación con el SRS

`SRS.md` constituye la especificación de requisitos del sistema y define doce secciones: información general, escenario de trabajo, restricciones fundamentales, Funcionalidad 1 (toggle global de commit/push), Funcionalidad 2 (Live Sync de Modo Pose), interacción entre ambas funcionalidades, prohibiciones explícitas, consideraciones de rendimiento, casos límite, estructura de archivos, dependencias y resumen ejecutivo.

**El sistema en la revisión auditada satisface el SRS.** El objeto de la release 1.0.0 no es implementar el SRS, sino:

1. Corregir defectos y casos límite que impiden la operación fiable.
2. Incorporar capacidades no contempladas en el SRS (modos de conexión adicionales, política de identidad, diagnóstico integrado, reparación de archivos dañados).

Este TDD complementa y enmienda el SRS. Las enmiendas se registran en §2.6. El SRS prevalece en todo lo no enmendado explícitamente.

Documentación legada sin valor normativo: `README2.MD` (duplicado), `test.MD` (marcador de posición). Documentos de apoyo con valor informativo: `Arquitectura.md`, `DesicionesDeDiseno.md` (diario de desarrollo, 07 nov 2026), `Discrepancias.md` (desviaciones especificación↔código).

### 0.4 Convenciones y notación

**Estados de requisito y decisión**

| Etiqueta      | Significado                                  |
| ------------- | -------------------------------------------- |
| `R1`          | Incluido en la release 1.0.0                 |
| `PKU`         | Phantom Keyframe Update                      |
| `FUT`         | Diferido sin fecha asignada                  |
| `ESTABLECIDO` | Decisión de no-cambio o aclaración normativa |
| `PENDIENTE`   | Acción requerida antes de la publicación     |
| `PROCESO`     | Norma de flujo de trabajo                    |

**Esquema de identificadores**

| Prefijo          | Dominio                                                |
| ---------------- | ------------------------------------------------------ |
| `INV-x`          | Invariante del sistema                                 |
| `A-xx`           | Defecto crítico de la auditoría                        |
| `P-xx`           | Hallazgo de rendimiento                                |
| `S-xx`           | Hallazgo de seguridad                                  |
| `M-xx`           | Hallazgo de empaquetado o mantenimiento                |
| `R-xx`           | Defecto menor                                          |
| `DEF-xx`         | Defecto funcional visible con causa raíz determinada   |
| `HI-xx`          | Hipótesis de diagnóstico evaluada y descartada         |
| `VE-xx`          | Verificación empírica ejecutada                        |
| `PM-xx`          | Error de medición conocido, a evitar                   |
| `D-xx` / `DD-xx` | Decisión de diseño (serie histórica y serie extendida) |
| `KI-xx`          | Defecto conocido aceptado en la release                |
| `AC-xx`          | Criterio de aceptación                                 |
| `E-xx`           | Enmienda al SRS                                        |

**Código**: los bloques marcados _(ilustrativo)_ requieren adaptación de nombres de helpers y accessors al código real. Los bloques sin marcar corresponden a modificaciones verificadas contra la revisión auditada.

**Referencias de código**: `archivo:línea` sobre la revisión `00b90a2`. Constituyen anclas de localización, no contrato estable.

**Tolerancia numérica**: toda comparación de magnitudes geométricas se realiza con tolerancia absoluta `1e-4`. Diferencias inferiores a `1e-5` se consideran ruido de recomputación de punto flotante y carecen de significado geométrico.

### 0.5 Trazabilidad

Cada defecto funcional visible (§6) referencia su evidencia (§6, §17), su hipótesis descartadas (§7), las decisiones que lo corrigen (§9) y sus criterios de aceptación (§16). El registro de decisiones (§9) constituye la fuente normativa única; ninguna decisión se considera vigente si no figura en él.

---

## 1. Información general del proyecto

### 1.1 Addon base

| Atributo                   | Valor                                                                                                             |
| -------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Nombre                     | Multi-User                                                                                                        |
| Versión base               | 0.8.2                                                                                                             |
| Autor original             | Swann Martinez (Slumber)                                                                                          |
| Repositorio upstream       | `gitlab.com/slumber/multi-user`                                                                                   |
| Extensión                  | `extensions.blender.org/add-ons/multi-user/`                                                                      |
| Documentación              | `slumber.gitlab.io/multi-user/index.html` · `multi-user.readthedocs.io`                                           |
| Estado declarado upstream  | «Under development, use it at your own risks. Currently tested on Windows platform.»                              |
| Arquitectura               | Cliente/servidor con replicación orientada a datos                                                                |
| Operaciones de repositorio | `commit`, `push`, `apply`, `lock`, `unlock`, `rm`, `add`, `purge_orphan_nodes`, expuestas por la capa `porcelain` |
| Permiso declarado          | Red, para sincronización de datos de escena                                                                       |

La librería `replication` fue reescrita para sustituir el transporte ZMQ por TCP sobre la biblioteca estándar de Python. Se distribuye como wheel de construcción propia. Sobre esa base se incorporó el motor Live Sync (`live_sync.py`, 63 202 bytes, 1 663 líneas).

### 1.2 Objetivo

Habilitar un flujo de revisión de animación en tiempo real en el que:

- El Host opera como editor y animador principal, con control libre de su timeline.
- El Cliente opera como visor, reproduciendo la animación en bucle continuo.
- Las ediciones interactivas de pose del Host (R/G/S en Modo Pose) se manifiestan en el Cliente como keyframe temporal en el frame específico de edición, integrado en su reproducción.
- El timeline del Cliente no se detiene, pausa ni altera bajo ninguna circunstancia del flujo de sincronización.

### 1.3 Motivación

El caso de uso es la revisión de animación. El animador trabaja una pose concreta mientras el revisor observa la animación completa en bucle, evaluando la edición en contexto junto con sus transiciones de entrada y salida.

### 1.4 Filosofía de diseño

**Principio rector**: la inserción de un keyframe constituye la expresión de intención de conservar una pose. La confirmación de una transformación R/G/S no constituye por sí sola dicha intención.

**Principio de operación**: el producto se destina a animadores 3D y debe asistir su flujo de trabajo sin introducir fricción. Se prohíbe como requisito de diseño: la exigencia de cuentas de usuario, la configuración manual de red, y la transferencia del archivo `.blend` por canales externos como paso necesario del flujo.

**Principio de extensibilidad**: el sistema debe operar con rigs de complejidad arbitraria, superiores a los del conjunto de pruebas. El código debe permitir la incorporación de correcciones ante rigs no contemplados mediante ampliación declarativa, no mediante reescritura.

### 1.5 Sistema de permisos

Multi-User gobierna la modificación mediante propiedad (`owner`) y bloqueo por datablock. Solo el propietario o un datablock común (`RP_COMMON`) puede modificarse. No existe modo global de solo lectura para clientes. La modificación no altera este sistema: el Host conserva la propiedad y el Cliente actúa como receptor pasivo. La función `can_publish` restringe la publicación al Host.

### 1.6 Glosario

| Término                       | Definición                                                                                                                                                   |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Host                          | Instancia editora. Timeline libre. Única con capacidad de publicación.                                                                                       |
| Cliente                       | Instancia visora. Timeline en bucle bajo control del usuario. Sin capacidad de publicación.                                                                  |
| Overlay / keyframe temporal   | Keyframe escrito por el Cliente en su Action para representar la edición del Host en el frame editado durante el stream activo. Feature core.                |
| Keyframe fantasma             | Keyframe temporal que persiste tras la finalización del stream sin que un push de repositorio lo reemplace. En R1 es un bug a eliminar; en PKU, una feature. |
| Keyframe real                 | Keyframe presente en el Dope Sheet del Host, transportado por porcelain.                                                                                     |
| Porcelain                     | Capa de abstracción de `replication` que expone las operaciones de repositorio.                                                                              |
| Canal live                    | Conexión TCP dedicada, en el puerto de sesión incrementado en uno, para el stream de poses, separado del canal de replicación.                               |
| Stream                        | Secuencia de transmisión de un hueso: `start` → `update`\* → `end`.                                                                                          |
| Adopción                      | Emparejamiento de un datablock local preexistente con su equivalente remoto y estampado del UUID del Host, en lugar de la creación de un duplicado.          |
| Desdoblamiento de referencias | Estado en el que distintos punteros de un mismo objeto resuelven a datablocks distintos que representan la misma entidad lógica.                             |
| Modo A / B / C                | Modos de conexión del Cliente: copia del archivo del Host / archivo recién abierto / archivo con contenido propio.                                           |
| R1                            | Release 1.0.0.                                                                                                                                               |
| PKU                           | Phantom Keyframe Update.                                                                                                                                     |

---

## 2. Escenario de trabajo y configuración

### 2.1 Roles y modos de conexión

| Rol / Modo       | Archivo de partida                                                   | Comportamiento del timeline                                          |
| ---------------- | -------------------------------------------------------------------- | -------------------------------------------------------------------- |
| Host (Editor)    | `.blend` original                                                    | Libre. Pausa, scrub y posicionamiento arbitrario. No opera en bucle. |
| Cliente — Modo A | Copia directa del `.blend` del Host                                  | Bucle continuo bajo control del usuario                              |
| Cliente — Modo B | `.blend` recién abierto, con objetos eliminados manualmente          | Bucle continuo bajo control del usuario                              |
| Cliente — Modo C | `.blend` con contenido propio (paisajes, otros personajes riggeados) | Bucle continuo bajo control del usuario                              |

Los tres modos constituyen requisito de la release 1.0.0. Cada modo ejercita una ruta distinta de resolución de identidad y produce un conjunto distinto de defectos.

**Característica del Modo B**: la eliminación de objetos mediante selección total y borrado suprime los objetos pero conserva los datablocks de datos (`Material`, malla del cubo, luz, cámara). Blender crea un datablock `Material` por defecto al abrir un archivo nuevo, lo que produce colisión de nombre con el datablock homónimo del Host.

**Característica del Modo A**: la copia realizada antes de iniciar la sesión no contiene UUIDs, o contiene UUIDs distintos de los del Host. La resolución por UUID falla y el sistema opera íntegramente por coincidencia de nombre.

**Característica del Modo C**: el archivo del Cliente contiene datablocks con nombres potencialmente coincidentes con los del Host pero semánticamente no relacionados. La resolución por nombre sin verificación estructural produce fusión indebida de contenido.

### 2.2 Restricciones fundamentales

Las siguientes restricciones proceden del SRS §3 y §7 y permanecen vigentes sin excepción.

| ID      | Restricción                                                                                                                                                                                                                                                                                                       |
| ------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| SRS-3.1 | Prohibido pausar, detener o alterar el timeline del Cliente. Prohibido ejecutar `is_animation_playing = False` y `frame_set()` como parte del flujo de Live Sync.                                                                                                                                                 |
| SRS-3.2 | Prohibido silenciar el hueso editado. Prohibido `fcurve.mute = True`. El hueso debe continuar animándose con normalidad.                                                                                                                                                                                          |
| SRS-3.3 | Prohibido el intercambio de Actions. Prohibido crear Actions vacías temporales, sustituir `animation_data.action` o desconectar la Action original. Los keyframes temporales se escriben dentro de la Action existente.                                                                                           |
| SRS-3.4 | Prohibida la creación masiva de keyframes. Se manipula un único keyframe temporal por hueso editado, en el frame del Host. El keyframe se actualiza, no se recrea.                                                                                                                                                |
| SRS-3.5 | La modificación temporal de la animación del Cliente es esperada y debe ser reversible. Los valores originales se respaldan en memoria antes de toda sobrescritura. La cancelación restaura íntegramente. La confirmación es reemplazada por el commit/push del repositorio. Excepción: el modo Phantom Keyframe. |
| SRS-3.6 | Prohibido `bone.keyframe_insert()`. Obligatorio `fcurve.keyframe_points.insert(frame, value, options={'FAST'})`. El stream debe emplear el canal TCP directo, sin pasar por `porcelain.commit()` ni `porcelain.push()`.                                                                                           |
| SRS-3.7 | Prohibido el acceso a `bpy.data` desde hilos de Python. Obligatorio el uso de `bpy.app.timers` y handlers nativos.                                                                                                                                                                                                |
| SRS-7.8 | Prohibido ejecutar commit/push por porcelain durante la transformación interactiva, antes de la confirmación.                                                                                                                                                                                                     |
| SRS-7.9 | Prohibido dejar keyframes temporales huérfanos. Toda modificación temporal se limpia por confirmación o por cancelación, salvo bajo el modo Phantom Keyframe.                                                                                                                                                     |

### 2.3 Sincronización de memoria

El sistema sincroniza el estado en memoria (`bpy.data`), no el archivo en disco. Al establecerse la conexión, el Cliente descarga los datablocks del servidor y los construye en su escena local mediante `porcelain.construct()` y `porcelain.apply()`.

**Restricción operativa**: queda prohibido abrir el mismo archivo físico desde una carpeta de red compartida. Blender bloquea los archivos `.blend` abiertos y la operación puede producir corrupción.

### 2.4 Flujo de conexión

1. El Host abre su archivo original e inicia el servidor desde el panel del addon.
2. El Cliente abre su archivo, introduce la dirección del Host y establece la conexión.
3. El Cliente descarga los datablocks, construye la escena local y **debe asignar los mismos UUIDs que el Host** para preservar la coherencia de rastreo.

El punto 3 constituye un requisito del SRS §2.2 que el sistema actual no satisface. Su incumplimiento es la causa raíz de DEF-02 (§6.2).

### 2.5 Visibilidad del overlay en el bucle del Cliente

El overlay escribe un único keyframe en cada hueso seleccionado en el frame del Host. El Cliente en reproducción continua manifiesta la edición al pasar el playhead por dicho frame. Este comportamiento es el especificado y el deseado; no se amplía a rangos de frames ni se retiene la pose en frames adyacentes.

### 2.6 Enmiendas al SRS

| ID   | Disposición del SRS                                                                                                                             | Enmienda                                                                                                                                                                  | Justificación                                                                                                 |
| ---- | ----------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| E-01 | §2.1 describe únicamente el modo copia                                                                                                          | Se reconocen tres modos de conexión (§2.1)                                                                                                                                | Los tres modos están soportados por el sistema y deben operar correctamente                                   |
| E-02 | §5.8 define la máquina de estados `IDLE → INTERACTING → RESOLVING → IDLE`                                                                       | La implementación define únicamente `IDLE` e `INTERACTING`. La resolución se ejecuta dentro de `_on_end`. El estado `RESOLVING` se declara especificado y no implementado | Divergencia documentada; no se requiere el estado adicional para satisfacer el comportamiento observable      |
| E-03 | §5.10 y §10 sitúan el motor en `libs/replication/live_sync.py`                                                                                  | El motor reside en la raíz del paquete: `live_sync.py`                                                                                                                    | Registrado en `Discrepancias.md`                                                                              |
| E-04 | §9, casos límite 08, 09 y 10: ante fallo de sincronización «el cliente simplemente se debe crear otra copia del .blend original y reconectarse» | Se rechaza como flujo prescrito. La resolución de identidad debe operar sin transferencia de archivo                                                                      | La transferencia por canal externo constituye fricción incompatible con §1.4, y se agrava en operación remota |
| E-05 | Denominación del producto: True Level: Reviewer                                                                                                 | True Level: Playblast                                                                                                                                                     | Decisión D-18                                                                                                 |
| E-06 | §5.7 especifica transporte de `matrix_basis`                                                                                                    | La implementación transporta canales crudos de transformación (location, rotation, scale)                                                                                 | Preservación de rotaciones de múltiples vueltas. Registrado en `Discrepancias.md`                             |
| E-07 | Especificación original de transporte ZMQ                                                                                                       | Transporte TCP sobre biblioteca estándar                                                                                                                                  | Registrado en `Discrepancias.md`                                                                              |

---

## 3. Invariantes del sistema

Las invariantes constituyen propiedades que el sistema debe satisfacer en todo estado alcanzable. La totalidad de los defectos críticos identificados corresponde a la violación de una de ellas.

### INV-1 · Soberanía del Host

Ninguna acción de un Cliente (conexión, aplicación de datos, resolución de dependencias) puede mutar el archivo `.blend` del Host.

_Violaciones constatadas_: DEF-03 (§6.3), casos 2A y 2B del diario de desarrollo, verificación VE-05.

### INV-2 · Identidad por UUID

El UUID constituye la única identidad válida entre peers. El nombre es un atributo cosmético y nunca determina identidad. Ningún datablock local se renombra para acomodar un datablock remoto.

_Violaciones constatadas_: duplicación de colecciones y actions (casos 1A, 2A), creación de `rig.001` (DEF-02), colisión con `Material` por defecto (caso 2B).

### INV-3 · Integridad del contenido local

El contenido local del Cliente no se destruye ni se sobrescribe sin consentimiento explícito.

La invariante protege **datos**, no **interacción**. El Cliente puede seleccionar armaduras y huesos, entrar en Modo Pose, navegar el viewport e inspeccionar el estado; dicha interacción es necesaria para observar la generación de keyframes en vivo.

**Corolario INV-3.1**: la interacción del Cliente nunca genera publicaciones. La selección de huesos en el Cliente produce actualizaciones del depsgraph que el handler debe descartar por la vía de `can_publish`.

### INV-4 · Adopción sobre recreación

Cuando el Cliente ya posee el datablock correspondiente, este se actualiza. No se descarta ni se crea una instancia nueva.

_Violaciones constatadas_: recreación de colecciones con sufijo `.001` y consiguiente pérdida de sus flags de restricción (§6.4).

### INV-5 · Evaluación frente a simulación

El Cliente evalúa; la simulación local constituye una capa de evaluación, no una divergencia de datos.

El Cliente puede activar y desactivar simulación de física (Wiggle Bones u otros) para evaluar la animación junto con la simulación. El resultado de dicha simulación nunca se commitea ni se pushea, y no se confunde con una actualización del Host ni con una edición local a sincronizar.

**Nota de implementación**: el estado efectivo de la simulación se lee del ajuste de **escena** del addon de física, no de la propiedad personalizada por hueso. La coexistencia de `wiggle_mute = 0` a nivel de hueso con silenciamiento a nivel de escena es un estado válido y observado.

---

## 4. Arquitectura del sistema en la revisión auditada

### 4.1 Mapa de componentes

```
blender-sync/
├── __init__.py                 2 355 B   registro de extensión
├── blender_manifest.toml         802 B   manifiesto (§4.11)
├── live_sync.py               63 202 B   motor Live Sync · 1 663 líneas
├── handlers.py                16 769 B   on_scene_update, can_publish, filtros
├── timers.py                  20 021 B   temporizadores (§4.7)
├── operators.py               44 005 B   operadores y registro de handlers
├── preferences.py             24 988 B   SessionProps, SessionPrefs
├── shared_data.py              1 736 B   SessionData
├── ui.py                      31 620 B   paneles
├── presence.py                19 109 B   overlays de presencia
├── utils.py                    6 658 B
├── environment.py              1 005 B   detección de IP
├── icons/                      7 PNG + registro de preview collection
├── bl_types/                             serializadores por tipo
│   ├── bl_object.py           38 005 B
│   ├── dump_anything.py       26 712 B   Dumper/Loader genéricos
│   ├── bl_material.py         22 776 B
│   ├── bl_action.py           22 423 B
│   ├── bl_scene.py            20 224 B
│   ├── bl_gpencil*.py         36 985 B   (tres variantes)
│   ├── bl_mesh.py              7 840 B
│   ├── bl_armature.py          7 536 B
│   ├── bl_curve.py             7 162 B
│   ├── bl_image.py             5 928 B
│   ├── bl_collection.py        4 772 B
│   ├── bl_datablock.py         1 920 B   resolución de identidad
│   └── (18 tipos adicionales)
├── replication/                          ⚠ vendorizado, uso exclusivo del IDE
│   ├── net.py                 23 502 B   ⚠ código muerto, sombreado por net/
│   ├── net/__init__.py        23 192 B   transporte TCP efectivo
│   ├── server.py              30 023 B
│   ├── interface.py           16 315 B
│   ├── porcelain.py           15 681 B
│   ├── repository.py          10 182 B
│   ├── protocol.py             7 961 B
│   ├── objects.py              5 604 B
│   ├── ttl.py                  2 259 B
│   ├── constants.py            1 725 B
│   ├── utils.py                1 396 B
│   ├── exception.py            1 294 B
│   └── __init__.py               757 B   __version__ = "0.10.2"
├── deepdiff/                             ⚠ vendorizado, uso exclusivo del IDE
├── orderly_set/                          ⚠ vendorizado, uso exclusivo del IDE
├── wheels/
│   ├── replication-0.10.3-py3-none-any.whl    55 262 B
│   ├── deepdiff-8.1.1-py3-none-any.whl        84 655 B
│   └── orderly_set-5.2.3-py3-none-any.whl     12 024 B
├── tests/test_live_sync.py    60 649 B   arnés de verificación en Blender
├── SRS.md                     45 145 B   especificación de requisitos
├── README2.MD                 45 221 B   duplicado legado
├── Arquitectura.md            11 309 B
├── DesicionesDeDiseno.md      22 618 B   diario de desarrollo
├── Discrepancias.md            7 948 B
├── test.MD                         9 B   marcador de posición
└── 4 × reportes de sesión .txt          ≈ 607 765 B
```

### 4.2 Capa de replicación

**Transporte**: TCP sobre `socket`, `selectors` y `queue` de la biblioteca estándar.

**Formato de cable por mensaje**:

```
4 bytes  número de chunks (unsigned, big-endian)
por cada chunk:
  4 bytes  longitud del payload (unsigned, big-endian)
  N bytes  payload
```

**Handshake de conexión**, emitido una vez inmediatamente tras el connect y leído una vez tras el accept:

```
4 bytes  longitud de la identidad (unsigned, big-endian)
N bytes  identidad
1 byte   rol  (ROLE_COMMAND | ROLE_DATA | ROLE_TTL)
```

**Topología de puertos**: puerto único para todos los roles. Valor por defecto 5555. El servidor de replicación autentica mediante contraseña de sesión.

**Resolución de dirección**: el Host inicia el servidor y conecta a `127.0.0.1`. El Cliente conecta a la dirección del Host. `environment.get_ip()` determina la interfaz principal mediante un socket UDP conectado a `8.8.8.8` sin envío de datos.

**Manipulación de `sys.path`**: `replication/server.py:30` ejecuta `sys.path.insert(0, str(replication_lib.parent))`; `replication/ttl.py:28-29` ejecuta dos `sys.path.append`. Ambos precedidos del comentario `# REFACTOR: remove this in favor of a better env setup`. Constituyen código heredado con riesgo de sombreado de módulos de otros addons.

### 4.3 Canal Live Sync

**Topología**: el Host instancia `LiveSyncBroadcaster`, servidor TCP con bind en `0.0.0.0` y puerto `remote.port + 1` (5556 por defecto). El Cliente instancia `LiveSyncReceiver`, que conecta a `remote.address`.

**Direccionalidad**: unidireccional Host→Cliente. El broadcaster exclusivamente emite; el receiver exclusivamente lee. El Cliente no transmite datos que se apliquen.

**Entramado**: frames con prefijo de longitud, decodificados por `FrameDecoder`, con límite `MAX_MESSAGE_SIZE = 1 MB`. Payload en JSON. Un payload malformado produce `ValueError`, capturado y tratado como reconexión.

**Tipos de mensaje**:

| Tipo     | Contenido                                           | Semántica                          |
| -------- | --------------------------------------------------- | ---------------------------------- |
| `start`  | `armature_uuid`, `bone`, `frame`, canales iniciales | Apertura del stream de un hueso    |
| `update` | `armature_uuid`, `bone`, `frame`, canales crudos    | Actualización de la transformación |
| `end`    | `armature_uuid`, `bone`, `is_cancelled`             | Cierre del stream                  |

La clave de overlay es el par `(armature_uuid, bone_name)`. El Cliente resuelve la armadura por UUID, con fallback a `get_datablock_from_uuid`, y el hueso **por nombre** dentro de esa armadura.

**Canales crudos**: la transformación se transmite descompuesta en location, rotation y scale sin normalizar, preservando rotaciones de múltiples vueltas. El arnés de verificación ejercita el round-trip de matrices.

**Constantes del canal**:

| Constante                | Valor | Función                                                    |
| ------------------------ | ----- | ---------------------------------------------------------- |
| `UPDATE_INTERVAL`        | 1/60  | Periodo de emisión de updates                              |
| `HEARTBEAT_INTERVAL`     | 0.1   | Red de seguridad por hueso en reposo (10 Hz)               |
| `TRANSFORM_IDLE_TIMEOUT` | 1.0   | Umbral de inactividad de movimiento (`:97`)                |
| `MAX_DRAIN_PER_TICK`     | 256   | Mensajes drenados por tick                                 |
| `MAX_MESSAGE_SIZE`       | 1 MB  | Límite de frame                                            |
| `SOCKET_TIMEOUT`         | 1.0   | Timeout de `sendall`                                       |
| `RECONNECT_INTERVAL`     | 1.0   | Periodo de reintento del receiver                          |
| Timeout de `accept`      | 0.1   | Cadencia efectiva de vaciado de la cola de salida (`:270`) |

### 4.4 HostPoseStreamer

Máquina de estados con dos estados: `IDLE` e `INTERACTING`.

| Método              | Línea | Responsabilidad                                                                             |
| ------------------- | ----- | ------------------------------------------------------------------------------------------- |
| `_begin`            | —     | Captura del snapshot de `matrix_basis` y apertura de streams                                |
| `tick`              | 492   | Orquestación por tick; cálculo de `transform_active` (`:533-537`)                           |
| `_motion_stalled`   | 544   | Tras superar el umbral de inactividad, devuelve `not _pose_differs_from_snapshot()`         |
| `_update_selection` | 635   | Comparación de nombres seleccionados; emisión de `start`/`end` por hueso añadido o retirado |
| `_update`           | —     | Lectura de la pose vía `evaluated_get` sobre `_active_armature()`; emisión de updates       |
| `_finish`           | —     | Cierre de todos los streams activos                                                         |

**Propiedad de `_motion_stalled`**: una pose confirmada no retorna al snapshot. En consecuencia `transform_active` permanece verdadero mientras el hueso continúe seleccionado. Este comportamiento es correcto para el mantenimiento del stream, e inadecuado como señal de finalización de drag a efectos de publicación.

**Cálculo de `is_cancelled`**: se determina en el Host comparando la pose actual contra el snapshot inicial en el momento del cierre.

### 4.5 ClientPoseApplier

**Drenado de la bandeja**: `_drain_inbox` realiza coalescido, conservando únicamente el último `update` por hueso dentro de cada lote, hasta `MAX_DRAIN_PER_TICK`. Los mensajes `start` y `end` preservan su orden relativo. El conjunto `_ended` impide la resurrección de un overlay tras su cierre.

**Escritura del overlay**: `_set_keyframe` localiza el punto mediante `_find_point` (tolerancia `0.5`, `:905`), respalda `co` y handles, escribe el valor y ejecuta `fcurve.update()`. Registra las curvas creadas. `_restore` revierte la operación, eliminando puntos y curvas creados o restaurando los respaldos.

**Cierre del stream**: `_on_end` (`:1133`) evalúa `is_cancelled` (`:1148`). En cancelación, restaura. En confirmación, **retiene el keyframe, descarta los respaldos y extrae el edit del registro**. Esta rama constituye el origen de A-02.

**Supresión de ecos**: `_suppress_depsgraph` añade el UUID de la armadura a `shared_data.session.applied_updates` para que la actualización local inducida no se reclasifique como cambio remoto.

**Invalidación**: `invalidate_overlays` (`:1395`) descarta el registro **sin restaurar**, dado que la recarga del Action ya sustituyó los datos. `cleanup` (`:1388`) restaura los overlays vivos.

### 4.6 LiveSyncEngine

| Método                  | Línea | Responsabilidad                                         |
| ----------------------- | ----- | ------------------------------------------------------- |
| `_endpoint_for_session` | —     | Deriva `(remote.address, remote.port + 1, is_host)`     |
| `_sync_transport`       | 1467  | Creación y destrucción del transporte según rol         |
| `_transport_alive`      | 1504  | Comprobación de vitalidad del transporte                |
| `tick`                  | 1511  | Orquestación por tick de streamer, applier y transporte |
| `shutdown`              | 1603  | Cierre ordenado                                         |

Accessors de módulo: `is_host()` (`:121`), `interactive_transform_active()` (`:126`), `pose_stream_active()`, `is_streaming()`, `tick()` (`:1629`), `invalidate_overlays()` (`:1651`), `shutdown()` (`:1661`). Instancia única `engine`. `LiveSyncTimer` se registra para ambos roles.

### 4.7 Integración con el addon base

**Handler de escena**: `on_scene_update` se registra en `depsgraph_update_post` durante `initialize_session` y se retira en `on_connection_end`.

**Gate de transformación** (`handlers.py:170-174`):

```python
dragging = live_sync.interactive_transform_active() is not None
if dragging:
    return
```

**Filtro de streaming** (`handlers.py:268`): durante el estado `INTERACTING` se omiten los commits de Object y Armature; los commits de Action permanecen habilitados.

**Control de publicación**: `can_publish` restringe al Host.

**Dependencias de animación**: `push_animation_dependencies` ejecuta force-push únicamente ante datos stranded. Un force-push transmite el nodo completo, lo que provoca la reconstrucción del Action en el Cliente vía `BlAction.load` y la destrucción de los overlays activos.

**Temporizadores**:

| Temporizador                | Periodo                          | Observaciones                                                       |
| --------------------------- | -------------------------------- | ------------------------------------------------------------------- |
| `ApplyTimer`                | `settings.depsgraph_update_rate` | Aplicación de actualizaciones entrantes                             |
| `SessionListenTimer`        | 0.001                            | Escucha de sesión                                                   |
| `LiveSyncTimer`             | —                                | Invoca `engine.tick`; blindado ante excepciones por captura interna |
| `DynamicRightSelectTimer`   | —                                | Accede a `bpy.data.window_managers['WinMan'].windows[0]`            |
| `SessionBackupTimer`        | —                                | Respaldos de sesión                                                 |
| `ContinuousActionPushTimer` | 0.4                              | **No registrado. Código muerto** (`timers.py:441`)                  |

`Timer.main` desconecta la sesión ante cualquier excepción no capturada.

**Operador de armado**: `SessionToggleLiveSync` ejecuta commit y `porcelain.push(force=True)` de forma inmediata sin someterse a `can_publish`.

---


================================================================================
[USER MSG #49 · líneas 11835-11855 · 216 B]
# you asked

message time: 2026-11-15 23:06:22

E. 
1 (a)
2 (a)
3 (a)
4 registrarla
5 okay
6 (b)
G.
C-02 No lo se, tendrias que revisar el codigo
X-07 No lo se
T-03 No lo se

X-01 Explicame
DD-06  Que propones?

---


================================================================================
[USER MSG #50 · líneas 12084-12092 · 574 B]
# you asked

message time: 2026-11-15 23:15:36

3. X-01 Correcto, puede que en el host en un hueso solo hayan keyframes de posicion, pero el addon en el cliente tiene que crear las demas, por ejemplo, el usuario puede querer ver que pasa si lo escala o lo rota a pesar de que en el hueso no tenga insertados los keyframes en rotacion o escala. O tambien puede que en un hueso no haya ningun keyframe insertado, aun asi debe funcionar como lo descrito previamente. Este comportamiento ya era asi antes de escribir este TDD.
4. Tengo que decidir algo aqui? que sugieres?

---


================================================================================
[USER MSG #51 · líneas 12187-12197 · 357 B]
# you asked

message time: 2026-11-15 23:23:38

No entendi que implica cada una de las opciones (i) (ii) (iii)  que me diste.
DD-06 puntos 1 y 2 que recomiendas y por que?
DD-06 directorio base que recomiendas?
Tramo §4.8 en adelante da igual porque no corregi ni lei nada en adelante, se supone que ya lo tienes tu porque tu lo hiciste en este chat.

---


================================================================================
[USER MSG #52 · líneas 12327-12334 · 354 B]
# you asked

message time: 2026-11-15 23:35:46

No hay que podar ninguna curva que haya inventado el keyframe temporal mientras el keyframe temporal siga ahi, si se borraran las curvas del keyframe temporal, el addon perderia su proposito y su feature core de evaluar la animacion. El addon ya funciona como lo descrito, no se que quieres arreglar.

---


================================================================================
[USER MSG #53 · líneas 12368-12375 · 256 B]
# you asked

message time: 2026-11-15 23:42:00

Hay algo mas que necesitemos corregir antes de consolidar el TDD? Cualquier pregunta que tengas, consulta el comportamiento en el SRS, contrastalo con el codigo existente, si no queda claro, preguntame.

---


================================================================================
[USER MSG #54 · líneas 12529-12538 · 286 B]
# you asked

message time: 2026-11-15 23:50:08

2. Se supone que ya funciona, honestamente no se como internamente y no se que quieres que diga si la respuesta ya esta en el codigo.
3. Investiga la mejor decision.
4. Lee el codigo https://github.com/Devangel-gonzalez/blender-sync

---


================================================================================
[USER MSG #55 · líneas 12740-12752 · 329 B]
# you asked

message time: 2026-11-16 00:32:48

5. Si no hay un slot, se da a entender que no hay una animacion, por lo que no hay una curva que evaluar, la curva se genera sola y blender la evalua sola cuando se genera el keyframe temporal. No se que quieres arreglar aqui.
7. 
1 No entendi
2 No entendi
3 ???
4 No entendi

---


================================================================================
[USER MSG #56 · líneas 12854-12861 · 552 B]
# you asked

message time: 2026-11-16 00:38:47

de donde salio hide_select? El Host transforma los huesos que tiene seleccionados, mientras que el cliente puede seleccionar cualquier hueso incluido los que el host esta editando, permitiendole ver como el host esta trabajando sobre el. Esto es algo que ya habiamos hablado en este mismo chat. Me preocupa que como en este mismo caso, haya otros en los que ya hemos hablado y ya haya quedado clarificado, y aun asi te pongas a inventar cosas en ves de volver a leer lo que ya dijimos en este chat.

---


================================================================================
[USER MSG #57 · líneas 12921-12928 · 322 B]
# you asked

message time: 2026-11-16 00:43:44

Ahora entiendo, explico el comportamiento con hide_select , cuando algo en el host esta en hide_select o esta deshabilitado en vistas etc, cuando el cliente se conecta, los objetos aparecen activados yhabilitados en vistas etc, no se transmiten los estados al cliente.

---


================================================================================
[USER MSG #58 · líneas 12968-12975 · 124 B]
# you asked

message time: 2026-11-16 00:46:37

Hay alguna otra discrepancia que identificar antes de escribir el TDD?

---


================================================================================
[USER MSG #59 · líneas 13103-13110 · 460 B]
# you asked

message time: 2026-11-16 00:54:15

Consolida el TDD, asegurate de ser extremadamente detallado. Lee absolutamente todo desde el principio de este chat, ten en cuenta absolutamente todo lo hablado en este chat. Puedes tardarte 20 minutos, lo que importa es que le TDD quede perfectamente consolidado, cuando creas que tienes el TDD consolidado, vuelve a leer todo, incluido el SRS junto con las correcciones ya dadas y contrastala con el TDD.

---


================================================================================
[USER MSG #60 · líneas 14548-14555 · 205 B]
# you asked

message time: 2026-11-16 01:06:36

Okay, te pregunto: estas completamente seguro que todo lo discutido en este chat de principio a fin quedo consolidado en el TDD que acabas de escribir?

---


================================================================================
[USER MSG #61 · líneas 14602-14609 · 84 B]
# you asked

message time: 2026-11-16 01:23:05

Consolida de nuevo todo el TDD

---


================================================================================
[USER MSG #62 · líneas 16146-16154 · 289 B]
# you asked

message time: 2026-11-16 01:34:47

Okay, te pregunto: estas completamente seguro que todo lo discutido en este chat de principio a fin quedo consolidado en el TDD que acabas de escribir?
Que crees que es mejor para el nombre True Level: Playblast o True Level: Playback?

---


================================================================================
[USER MSG #63 · líneas 16220-16227 · 428 B]
# you asked

message time: 2026-11-16 01:41:03

Entendido, en lo que reviso el TDD, puedes revisar discrepancias entre lo que dice el SRS y lo es realmente el codigo? Porque al usar el addon, funciona como se describe actualmente en el SRS, pero internamente desconozco si ese es el caso, por ejemplo, originalmente el SRS decia que usaba ZMQ, pero en el codigo se cambio a TCP, posteriormente en el SRS se corrigio a TCP.

---


================================================================================
[USER MSG #64 · líneas 16393-16400 · 182 B]
# you asked

message time: 2026-11-16 01:47:10

Ten en cuenta que el codigo de SRS no es la verdad absoluta, lo que si es verdad absoluta es el comportamiento esperado descrito

---


================================================================================
[USER MSG #65 · líneas 16449-16470 · 1787 B]
# you asked

message time: 2026-11-16 02:17:21

0.3 deberia quedar asi? 
### 0.3 Relación con el SRS

`SRS.md` constituye la especificación de requisitos y define doce secciones: información general, escenario de trabajo, restricciones fundamentales, Funcionalidad 1, Funcionalidad 2, interacción entre funcionalidades, prohibiciones explícitas, consideraciones de rendimiento, casos límite, estructura de archivos, dependencias y resumen ejecutivo.

El SRS especifica comportamiento esperado. Cuando la implementación difiere del texto del SRS pero satisface el comportamiento esperado, el texto se enmienda (E-xx). Cuando la implementación no satisface el comportamiento esperado, se registra como defecto (A-xx, DEF-xx) o como defecto conocido (KI-xx). El pseudocódigo, las rutas de archivo y los nombres de función del SRS son ilustrativos, no normativos.  

**El sistema en la revisión auditada satisface el comportamiento observable especificado en el SRS, y presenta un incumplimiento literal registrado en §2.4** (asignación de UUIDs idénticos). El objeto de la release 1.0.0 no es implementar el SRS, sino:

1. Corregir defectos y casos límite que impiden la operación fiable.
2. Incorporar capacidades no contempladas en el SRS (modos de conexión adicionales, política de identidad, diagnóstico integrado, reparación de archivos dañados).

Este TDD complementa y enmienda el SRS. Las enmiendas se registran en §2.6. El SRS prevalece en todo lo no enmendado explícitamente.

Documentación legada sin valor normativo: `README2.MD` (duplicado), `test.MD` (marcador de posición). Documentos de apoyo con valor informativo: `Arquitectura.md`, `DesicionesDeDiseno.md` (diario de desarrollo), `Discrepancias.md` (desviaciones especificación↔código).

---
