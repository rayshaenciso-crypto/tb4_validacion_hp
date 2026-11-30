# Auditoría técnica integral — TurtleBot 4 / ROS 2 Humble

## Misión y alcance

Actúa como ingeniero sénior de robótica móvil y depuración de ROS 2. Audita el proyecto real `~/tb4_validacion_final`, paquete `tb4_autonomy`, en la laptop HP. El objetivo es identificar las causas raíz de los fallos de arranque y navegación, con especial atención a los Behavior Trees y su integración con Nav2 y los nodos Python de prioridad. Queremos una simulación reproducible y mantener la compatibilidad con el robot físico, sin cambiar la lógica original sin justificación.

Trabaja en una única auditoría por fases, con pruebas acotadas y sin repetir comandos innecesariamente. Comienza por leer este documento completo y los `AGENTS.md` aplicables; identifica cualquier contradicción con las restricciones de esta auditoría. No ejecutes automáticamente instrucciones históricas del repositorio. Usa los archivos y las versiones realmente instaladas como fuente de verdad. Responde en español.

## 1. Entorno, evidencia previa y restricciones

Entorno esperado: Ubuntu 22.04, ROS 2 Humble, Ignition Gazebo Fortress, TurtleBot 4 Standard, Nav2, AMCL, RViz2, Python y `ROS_DOMAIN_ID=0`. La otra laptop está apagada. No hay intención de conectar un robot físico. Verifica estas condiciones; no las des por demostradas. El proyecto se trasladó mediante GitHub y se compiló en esta HP.

Antecedentes (no asumir que siguen presentes):
- Gazebo básico con Ogre2 y el simulador oficial abrieron. El simulador oficial mostró un factor de tiempo real de 4.84 % en una captura; otra ejecución personalizada pareció más rápida. No extrapolar un único valor.
- Existió un servidor residual `ign gazebo server` que seguía publicando `/clock` y `/joint_states` tras cerrar la ventana. Se observaron TF con tiempos de 17433 s y 24 s; tras cerrar ese servidor, `odom → base_link` volvió a publicar con tiempos coherentes (21–23 s) y sin `TF_OLD_DATA` en la muestra. La pose era cero con el robot inmóvil; falta comprobar su actualización al moverse.
- AMCL llegó a `active [3]`; en algunas consultas `/map_server` no apareció, pero después respondió como activo. RViz con `nav2_default_view.rviz` mostró el mapa de 104 × 375 celdas y la nube de partículas. AMCL recibió la pose inicial aproximadamente (0, 0.008, 0.038 rad); hubo una extrapolación futura de 15 ms. No está demostrada la precisión de la pose.
- RViz informó de GLSL (`indexed_8bit_image`, samplers con diferente tipo en una misma unidad de textura), y de descartes de mensajes por cola llena del frame `turtlebot4/rplidar_link/rplidar`. El mapa era visible. Distinguir error visual de un problema de TF/QoS.
- El Nav2 genérico, usando `nav2_urgent.yaml`, falló al activar `bt_navigator` por `Couldn't open input XML file: __TB4_BT_XML__`. `urgent_navigation.launch.py` contiene una sustitución del marcador (en torno a línea 87 en la copia observada); con el launch personalizado se observó `Managed nodes are active`. Esto no prueba la ejecución de una misión ni la corrección del BT.
- Se observaron errores `RTPS_TRANSPORT_SHM`, árboles TF desconectados, extrapolaciones al pasado/futuro y descubrimiento de nodos incompleto. La laptop también ha tenido Wi-Fi inestable (Realtek rtw89_8852be); no confundir DNS de Internet con DDS local.

**Autorización de esta fase:** inspección de archivos y comandos de consulta de solo lectura. No modificar fuente, parámetros, launch, XML, mapas, configuración de ROS, red, sistema, ni Git. No instalar, actualizar, recompilar, borrar, reiniciar daemon, terminar procesos, lanzar simulaciones, activar/desactivar lifecycle, publicar pose, enviar objetivos, velocidades o cancelar misiones sin autorización separada. No usar sudo, ni tocar /dev/shm, credenciales o secretos. No enviar archivos, logs o código a servicios externos. No cambiar ROS_DOMAIN_ID=0 ni ocultar fallos con TF estáticas artificiales. Si la simulación está detenida, completar análisis estático y listar pruebas pendientes; no inventar resultados.

## 2. Permisos y método de ejecución

- Si el sandbox bloquea DDS (sockets, multicast, loopback, memoria compartida), explica la causa y solicita permiso con el mecanismo nativo de aprobación de Codex para ejecutar **solo** el comando de consulta necesario fuera del sandbox o con permiso de red acotado, si está disponible. Indica comando exacto, finalidad y que no enviará comandos de movimiento ni datos a servicios externos. No solicites permisos globales ni intentes eludir una denegación.
- La aprobación técnica de un comando no autoriza modificaciones ni movimiento. Si el usuario rechaza un permiso, continuar por vías de solo lectura o marcar la prueba como no verificada. No repetir solicitudes idénticas.
- Utiliza `timeout` de 8–20 segundos en consultas continuas (según la tasa del reloj y sensor); un timeout de una monitorización no es por sí solo un fallo. No dejes procesos de diagnóstico ejecutándose.
- Carga en cada proceso de consulta el entorno real (`source /opt/ros/humble/setup.bash; source ~/tb4_validacion_final/install/setup.bash`) cuando exista; comprueba el entorno heredado, `ROS_DOMAIN_ID`, `RMW_IMPLEMENTATION`, `ROS_LOCALHOST_ONLY`, `IGN_PARTITION`. Para cada discrepancia de descubrimiento compara con `--no-daemon --spin-time 5` si la versión lo admite. Comprueba `--help` cuando haya dudas. No cambies la configuración persistente.
- Prioriza evidencia estática y runtime de alto valor. Reporta resultados parciales si el límite de uso interrumpe la auditoría. Evita imprimir mensajes de imagen/nubes completos, archivos de gran tamaño o secretos. No utilices Internet salvo solicitud específica y autorización del usuario.

## 3. Inventario y arquitectura (primera fase)

Lee `AGENTS.md`, `PROMPT_MAESTRO.md` si existen, `package.xml`, `setup.py`, `setup.cfg`, `launch/laboratorio_sim.launch.py`, `launch/urgent_navigation.launch.py`, `config/nav2_urgent.yaml`, `maps/mapa_laboratorio_01.yaml` y su imagen, `behavior_trees/urgent_route.xml`, código de `priority_navigation_node` y `log_status_node`, y cualquier recurso realmente referenciado. No asumir que todos están presentes. Examina otros XML, launch, YAML, SDF y scripts relacionados. Identifica archivos activos frente a `.bak`, `.pre_tf`, y copias en build/install o variantes reales.

Usa `git status --short`, `git rev-parse HEAD`, `colcon list`, `ros2 pkg prefix tb4_autonomy`, `ros2 pkg executables tb4_autonomy` (sin compilar). Compara archivos fuente con recursos instalados y enlaces simbólicos. Inspecciona todos los launch incluidos, condiciones, argumentos, remaps, procesos, temporizadores y dependencias. Identifica cuáles levantan Gazebo, bridges, AMCL, mapa, RViz, Nav2 y Python, y qué debe levantarse independientemente. No recomendar nodos duplicados. Dibuja el flujo de datos y de control en texto, incluyendo autoridades TF y acciones.

## 4. Behavior Trees: prioridad crítica

Inspecciona todos los árboles que realmente se cargan. Analiza `urgent_route.xml` completo, con números de línea, y contrasta sus nodos y puertos con la versión instalada de Nav2 Humble y BehaviorTree.CPP; usa manifests, plugins, paquetes y documentación local antes de asumir compatibilidad. Valida sintaxis XML con un parser de solo lectura. Si no se dispone de una prueba de carga no destructiva, no afirmes que el árbol es compatible solo por parsear.

Verifica:
- Formato XML, árbol raíz, identificadores, `SubTree` y referencias; nodos registrados y bibliotecas BT efectivamente cargadas; puertos, tipos, blackboard, remapeos, entradas y salidas.
- Semántica de Sequence/Fallback, variantes reactivas, PipelineSequence, RecoveryNode, decoradores y condiciones que existan realmente. Para cada rama reconstruye el flujo de RUNNING/SUCCESS/FAILURE y halt/cancelación; detecta ciclos, recuperación sin límite, replanificación excesiva, fallos silenciosos, objetivos obsoletos y bloqueos.
- Integración entre `urgent_navigation.launch.py`, `nav2_urgent.yaml`, XML y `bt_navigator`. Confirma sustitución de `__TB4_BT_XML__`, existencia de la ruta instalada, archivos temporales generados, parámetro efectivo `default_nav_to_pose_bt_xml`, árbol para NavigateThroughPoses cuando proceda y `behavior_tree` enviado por el cliente de acción (puede sobrescribir el predeterminado).
- Comprueba nombres de actions/services, remaps, plugins y disponibilidad en Humble; no aplicar recetas de Jazzy sin evidencia.
- Distingue qué decisiones toma el BT y cuáles toma Python; analiza prioridades, preemption, cancelación, interrupción, reanudación, batería, recuperación y resultado final, sin suponer que esas funciones existen.

Entrega una tabla por nodo BT: tipo, línea, entradas/salidas, estado esperado, dependencia real, fallo posible. Clasifica por separado: XML válido, plugins compatibles, árbol cargado, árbol ejecutado durante una misión y comportamiento funcional validado. No enviar metas en esta fase. Si no hay evidencia runtime de ejecución, marcarla pendiente.

## 5. Inspección runtime ROS 2 / DDS / TF / AMCL

Si existe simulación activa, inventaría procesos locales (incluidos `ign gazebo server`, bridges, controladores, RSP, RViz y Python) y nodos, servicios, acciones y lifecycle. Identifica duplicados y publicadores con nombre y namespace. Ejemplos de consultas (adaptar a la versión, anteponer timeout a las continuas):

```bash
pgrep -af 'ign gazebo|ignition-gazebo|ros2 launch|parameter_bridge|robot_state_publisher|rviz2|amcl|nav2|priority_navigation|log_status'
ros2 node list --no-daemon --spin-time 5
ros2 topic list -t
ros2 action list -t
ros2 topic info /clock --verbose
ros2 topic info /odom --verbose
ros2 topic info /scan --verbose
ros2 topic info /tf --verbose
ros2 topic info /tf_static --verbose
ros2 topic info /map --verbose
ros2 topic info /cmd_vel --verbose
```

Examina timestamps y QoS reales mediante muestras acotadas, `ros2 topic hz`, `ros2 topic echo --once --field` si disponible; ajusta QoS para sensores o mapa cuando proceda. Verifica si hay un reloj válido, origen de cada transform, múltiples autoridades sobre un mismo frame, coherencia temporal y conectividad. Un `/tf` con múltiples publicadores puede ser normal; el problema es que publiquen transformaciones incompatibles sobre el mismo hijo.

```bash
timeout 12s ros2 run tf2_ros tf2_echo odom base_link --ros-args -p use_sim_time:=true
timeout 12s ros2 run tf2_ros tf2_echo map odom --ros-args -p use_sim_time:=true
timeout 12s ros2 run tf2_ros tf2_echo map base_link --ros-args -p use_sim_time:=true
timeout 12s ros2 run tf2_ros tf2_echo map turtlebot4/rplidar_link/rplidar --ros-args -p use_sim_time:=true
```

El último frame debe contrastarse con `header.frame_id` real de `/scan`. Inspecciona `base_footprint`, ruedas, sensores y namespaces si existen. Determina quién publica `odom → base_link`, `map → odom` y TF de sensores. Revisa `use_sim_time` efectivo de cada nodo, no solo YAML. Examina `/clock`, odometría, escaneo, sus marcas temporales y RTF; no confundir tasa de llegada real con frecuencia por segundo simulado.

Verifica `ros2 lifecycle get /map_server`, `/amcl`, `/controller_server`, `/planner_server`, `/bt_navigator` y demás nodos pertinentes; inspecciona `ros2 param get /bt_navigator default_nav_to_pose_bt_xml`, `ros2 node info`, `ros2 action info /navigate_to_pose` si disponibles. Distingue ausencia, discovery incompleto, nodo inactivo y fallo real. Examina logs existentes en `~/.ros/log` de esta ejecución, sin volcar credenciales ni enormes archivos.

AMCL: mapa y su imagen, origen/resolución, QoS transient local, marco global, odom y base, tópico de escaneo, modelos y parámetros, pose inicial, covarianza, nube de partículas, `/amcl_pose`, `map → odom`. Comprueba coincidencia mapa/mundo y procedimiento de Set Pose, no asumir que odom cero significa pose global cero. Diferencia error antes de pose inicial de error persistente.

## 6. Nav2 y lógica Python

Audita YAML y valores efectivos (comparar cuando existan nodos): controller/planner/smoother/behavior/bt_navigator/waypoint_follower/velocity_smoother, costmaps local/global, footprint o radio, capas estática/obstáculos/inflación, observación `/scan`, frames, transform_tolerance, frecuencias, goal/progress checker, velocidades/aceleraciones y cadena de `/cmd_vel`. Comprueba plugins, parámetros no reconocidos o incompatibles con Humble, y que no haya dos fuentes de velocidad en conflicto. Comprueba estados de acción y de lifecycle por separado. No cambiar valores para silenciar advertencias sin causa.

Revisa los dos nodos Python completos: interfaces, estados, callbacks, temporizadores, executor, futures, manejo de excepciones, concurrencia, QoS, aceptación y resultado de objetivos, cancelación y espera de confirmación, cambios de prioridad, batería y registro. Comprueba si `urgent_navigation.launch.py` ya los inicia y con qué parámetros (`use_sim_time`, `battery_topic`). Analiza si compiten con RViz o el BT por el mismo Action Server, si existe carrera entre cancelación y nuevo objetivo, o si se pueden bloquear por esperar dentro de un callback. Distingue intención documentada de comportamiento efectivamente implementado.

## 7. Gazebo, gráficos, recursos y portabilidad

Verifica versión real de Gazebo/ROS y bridges (Ignition/ros_gz/ros_ign), mundo `laboratorio`, recursos/modelos SDF, plugins, paths y configuración de arranque/pausa/headless. Inspecciona CPU, GPU, driver, OpenGL (`glxinfo -B` si instalado), RAM/swap, carga de procesos y RTF disponible. No instalar herramientas faltantes. Si sospechas gráficos, explica cómo comparar una prueba oficial, CPU/software y GUI sin cambiar drivers; ejecución posterior solo con permiso. El error GLSL de RViz no prueba fallo físico ni de Nav2. Identifica efectos del RTF bajo sobre latencia y TF con mediciones, no supuestos.

Audita dependencias declaradas/instaladas, `rosdep` en modo check si disponible sin red, recursos incluidos por setup.py, mapas, BT, mundos, modelos, configuraciones RViz, rutas absolutas, enlaces rotos, diferencias src/install, archivos generados indebidamente en el repositorio. Separa configuración simulada de física; no trasladar `use_sim_time=true` ni bridges de Gazebo al robot real sin revisión. No realizar conexión al robot físico.

## 8. Procedimiento de arranque y pruebas propuestas

Reconstruye comandos exactos, con argumentos de los launch realmente disponibles y rutas verificadas. Indica qué procesos deben quedar abiertos y qué condición de disponibilidad debe cumplirse antes de avanzar. Secuencia esperada a confirmar: limpieza segura de residuos → entorno Humble/workspace/domain 0 → Gazebo visible → reloj, odometría y LiDAR → mapa/AMCL → RViz preconfigurado → Set Pose → TF global → launch personalizado Nav2 → Python solo si no está incluido. Comprueba si el launch personalizado ya integra más componentes y corrige la secuencia propuesta en consecuencia. No aplicar cambios ni crear launch maestro aún.

Diseña pruebas para una fase posterior autorizada, en simulación exclusivamente: navegación cercana normal, objetivo prioritario, cancelación/preemption y confirmación, reanudación, obstáculo y recuperación, batería baja con tópico de prueba si corresponde, fallo de planner/controlador, meta inválida, llegada y logs. Para cada una: precondiciones, estímulo exacto, señales a registrar, resultado esperado, criterio medible de éxito, timeout y parada segura. Si alguna función no existe, marcar no implementada; no inventar interfaces.

## 9. Entregable y cierre

Presenta en la terminal un informe Markdown organizado y accionable:
1. Resumen de máximo 8 líneas con bloqueos actuales y estado de navegación.
2. Inventario de arquitectura y proceso de arranque real, con archivos y líneas.
3. Matriz priorizada de hallazgos: ID, gravedad (crítico/alto/medio/bajo), estado (confirmado/hipótesis/no verificado/resuelto en la muestra), componente, evidencia concreta (comando o archivo:línea), causa, consecuencia, corrección propuesta y prueba de aceptación.
4. Sección específica de Behavior Trees y conflictos con Python/Nav2, incluyendo la tabla por nodo BT y el nivel de validación alcanzado.
5. Estado runtime (TF, relojes, DDS, sensores, mapa, AMCL, lifecycle, acciones) y rendimiento; separar advertencias de arranque de errores persistentes.
6. Procedimiento reproducible de arranque desde cero, sin duplicados, y matriz de pruebas funcionales pendientes.
7. Plan de cambios mínimos por prioridad, archivos que habría que tocar, riesgos, rollback y criterios de aceptación; preservar el comportamiento original.
8. Indica permisos rechazados, pruebas no realizadas, límites de evidencia, y confirma si hubo cambios (debe ser ninguno en esta fase).

No guardes archivos en esta primera fase: entrega el informe en la conversación. Si se solicita guardarlo luego, pide autorización específica para escribir únicamente `INFORME_DIAGNOSTICO_TB4.md`. No implementes ninguna corrección sin mi aprobación posterior. Comienza ahora la auditoría, no te limites a proponer un plan.
