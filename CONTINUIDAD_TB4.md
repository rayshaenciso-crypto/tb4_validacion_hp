# Continuidad TurtleBot 4 · Legion

## Entrada para Codex

Lee este documento, AGENTS.md e INFORME_DIAGNOSTICO_TB4.md. Consulta PROMPT_MAESTRO.md como contexto histórico del proyecto y DIAGNOSTICO_TB4.md como alcance de la auditoría HP. La carpeta actual es el workspace de trabajo. Las rutas HP de esos documentos son históricas. Respeta el commit de referencia y el árbol instalado. Continúa por la prueba 1 y solo reabre la auditoría estática si el inventario o los hashes difieren. Pide autorización antes de enviar metas, publicar pose/batería, ejecutar el supervisor o cambiar archivos fuente.

El objetivo original es navegación normal, urgencia intercalada y prioridad de batería baja, con recuperación de misión. El BT de Nav2 gestiona prioridades durante NavigateToPose. El supervisor independiente C++ también gestiona urgencias y puede competir. Python implementa los launch. La HP arrancó toda la pila y el BT ejecutó una misión larga con rechazos DWB y fallos de NavFn. Tras SIGINT seguía la localización y ya no existía servidor NavigateToPose. El informe contiene A1–A10 y evidencias_hp conserva logs fechados, los temporales efectivos de referencia y trazabilidad. Referencia main 9e59cc5b24b43360b8c23fd4b2d1e72a04cbd803. El paquete es Proprietary según package.xml. Mantén el archivo dentro de la transferencia autorizada.

## Verificación y compilación

Desde el directorio que contiene el archivo y SHA256SUMS.txt:

```bash
sha256sum -c SHA256SUMS.txt
tar -tzf TB4_VALIDACION_HP.tar.gz
tar -xzf TB4_VALIDACION_HP.tar.gz
cd tb4_validacion_hp
sha256sum -c evidencias_hp/SHA256_FUENTES.txt
# Una shell nueva sin configuración de overlays heredada
env -u AMENT_PREFIX_PATH -u COLCON_PREFIX_PATH -u CMAKE_PREFIX_PATH -u PYTHONPATH -u LD_LIBRARY_PATH bash --noprofile --norc
source /opt/ros/humble/setup.bash
rosdep check --from-paths src --ignore-src --rosdistro humble
colcon build --packages-select tb4_autonomy
source install/local_setup.bash
ros2 pkg prefix tb4_autonomy
ros2 pkg executables tb4_autonomy
```

El prefijo debe quedar bajo el nuevo workspace. Compara versiones Debian con evidencias_hp/VERSIONES_HP.tsv antes de instalar o actualizar nada. Los recursos externos son dependencias de Humble y del simulador oficial. La distribución de la referencia contiene el mapa, mundo y código propios. Los temporales de evidencia sirven para comparación. El launch genera sus propios temporales con rutas de la Legion.

## Arranque de referencia

En cada terminal nueva, desde tb4_validacion_hp y sin otros overlays:

```bash
source /opt/ros/humble/setup.bash
source install/local_setup.bash
export ROS_DOMAIN_ID=0
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
export ROS_LOCALHOST_ONLY=0
tb4_share="$(ros2 pkg prefix tb4_autonomy)/share/tb4_autonomy"
pgrep -af 'ign gazebo|ros2 launch|parameter_bridge|amcl|map_server|bt_navigator|controller_server|priority_navigation_node'
ros2 node list --no-daemon --spin-time 5
```

Revisa si hay procesos residuales y cierra ordenadamente solo procesos de la propia sesión cuando esté autorizado. Registra IGN_PARTITION y perfiles DDS si están configurados. En T1, deja abierto:

```bash
ros2 launch tb4_autonomy laboratorio_sim.launch.py headless:=false
```

En diagnóstico, espera reloj creciente y datos reales antes de arrancar localización:

```bash
timeout 12s ros2 topic echo /clock --once
timeout 12s ros2 topic echo /odom --once
timeout 15s ros2 topic hz /scan
ros2 topic info /clock --verbose
ros2 topic info /odom --verbose
ros2 topic info /scan --verbose
ros2 topic info /tf --verbose
ros2 topic info /tf_static --verbose
ros2 control list_controllers -c /controller_manager
timeout 12s ros2 run tf2_ros tf2_echo odom base_link --ros-args -p use_sim_time:=true
```

En T3 y T4, respectivamente:

```bash
ros2 launch turtlebot4_navigation localization.launch.py use_sim_time:=true map:="$tb4_share/maps/mapa_laboratorio_01.yaml"
```

```bash
rviz2 -d "$(ros2 pkg prefix nav2_bringup)/share/nav2_bringup/rviz/nav2_default_view.rviz" --ros-args -p use_sim_time:=true
```

Confirma Map Server y AMCL activos. Inicializa con 2D Pose Estimate junto al spawn nominal (-0.95, 0.50, yaw 0) solo si corresponde a la ubicación real en Gazebo. Ajusta visualmente con LiDAR y paredes. Para reproducir la ruta larga anota también la pose HP de partida (-1.01,-0.07), yaw inicial de referencia 0.034. Si no coincide con la pose real, coloca el robot simulado en una partida equivalente mediante un procedimiento autorizado y registra la diferencia. No disfraces la diferencia cambiando solo la pose AMCL.

```bash
ros2 lifecycle get /map_server
ros2 lifecycle get /amcl
timeout 15s ros2 topic echo /amcl_pose --once --qos-durability transient_local
timeout 12s ros2 run tf2_ros tf2_echo map odom --ros-args -p use_sim_time:=true
timeout 12s ros2 run tf2_ros tf2_echo map base_link --ros-args -p use_sim_time:=true
timeout 12s ros2 run tf2_ros tf2_echo map turtlebot4/rplidar_link/rplidar --ros-args -p use_sim_time:=true
```

Para comparar con la misión larga HP, en T5 usa batería nativa simulada:

```bash
ros2 launch tb4_autonomy urgent_navigation.launch.py use_sim_time:=true battery_topic:=/battery_state
```

Para el ensayo de batería, usa otro arranque de T5 con battery_topic:=/battery_state_test y un solo publicador de prueba (T9). El tópico nativo sigue siendo del simulador. En robot físico se omiten T1 y T9. Usa use_sim_time:=false en localización, RViz y Nav2, y batería nativa /battery_state. El launch bloquea el tópico experimental en modo físico. No conectar ni mover el robot físico sin autorización.

```bash
ros2 topic pub -r 2 /battery_state_test sensor_msgs/msg/BatteryState '{percentage: 0.80, voltage: 16.0, present: true}'
```

Después del arranque de Nav2:

```bash
for n in map_server amcl controller_server planner_server behavior_server bt_navigator smoother_server waypoint_follower velocity_smoother; do
  timeout 8s ros2 lifecycle get "/$n"
done
ros2 param get /bt_navigator use_sim_time
ros2 param get /bt_navigator default_nav_to_pose_bt_xml
ros2 param get /bt_navigator plugin_lib_names
ros2 action info /navigate_to_pose
```

Exige un servidor del navigator. Abre la ruta temporal que devuelva el parámetro, busca MainTree e IsBatteryLow y confirma tópico y que no haya marcador. Guarda evidencia separada de HP. El supervisor permanece apagado.

## Protocolo experimental Legion

**Control de docking.** En HP el nodo oficial turtlebot4_node envió una meta de docking durante la ruta larga. Create 3 ignoró velocidades durante parte de la misión. Los primeros fallos de DWB y NavFn preceden esa interferencia. Antes de las pruebas 5 y 6, comprueba que /dock y /undock estén sin objetivos activos. Registra los tópicos disponibles de estado de docking, peligros y botones junto con la bag, usando `ros2 action info /dock` y `ros2 topic list -t --include-hidden-topics`. Incluye /dock/_action/status y /undock/_action/status cuando existan. Evita pulsar botones del simulador durante la línea base. Si aparece otra meta de docking, separa ese intento y conserva el log para identificar qué la originó. Mantén las protecciones. 

Mantén la misma referencia, mundo, mapa, parámetros, pose de partida, batería, middleware, RViz y GUI. Registra versión, modo gráfico, RTF, tiempos real y ROS, carga y si la pose fue distinta. Haz tres repeticiones donde sea posible. Si el reloj está en torno a 0,30, 60 s simulados representan unos 200 s reales. Usar límite de 60 s simulados/240 s reales para trayectos normales y 120 s simulados/480 s reales para ruta larga. En un timeout cancela desde el cliente que conserva la meta, confirma resultado y velocidad cero. Si no concluye, aplica cierre ordenado de la sesión propia. No uses el tiempo de pared como sustituto del simulado.

Los comandos de acción son para la etapa autorizada. Define X,Y,Z,W como números de la meta en map y su quaternion planar. El cliente CLI puede cancelar su meta mediante Ctrl-C. Para correlación más precisa retén UUID, timestamps y resultado. Verifica tipos y tópicos reales antes de grabar.

```bash
ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose "{pose: {header: {frame_id: map}, pose: {position: {x: $X, y: $Y}, orientation: {z: $Z, w: $W}}}, behavior_tree: ''}" --feedback
ros2 topic pub --once /urgent_goal geometry_msgs/msg/PoseStamped "{header: {frame_id: map}, pose: {position: {x: $BX, y: $BY}, orientation: {w: 1.0}}}"
ros2 topic list -t
ros2 bag record -o /ruta/autorizada/ensayo /clock /tf /tf_static /odom /scan /map /amcl_pose /particle_cloud /plan /cmd_vel /cmd_vel_nav /local_costmap/costmap /global_costmap/costmap /local_costmap/published_footprint /navigate_to_pose/_action/status /follow_path/_action/status /compute_path_to_pose/_action/status
```

Verifica que el bag capture mapa/TF estático con durabilidad transient local y agrega los tópicos de costo raw y DWB que estén disponibles. Conserva stdout por componente. Las señales de esa captura son comunes a las siguientes pruebas.

| Prueba | Condiciones y comandos | Aprobación y separación del fallo |
|---|---|---|
| 1. Arranque limpio | Ejecuta los comandos T1, T3, T4 y T5 de referencia. Comprueba procesos, prefijo, lifecycle, XML y acción. Mide RTF con dos muestras del reloj separadas por al menos 10 s reales. | Una pila activa, un reloj monotónico, todos los lifecycle activos, BT resuelto y servidor disponible. Si falla, identifica primer componente ausente o transición fallida. |
| 2. Odometría y TF | Usa list_controllers, topic info y tf2_echo anteriores. Compara stamps por publicador y mide con robot quieto, luego reutiliza desplazamiento de prueba 5. | Dos controladores activos, una secuencia coherente odom→base_link, odom y TF cambian de forma consistente. Distingue publicadores anunciados de muestras del mismo hijo. |
| 3. LiDAR y mapa | Usa topic hz /scan, tf2_echo al frame real y vista Map/LaserScan de RViz. Conserva vista, timestamps y proporción TF válida al tiempo de cada scan tras llenar búfer. | Paredes y escaneo alineados en varios puntos, sin descartes persistentes. Si TF exacta funciona y solo RViz falla, documenta el render por separado. |
| 4. Convergencia AMCL | Misma pose inicial real, Set Pose autorizado. Observa /amcl_pose, /particle_cloud y map→odom. Compara tres inicializaciones y registra covarianza antes y después del primer trayecto. | Pose coherente con Gazebo, nube concentrada, covarianza estable o decreciente y alineación mantenida. Conserva valores, evitando fijar un umbral retrospectivo para explicar HP. |
| 5. Normal corta | A de 0,5–1 m por delante en zona libre e inspeccionada; usa send_goal con BT vacío. Mantén batería nativa. | SUCCEEDED, pose final dentro de tolerancias y parada. Si falla, separa resultado del planner, DWB y progreso. |
| 6. Ruta larga HP | Misma orientación/partida que la HP en la medida posible. Usa X=-0.98, Y=-4.79, Z=0, W=1 como orientación reproducible si no se recupera la original. Guarda cualquier diferencia. | Llegada y parada o reproducción fechada del primer fallo. Contrasta 419 trayectorias, NavFn y halt con TF, pose y RTF. |
| 7. Críticos DWB | Tras línea de base, consulta `ros2 param get /controller_server FollowPath.debug_trajectory_details` y `ros2 topic list -t`. En ensayo separado y autorizado, habilita solo ese diagnóstico en una copia YAML si el plugin lo lee al configurar. Observa evaluación DWB si está disponible. | Identifica crítico, motivo y pose en el primer rechazo. Si no hay evaluación publicada, guarda detalle del log. Cualquier efecto de instrumentación se mide con RTF. |
| 8. Costmaps | `ros2 topic info /local_costmap/costmap --verbose` y equivalente global. Guarda footprint, raw, ocupación, inflación, escaneo y pose alrededor del primer fallo; inspecciona con RViz. | Identificar celda letal, desconocida, inflada o footprint en cada fallo. Mantén radio, capas y demás parámetros base. |
| 9. Planner y seguimiento separados | Con costmaps activos, inspecciona `ros2 interface show nav2_msgs/action/ComputePathToPose` e invoca `ros2 action send_goal /compute_path_to_pose nav2_msgs/action/ComputePathToPose` con el mismo PoseStamped, planner_id GridBased y use_start false. Reutiliza ese plan en FollowPath solo con autorización específica y servidor sin otro objetivo, o correlaciona en el bag el FollowPath del BT. | Plan global y extremo verificables. Si planner funciona y seguimiento falla, enfoca DWB y costmap local. Si planner aborta con la pose actual, inspecciona conectividad global. |
| 10. Prioridad BT | A suficientemente larga. Enviar B con el comando de /urgent_goal durante RUNNING. Repetir cerca de llegada y con dos urgencias autorizadas. | La generación confirmada coincide con la meta recorrida, B llega y se retoma A con la acción original. Si B se confirma con la ruta anterior, documentar A2. |
| 11. Interrupción y reanudación | Repetir el tramo A/B con resultados de /follow_path y timestamps. En ensayo independiente cancelar desde el cliente dueño de la meta. | En preemption interna, B sustituye al seguimiento y A se retoma. Para cancelación externa, terminal CANCELED y velocidad cero; distinguir aceptación de cancelación y resultado. |
| 12. Batería baja | T5 con tópico experimental y una sola fuente. Durante A cambia 0.80→0.19, envía B en espera y recupera a 0.80. Reusa comando de T9 cambiando porcentaje con el anterior detenido. | Seguimiento interrumpido; registro de backup, spin solo tras backup exitoso, espera y parada, luego B y A. Identificar Wait y protecciones nativas por resultados, sin desactivarlas. |
| 13. Supervisor C++ | Solo tras pruebas BT y por separado, con un Nav2 estándar verificado y sin el selector propio. `ros2 run tb4_autonomy priority_navigation_node`. Publica A en /mission_goal con PoseStamped y B en /urgent_goal. | Confirmar terminal de A antes de despachar B, B termina y A retorna. Identificar rechazo, cancelación no confirmada, reenvío o pérdida de metas. No usar esta ejecución para atribuir resultados al BT. |

## Checklist

- [x] Referencia de HP congelada, auditorías y evidencia preservadas.
- [ ] Comparar versiones y arranque de Legion.
- [ ] Medir TF, RTF y convergencia; ejecutar ruta corta.
- [ ] Reproducir ruta larga y discriminar costmap, crítico y localización.
- [ ] Ejecutar prioridad, reanudación, batería y supervisor independiente con permisos.
- [ ] Proponer correcciones de una en una después de reproducir el fallo. Mantener ROS Humble, use_sim_time true/false, arquitectura existente y protecciones nativas. No crear launch maestro. No modificar el workspace original ni publicar a GitHub sin autorización.
