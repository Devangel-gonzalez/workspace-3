# 21 decisiones basadas en el documento Decisiones_SRS-v2.md

(Me gusta que hayas hecho un documento que describa cada una de las decisiones y que implican, me gusta tu proactividad).  
Reflexionando sobre hacia donde estamos llevando este ADDON, me estoy dando cuenta la funcionalidad de los toggles de F1 es completamente innecesario (ya esta programado pero deberiamos abandonar su soporte, posteriormente en un futuro, tal vez para la Phantom Keyframe Update consolidarlo). Dejame explicarme, actualmente cuando el host inicia la sesion, y el cliente se conecta, en ambas instancias ambos tienen 2 botones: `Live Sync` con mensaje `Turn the per-datablock commit/push buttons into toggles that push continuosly on every detected change.` con `Icon: UV_SYNC_SELECT` (es la feature de F1, incluso creo que el nombre esta mal porque la funcion live sync pertenece al canal rapido TCP); al lado esta otro boton llamado `Pose Live Sync` con mensaje `Stream in-progress Pose Mode transform (R/G/S) to viewers as a temporary keyframe on the edited frame.` con `Icon: POSE_HLT` (esta es nuestra feature insignia). Tanto en el Host como en el cliente, al conectarse, tienen activado `Pose Live Sync` y desactivado el boton `Live Sync`. Lo curioso es que el addon funciona perfectamente de esta manera con `Pose Live Sync` activado por si solo. Cuando el Host hace sus transformaciones, el cliente las recibe correctamente, incluso cuando el hueso no tiene action ni keyframe, la transformacion y el keyframe temporal junto con su acction son creados al seleccionarse, y si de dejan de seleccionar, son limpiados automaticamente si no hubo una insersion de keyframe. Y si insertas o eliminas keyframes en el host, tambien se transmiten las confirmaciones al cliente por medio de porcelain sin necesidad de que `Live Sync` de F1 esté activado. Esto es un comportamiento esperado e ideal. Ademas, la razon por la que en primer lugar se creo el segundo canal TCP es porque los commits constantes de las transformaciones probocaban un lag masivo. Creo que la vision está en lograr una tranmisión de datos inteligente por encima de la transmision de commits masivos. (No estoy diciendo que deberiamos abandonar porcelain ni los commits, de hecho son parte fundamental de True Level: Playblast, solo estoy diciendo que F1 y mas en concreto su funcion de los toggles (aunque ya este implementado) no es tan importante como creiamos. Solo hay que tener cuidado de que al momento de quitarle soporte, no rompa lo que ya funciona). Aun así lo descrito en F1 puede contener informacion valiosa.

1. 21 Decisiones  
    DEC-01: Seleccion, importante que el usuario puede tanto seleccionar un solo hueso, como varios, incluso seleccionar varias armaduras y a su vez seleccionar varios huesos, me parece que ya lo habia hablado en la auditoria pero esta bien que lo preguntes para que quede claro. Me parece que actualmente no funciona la seleccion multiple de armaduras, solo transporta la ultima armadura seleccionada (no estoy seguro) pero si soporta la seleccion multiple de huesos (Aun asi es un aspecto delicado y se debe tener en cuenta el cuidar que ese comportamiento se mantenga).  
    DEC-02: No estoy seguro, pero creo que la razon de que dice "El keyframe temporal se mantiene momentáneamente" es porque al dejar de dragear o confirmar pose (sin insertar keyframe), el usuario todavia puede decidir si insertar keyframe o no, mientras todavia no decide, el keyframe temporal debe permanecer hasta que el usuario decide si insertar, moverse en el dope sheet etc. Si te refieres a eso, entonces reescribe para que tenga sentido.
   DEC-03: De hecho el codigo ya soporta multiples huesos como se es esperado, entonces elijo a.
   DEC-04: elijo a.
   DEC-05: elijo a.
   DEC-06: De hecho lo de los permisos es algo que viene de Multi-User, mientras que can_publish() es de nuestra implementacion, hay que reformular, elijo a.
   DEC-07: Es un defecto a corregir, elijo a.
   DEC-08: elijo a.
   DEC-09: Corrigeme si estoy equivocado, pero hice un test en un rig que si tiene `action` y `keyframes` en algunos huesos y en otros no: En el cliente:cuando selecciono un hueso que aun no tiene keyframes asignados pues no sale con `action`, y en el Host cuando selecciono ese mismo hueso sin `keyframes` ni `action`, en el cliente se crea un `action` y los `keyframes` como es previsto, y cuando el host deja de seleccionar el hueso, el `action` y el keyframe se limpian, es un comportamiento esperado. Asi que creo que es falso decir que "no crea ninguna Acción", pero no estoy seguro.

   DEC-10: elijo a. Pero desconozco si las curvas que se crean en el cliente sean explicitamente porque el addon se lo dice a traves de codigo, o si las crea el keyframe temporal por el simple hecho de ser un keyframe insertado en el dope sheet por lo que blender automaticamente deberia de crear la curva, o por lo menos era lo que se tenia en mente al crear la feature del keyframe temporal.

   DEC-11: elijo a.

   DEC-12: elijo a. Son 7 interruptores de restriccion `Type: bool` distingue entre `Collection` y objetos:
   `Collection`:
   - `class bpy.types.LayerCollection(bpy_struct)` `exclude` Exclude from view layer.
   - `class bpy.types.Collection(ID)` `hide_select` Disable selection in viewport.
   - `class bpy.types.LayerCollection(bpy_struct)` `hide_viewport` Temporarily hide in viewport.
   - `class bpy.types.Collection(ID)` `hide_viewport` Globally disable in viewports.
   - `class bpy.types.Collection(ID)` `hide_render` Globally disable in renders.
   - `class bpy.types.LayerCollection(bpy_struct)` `holdout` Mask out objects in collection from view layer.
   - `class bpy.types.LayerCollection(bpy_struct)` `indirect_only` Objects in collection only contribute indirectly (through shadows and reflections) in the view layer.

   `Objetos` (al parecer solo hay 4):
   - `class bpy.types.Object(ID)` `hide_select` Disable selection in viewport.
   - `class bpy.types.LayerCollection(bpy_struct)` `hide_viewport` Temporarily hide in viewport.
   - `class bpy.types.Object(ID)` `hide_viewport` Globally disable in viewports.
   - `class bpy.types.Object(ID)` `hide_render` Globally disable in renders.
     Esta informacion la saqué de `https://docs.blender.org/api/5.2/`.

   Tambien hay que tener en cuenta DATA de la armadura y otras cosas que aun no he contemplado.

   DEC-13: Los toggles son una funcion que ya no quiero darle soporte. Sin embargo hay que solucionar problemas como que el cliente sigue publicando. Ademas, las texturas del host se cambiaban a pesar de que tanto el host como el cliente tenian desactivada la opccion de ` Live Sync` y los toggles.

   DEC-14: elijo a.
   DEC-15: elijo a.
   DEC-16: elijo a.
   DEC-17: elijo a. Voy a retirar README.MD del repo.
   DEC-18: Tienes razon, son notas que eran provisionales que no sabia donde poner. Para ponerte en contexto, la parte del roadmap no sabia donde ponerla y ademas estaba experimentando, estaba pensando como seria la update posterior a PKU y tambien como se veria con otros productos True Level:, la razon por la que hay texto explicando el datalink y tws de los aviones, es porque la update siguiente de PKU la quiero enfocar para el soporte de internet, y se me estaban ocurriendo nombres, `Datalink TWS Update`, porque vi un parecido lo que quiero hacer con la update con este comportamiento en war thunder `Cuando un avion tiene TWS lanza varios misiles fox 3 y cada misil va a distintos objetivos al mismo tiempo, mientras que el avion sigue enviando la informacion a todos los misiles al mismo tiempo a traves del datalink`.  
   En el juego (y en la aviación militar), ese mecanismo se llama guía multiobjetivo mediante TWS + Datalink (en inglés se suele conocer como Multi-Target Engagement o Simultaneous Engagement usando TWS y DL).
   El proceso funciona combinando tres elementos clave:
   • TWS (Track While Scan / Seguimiento mientras escanea): Es la capacidad del radar para seguir rastreando todo el espacio aéreo (creando "trazas" o soft-locks de múltiples enemigos) sin tener que fijar el haz en uno solo.
   • Canales de Datalink (DL): Mientras el radar sigue escaneando, envía actualizaciones de posición (velocidad y rumbo de cada objetivo) por radiofrecuencia a cada misil en el aire de forma independiente. En la interfaz de War Thunder verás que en tu radar aparecen líneas o indicadores conectando cada misil con su objetivo asignado mientras mantengas a los enemigos dentro de tu cono de escaneo.
   Y pues el comportamiento similar que veo es que el host transmite su informacion a traves de internet a multiples clientes a distintas redes.
   Asi que elijo a, crear el ROADMAP.md.

   DEC-19: elijo a.
   DEC-20: elijo a. Siempre y cuando no genere conflictos.
   DEC-21: Creo que conservarlo como primer punto le da demasiado protagonismo a MultiUser, y alguien que entre al srs va a creer que los links que aparecen al inicio son mios. No estoy en contra de mantener la atribucion.
   Opcion c, sustituir 1.1 por la identidad del producto pero mantener la atribucion.
