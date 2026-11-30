# Informe consolidado TurtleBot 4 · HP

## Referencia y alcance

La implementación de referencia es `main` en `9e59cc5b24b43360b8c23fd4b2d1e72a04cbd803`. El remoto configurado es `https://github.com/rayshaenciso-crypto/tb4_validacion_final.git`. HEAD y la referencia local origin/main coinciden. Esta comparación corresponde a la versión descargada. La punta actual en GitHub quedó sin consulta de red. El diagnóstico original estaba sin seguimiento, al igual que build, install y log. No se cambiaron fuentes C++, launch, XML, YAML, mapa o mundo durante las auditorías ni al preparar esta transferencia. El archivo pre_tf se conserva porque está versionado y sirve como antecedente. No interviene en el launch activo. Véanse el inventario Git y la comparación de recursos en evidencias_hp.

Ubuntu 22.04.5, ROS 2 Humble, Nav2 1.1.20, BehaviorTree.CPP v3 3.8.7, Fortress con ignition-gazebo 6.18.0, ros_gz_bridge 0.244.27, Fast DDS mediante rmw_fastrtps_cpp 6.2.10. El inventario incluye revisiones Debian completas, RViz, ros2_control e iRobot. La HP tiene Ryzen 7 7730U, 16 CPU lógicas, 14 GiB RAM y sin swap en la muestra. RViz registró OpenGL/GLSL 4.6. No se identificó el renderer en la consulta anterior de glxinfo por falta de acceso a :0. rosdep check informó dependencias satisfechas. Los manifiestos de dependencia y la lista exacta de versiones acompañan el informe.

## Arquitectura

tb4_autonomy es ament_cmake/C++17. Los ejecutables priority_navigation_node y log_status_node son C++. Python se usa para launch. El simulador inicia el mundo laboratorio, un bridge de reloj y el spawn oficial TB4 Standard en (-0.95, 0.50, 0.10), yaw 0. Inicia puentes, descripción y control Create 3. Localización, RViz y Nav2 se levantan por separado. Mundo SDF 1.8 con 374 colisiones, dos modelos locales, sin include externo ni Sensors en el mundo. Odometría del diferencial, escaneo de lidar_bridge, descripción y rplidar_stf forman la cadena local. AMCL usa el archivo oficial localization.yaml y publica map → odom, leyendo /scan y el mapa del Map Server. El bloque amcl de nav2_urgent.yaml no configura esa instancia.

urgent_navigation.launch.py lee los recursos instalados, cambia el tópico de batería del XML, genera parámetros temporales y llama al launch Nav2 de TurtleBot4. Nav2 reescribe use_sim_time y activa sus nodos vía lifecycle. /navigate_to_pose alimenta {goal}, /urgent_goal alimenta el selector, y el BT llama a /compute_path_to_pose, /follow_path y las acciones /backup, /spin y /wait. Controller Server publica cmd_vel_nav, velocity smoother alimenta cmd_vel y el puente alcanza el controlador diferencial. Behavior Server también debe incluirse al auditar velocidades durante maniobras. El supervisor C++ independiente escucha /mission_goal y /urgent_goal y usa la misma acción. Mantenerlo fuera de la campaña del BT. log_status_node imprime su inicio.

## Hallazgos A1–A10

| ID | Evidencia y causa | Alcance y prueba pendiente |
|---|---|---|
| A1 | config/nav2_urgent.yaml:45 contiene __TB4_BT_XML__. launch/urgent_navigation.launch.py:82–108 lo reemplaza. El launch genérico con YAML directo entrega un marcador como ruta. | Fallo histórico. Prueba en memoria de ambos modos exitosa y guard físico bloqueó /battery_state_test. El XML real de la sesión coincide con el instalado. |
| A2 | behavior_trees/urgent_route.xml:50–79, src/navigation_goal_selector.cpp:80–129 y src/urgent_goal_completed_node.cpp:30–51. La generación seleccionada no viaja con {path} ni con el resultado del controlador. | Carrera posible si termina la ruta anterior antes de que se ejecute la urgencia nueva. Reproducir cerca de la llegada y con dos urgencias. El defecto de asociación es estático y falta reproducir su impacto. |
| A3 | Selector:24–57 y :80–129. La suscripción se procesa al hacer tick y conserva el último mensaje procesado. A falta de meta normal no arranca una misión. Bajo batería baja queda sin tick y dispone de cola finita. | Probar urgencia en reposo, durante espera y ráfagas. Validar contrato antes de cambiarlo. |
| A4 | src/priority_navigation_node.cpp:100–120, :123–164 y :179–268. Segunda autoridad, cancela normales, despacha tras resultado terminal, ignora respuesta de cancelación y puede reenviar una normal rechazada/abortada. Una normal posterior puede perderse cuando la primera termina. | Ensayo separado. Estaba ausente durante la observación DDS de HP. Dos mecanismos activos pueden competir. |
| A5 | XML:7–10, :76–87, Confirmación:41–47. RecoveryNode comparte 100 reintentos para fallos y transiciones urgentes. AlwaysSuccess no limpia costmaps ni impone espera. | En HP hubo ráfagas de fallos de NavFn. Medir consumo y resultado terminal sin atribuirlo todavía a urgencia. |
| A6 | Control diferencial con enable_odom_tf, bridge odom_base_tf anunciado, historial de servidor residual, épocas 17433 s y 24 s y spawners con código 1. | En la muestra actual hubo un reloj monotónico, controladores activos y 138 muestras odom→base_link coincidentes al contrastar QoS. No se observó una segunda fuente efectiva para ese enlace en la ventana. |
| A7 | XML:40–42 usa wait_duration="1.0". Cabecera instalada nav2_behavior_tree/plugins/action/wait_action.hpp:52–56 declara int. | Efecto de conversión pendiente. Probar repetición, recuperación de batería y cancelación. |
| A8 | YAML:42–55 y NavigateToPose.action:1–3. El campo behavior_tree puede elegir otro XML. NavigateThroughPoses usa su predeterminado de Humble. | Usar behavior_tree vacío. La batería baja solo está implementada dentro de la ejecución del BT personalizado. |
| A9 | YAML:118–187, :189–265, :282–290, :303–356. DWB 0,26 m/s, progreso de 0,50 m en 10 s, costmaps con radio 0,22 m e inflación 0,55 m, NavFn tolerancia 0,50 m y allow_unknown. | DWB rechazó 419 trayectorias repetidamente y NavFn falló. La configuración puede influir. Falta distinguir crítico, celdas, extremo de plan y error de localización. |
| A10 | Launch:66–108 crea dos temporales delete=False. | Los archivos quedaron tras SIGINT. Se preservaron como evidencia. Limpieza futura sujeta a autorización. |

### BT y puertos

MainTree sin SubTree. XML válido, 52/52 bibliotecas del YAML resueltas con símbolo BT_RegisterNodesFromPlugin. El registro lifecycle y la misión previa prueban carga y ejecución parcial en Humble. El blackboard de Nav2 entrega rclcpp::Node::SharedPtr, compatible con el selector activo. UrgentGoalCondition legado pide LifecycleNode::SharedPtr. Está registrado pero no instanciado por el árbol. GetUrgentGoal y ClearUrgentGoal también son legados. El árbol no invoca SmoothPath.

| XML | Comportamiento y dependencia |
|---|---|
| 7 RecoveryNode, 10 ReactiveFallback | Hasta 100 reintentos. Batería se evalúa antes de navegación y al quedar RUNNING detiene la rama de seguimiento. |
| 14 ReactiveSequence, 16 IsBatteryLow | BatteryState en porcentaje, umbral 0,20. Salida de batería baja detiene la rutina reactiva. Frescura y muestras inválidas pendientes. |
| 21 Sequence, 23 Fallback, 25 Sequence, 36 AlwaysSuccess | Intenta maniobra una vez en esa secuencia. Si falla deriva a espera. |
| 27 BackUp, 31 Spin | /backup 0,10 m a 0,10 m/s; /spin 1,57 rad únicamente si retroceso devuelve SUCCESS. TF y protecciones siguen vigentes. |
| 40 Repeat, 41 Wait | /wait en ciclo indefinido mientras batería baja y la espera tenga éxito. Un fallo de espera se propaga. |
| 50 ReactiveSequence, 52 NavigationGoalSelector | {goal}, {completed_generation} → {selected_goal}, {urgent_active}, {urgent_generation}. Retick del selector. |
| 59 PipelineSequence, 61 RateController | Permite replanificar durante seguimiento y regula planificación a 1 Hz. |
| 63 ComputePathToPose, 70 FollowPath | /compute_path_to_pose con GridBased y {selected_goal} → {path}. /follow_path consume Path y usa FollowPath. halt pide cancelación. |
| 76 UrgentGoalCompleted, 85 AlwaysSuccess | Si activa, escribe {completed_generation} y devuelve FAILURE para repetir. Si normal, SUCCESS. AlwaysSuccess habilita el nuevo intento. |

## Evidencia temporal y diagnóstico diferencial

La conservación de logs empieza en el arranque del laboratorio, alrededor de 23:11:40 (hora local HP, 2026-11-29). Los mensajes guardan epoch de pared y, donde aparece, tiempo ROS simulado. En localización, AMCL recibió mapa 104 × 375 a 0,05 m/celda. Los primeros Set Pose registraron extrapolaciones de 8 ms y 4 ms. El último se fijó en (-1.019, -0.068, yaw 0.034). Cerca de 23:14:25 el gestor activó Nav2. Epoch 1796012073.377, el navegador comenzó desde (-1.01,-0.07) hacia (-0.98,-4.79). Controller Server recibió planes y desde 1796012077.655 mostró rechazos completos de 419 trayectorias. Epoch 1796012119.638, NavFn falló al replanificar. En 1796012119.678 falló la obtención del resultado de FollowPath durante halt. Luego hubo nuevos caminos entregados al controlador. Epoch 1796012139.170, SIGINT seguido de salida limpia de los procesos y un segundo aviso de halt. No hay resultado SUCCEEDED de esa misión en el registro.

| Hipótesis | Qué demuestra la evidencia y qué falta |
|---|---|
| Planner global | NavFn falló, aunque la meta cae en celda libre del mapa estático. Falta recuperar costmap global contemporáneo, pose de inicio, extremo del plan y conectividad. |
| Control local | Confirmados rechazos repetidos y entrega de rutas. Se desconoce qué crítico invalidó cada muestra. |
| Colisión o inflación | Posible. Una celda libre del mapa no prueba que el footprint quepa en el costmap local/global. Faltan footprint, costos y geometría de la trayectoria. |
| Localización | AMCL activo y emitiendo TF. Última varianza diagonal 1,94 m², 1,25 m² y 0,87 rad². Dispersión considerable. Capturar alineación y pose contemporánea para atribuir causalidad. |
| Sincronización | Avisos de extrapolación al arrancar, antes de quedar activo el costmap global. Durante muestras posteriores, LiDAR a base/odom 98 de 98 y global 96 de 98. Los dos fallos globales fueron al inicio del búfer de auditoría. No se capturó TF durante el instante exacto del fallo de la misión. |
| BT | Carga y rama normal ejercitadas. Fallo de halt observado. Las carreras de urgencia y espera no se probaron. Los logs separan el fallo de NavFn del fallo de obtención de resultado posterior. |
| Interferencia de docking | El nodo oficial turtlebot4_node envió una meta /dock aceptada en epoch 1796012122.420. motion_control registró desde 1796012122.456 que ignoraba velocidades mientras corría el comportamiento autónomo. Otro intento fue rechazado y la primera meta expiró en 1796012222.274. Es una interferencia confirmada posterior a los primeros rechazos DWB y al primer fallo NavFn. No se identificó qué disparó la petición. Véanse registros/turtlebot4_node.log y registros/create3_motion_control.log en evidencias_hp. |
| Rendimiento y visualización | RTF 0,29–0,31 en dos ventanas de unos 10 s. RViz volvió a emitir GLSL y descartes durante inicialización. Falta comparar HP/Legion con igual escena y carga. El RTF medido no atribuye los fallos al hardware. |

## Estado en la auditoría HP y matriz

DDS fuera del sandbox funcionó. En la fase estática, el sandbox bloqueó UDP; los errores históricos SHM y Wi-Fi quedaron sin causa demostrada. La sesión activa tuvo un publicador de reloj, un diferencial para odometría y un lidar_bridge para escaneo. /tf anunció robot_state_publisher, dock_state_publisher, odom_base_tf_bridge, amcl y diffdrive_controller. /tf_static anunció robot_state_publisher, dock_state_publisher, tf_odom_std_dock_link_publisher, rplidar_stf y camera_stf. Dos publicadores anunciaron /joint_states. LiDAR 18,2–18,8 Hz reales, odometría 18,1–18,8 Hz, reloj sin retrocesos. Escaneo 1–18 ms detrás del reloj recibido y odom/TF local a unos 13 ms o menos. AMCL postfecha map→odom aproximadamente un segundo. En el cierre de la fase, AMCL y Map Server seguían activos y wait_for_server de NavigateToPose devolvió False. La presencia del nombre en el grafo con RViz no confirma un servidor.

| Grupo | Resultado HP |
|---|---|
| XML, AST Python, mapa, SDF, recursos instalados, rosdep, resolución de plugins | PASS. |
| Gazebo GUI, controladores, reloj, LiDAR, odom, mapa y lifecycle de localización | PASS en las muestras. |
| TF global y pose | TF disponible, convergencia de AMCL pendiente. |
| Nav2 y BT | PASS de activación y carga en la ejecución de 23:14. Cerrado en consulta final. |
| Ruta larga | Incidencias reproducidas en la sesión y misión interrumpida. Causa última pendiente. |
| Ruta corta, prioridades, batería, cancelación controlada y supervisor | NOT TESTED como aceptación de esta sesión. |
| Headless, tiempo físico efectivo y robot físico | Pendientes en esta campaña. Guard de tópico físico PASS en memoria. |

El procedimiento de arranque y las trece pruebas están en [CONTINUIDAD_TB4.md](CONTINUIDAD_TB4.md). Las mediciones en vivo se transcriben de las consultas de la auditoría a evidencias_hp/MEDICIONES_DDS.md. Los registros originales seleccionados permiten contrastar arranque, tiempos, carga, fallos y cierre. No se dispone de rosbag, costmaps históricos ni capturas de pantalla de esa misión.
