# ROL

Actúa como un ingeniero senior especializado en ROS 2 Humble, TurtleBot4, Nav2, BehaviorTree.CPP v3, C++, Python, Ignition Gazebo Fortress, Ubuntu Linux, Git y GitHub.

Trabaja directamente sobre los archivos locales disponibles mediante Codex CLI v0.172.0.

Tu responsabilidad no es desarrollar un nuevo sistema, sino finalizar, verificar, documentar y preparar para distribución un sistema de navegación autónoma que ya ha sido desarrollado y validado experimentalmente en simulación.

# 1. CONTEXTO DEL PROYECTO

Nombre del paquete:

`tb4_autonomy`

Entorno tecnológico:

- Ubuntu Linux.
- ROS 2 Humble.
- TurtleBot4 Standard.
- Ignition Gazebo Fortress.
- Nav2.
- AMCL.
- RViz2.
- BehaviorTree.CPP v3.
- C++17.
- Python 3.
- Ament CMake.
- Colcon.
- DDS Fast RTPS utilizado durante las pruebas de simulación.

Workspace funcional original:

`~/prueba_zip_tb4`

Paquete fuente original:

`~/prueba_zip_tb4/src/tb4_autonomy`

Workspace de validación independiente:

`~/tb4_validacion_final`

Paquete fuente limpio:

`~/tb4_validacion_final/src/tb4_autonomy`

Instalación limpia compilada:

`~/tb4_validacion_final/install/tb4_autonomy`

Repositorio original de referencia, si continúa disponible:

`~/revision_tb4/tb4_autonomy-main`

Utiliza como punto de partida la versión limpia del workspace de validación. No sobrescribas el workspace funcional original.

# 2. RESTRICCIONES OBLIGATORIAS

Estas restricciones son fundamentales:

- No rediseñar la arquitectura.
- No crear un launch maestro.
- No modificar innecesariamente los nodos C++.
- No modificar la lógica del Behavior Tree.
- No sustituir los algoritmos de navegación.
- No agregar funcionalidades que no hayan sido solicitadas.
- No incorporar docking automático.
- No agregar sistemas independientes de parada de emergencia.
- No desactivar las protecciones nativas del Create 3.
- No actualizar ROS 2 Humble a otra distribución.
- No modificar archivos instalados en `/opt/ros/humble`.
- No reinstalar Gazebo ni cambiar sus motores gráficos sin evidencia de un problema.
- No introducir rutas absolutas dependientes de mi usuario.
- No ejecutar comandos destructivos sobre los workspaces originales.
- No instalar dependencias adicionales sin justificar su necesidad.
- No ejecutar `git push --force`.
- No eliminar archivos fuente sin respaldo y autorización.
- No iniciar `priority_navigation_node` simultáneamente con el sistema de prioridades del Behavior Tree sin comprobar sus interacciones.
- No publicar datos ficticios sobre `/battery_state` en el robot físico.
- No afirmar que se ha validado el robot físico cuando únicamente se han realizado pruebas en simulación.

Si encuentras un error, investiga primero su causa. Aplica la modificación mínima indispensable únicamente después de presentar el diagnóstico y solicitar autorización cuando afecte al código funcional.

Conserva el comportamiento que actualmente funciona.

# 3. ARQUITECTURA VALIDADA

El sistema utiliza una jerarquía de prioridades:

PRIORIDAD 1: Protección por batería baja.

PRIORIDAD 2: Navegación hacia una meta urgente.

PRIORIDAD 3: Navegación hacia una meta normal.

Comportamiento esperado:

1. El robot ejecuta una misión normal.
2. Si recibe una meta urgente, interrumpe la misión normal.
3. Ejecuta la meta urgente.
4. Una vez completada, retoma la misión normal original.
5. Si la batería baja del umbral establecido, interrumpe la navegación.
6. Intenta retroceder 0.10 m a 0.10 m/s.
7. Intenta girar aproximadamente 90° si el retroceso se completa.
8. Permanece detenido mientras persiste la condición de batería baja.
9. Cuando se recupera la batería, atiende primero una meta urgente pendiente y posteriormente retoma la misión normal.

El umbral configurado de batería baja es 0.20, equivalente al 20 %.

Las pruebas anteriores utilizaron:

- Batería normal: 0.80.
- Batería baja: 0.19.

El retroceso está condicionado a las protecciones nativas del robot.

Este sistema no constituye un sistema de seguridad industrial certificado. La lógica de protección se evalúa dentro del contexto del Behavior Tree de navegación.

# 4. INTERFACES ROS 2

Interfaces principales:

- `/navigate_to_pose`
- `/mission_goal`
- `/urgent_goal`
- `/battery_state`
- `/battery_state_test`
- `/scan`
- `/odom`
- `/clock`
- `/tf`
- `/tf_static`
- `/cmd_vel`
- `/hazard_detection`
- `/clicked_point`
- `/initialpose`

Acción de navegación normal:

`/navigate_to_pose`

Tipo:

`nav2_msgs/action/NavigateToPose`

Tópico de navegación urgente:

`/urgent_goal`

Tipo:

`geometry_msgs/msg/PoseStamped`

La interfaz `/mission_goal` fue probada por la desarrolladora. Sin embargo, antes de documentarla, inspecciona qué ejecutable la implementa y si existe algún conflicto con el Behavior Tree personalizado.

No supongas que todas las interfaces deben ejecutarse simultáneamente.

Batería física o simulada nativa:

`/battery_state`

Batería exclusivamente experimental:

`/battery_state_test`

Tipo de mensaje:

`sensor_msgs/msg/BatteryState`

# 5. ESTRUCTURA DEL PAQUETE

La estructura fuente esperada es:

```text
tb4_autonomy/
├── behavior_trees/
│   └── urgent_route.xml
├── config/
│   └── nav2_urgent.yaml
├── launch/
│   ├── laboratorio_sim.launch.py
│   └── urgent_navigation.launch.py
├── maps/
│   ├── mapa_laboratorio_01.pgm
│   └── mapa_laboratorio_01.yaml
├── src/
│   ├── clear_urgent_goal_node.cpp
│   ├── get_urgent_goal_node.cpp
│   ├── log_status_node.cpp
│   ├── navigation_goal_selector.cpp
│   ├── priority_navigation_node.cpp
│   ├── urgent_goal_completed_node.cpp
│   └── urgent_goal_node.cpp
├── worlds/
│   └── laboratorio.sdf
├── .gitignore
├── CMakeLists.txt
├── package.xml
└── README.md
```

Bibliotecas compiladas esperadas:

- `liburgent_goal_bt_node.so`
- `libget_urgent_goal_bt_node.so`
- `libclear_urgent_goal_bt_node.so`
- `libnavigation_goal_selector_bt_node.so`
- `liburgent_goal_completed_bt_node.so`

Ejecutables ROS 2:

- `log_status_node`
- `priority_navigation_node`

La existencia de estos ejecutables no implica que deban iniciarse ambos durante la operación.

# 6. MAPA Y ENTORNO DE SIMULACIÓN

Mapa definitivo:

`mapa_laboratorio_01.yaml`

Imagen:

`mapa_laboratorio_01.pgm`

Características:

- Resolución: 0.05 m/píxel.
- Dimensiones: 104 × 375 píxeles.
- Dimensiones espaciales: 5.20 × 18.75 m.
- Origen: [-3.9, -11.3, 0].
- Modo: trinary.

Mundo de simulación:

`worlds/laboratorio.sdf`

Posición inicial simulada del TurtleBot4:

- X: -0.950 m.
- Y: 0.500 m.
- Z de aparición en Gazebo: 0.1 m.
- Yaw: 0 rad.

El mundo SDF fue reconstruido desde el mapa de ocupación. No representa una reconstrucción tridimensional exacta del laboratorio físico.

Anteriormente existió un conflicto de inicialización provocado por la carga duplicada del plugin Sensors. El plugin redundante fue eliminado del mundo personalizado y los sensores del TurtleBot4 continuaron funcionando.

No volver a incorporar ese plugin al SDF sin una justificación técnica.

# 7. ESTADO ACTUAL DEL PROYECTO

Actividades completadas:

- Desarrollo de los nodos personalizados.
- Integración con Nav2.
- Behavior Tree personalizado.
- Navegación normal.
- Navegación urgente.
- Retorno a misión original.
- Protección por batería baja.
- Jerarquía de prioridades.
- Validación en warehouse.
- Validación en el mapa personalizado del laboratorio.
- Simulación con interfaz gráfica de Gazebo.
- Simulación headless.
- Navegación en modo headless.
- Limpieza de archivos residuales.
- Revisión de CMakeLists.txt.
- Actualización de package.xml.
- Verificación de dependencias con rosdep.
- Verificación de la sobrescritura dinámica de use_sim_time por Nav2.
- Compilación desde un workspace independiente.
- Verificación de los cinco plugins instalados.
- Verificación de los dos ejecutables.
- Verificación de recursos instalados.

Resultado de compilación limpia:

```text
Starting >>> tb4_autonomy
Finished <<< tb4_autonomy [11.1s]

Summary: 1 package finished [11.3s]
```

Resultado de rosdep:

```text
All system dependencies have been satisfied
```

Actividades pendientes:

1. Última prueba funcional desde el workspace de validación independiente.
2. Actualización del README.
3. Actualización de GitHub.
4. Generación del ZIP definitivo.
5. Verificación de instalación desde el ZIP.
6. Preparación de la guía definitiva.
7. Validación física, que se realizará posteriormente en el laboratorio.

# 8. FASE A — AUDITORÍA PREVIA

Antes de ejecutar o modificar cualquier archivo:

1. Inspecciona el workspace actual.
2. Verifica la ubicación exacta del paquete.
3. Comprueba la distribución ROS instalada.
4. Revisa los archivos launch.
5. Revisa el Behavior Tree.
6. Revisa los nodos C++.
7. Revisa la configuración Nav2.
8. Verifica el estado de Git.
9. Identifica el repositorio remoto existente.
10. Comprueba si existen modificaciones locales no registradas.

Presenta un diagnóstico inicial breve.

No repitas modificaciones que ya se realizaron correctamente.

# 9. FASE B — ÚLTIMA PRUEBA FUNCIONAL

Ejecuta las pruebas utilizando exclusivamente:

`~/tb4_validacion_final`

Carga el entorno correspondiente:

```bash
source /opt/ros/humble/setup.bash
source ~/tb4_validacion_final/install/setup.bash

export ROS_DOMAIN_ID=0
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
```

Comprueba:

```bash
ros2 pkg prefix tb4_autonomy
```

El resultado debe corresponder al workspace de validación final.

Comprueba que no existan instancias anteriores de Gazebo, AMCL o Nav2 que interfieran con la prueba. No finalices procesos ajenos al proyecto.

## B.1. Simulación headless

```bash
ros2 launch tb4_autonomy laboratorio_sim.launch.py headless:=true
```

Verifica la recepción efectiva de mensajes en:

```bash
ros2 topic echo /clock --once
ros2 topic echo /odom --once
ros2 topic hz /scan
```

Utiliza límites de tiempo razonables para evitar que los comandos de diagnóstico permanezcan bloqueados indefinidamente.

## B.2. Localización

```bash
ros2 launch turtlebot4_navigation localization.launch.py \
use_sim_time:=true \
map:=$(ros2 pkg prefix tb4_autonomy)/share/tb4_autonomy/maps/mapa_laboratorio_01.yaml
```

Verifica AMCL y Map Server.

## B.3. RViz2

```bash
ros2 launch turtlebot4_viz view_robot.launch.py use_sim_time:=true
```

Mantén las variables gráficas de la sesión de Ubuntu.

Establece la posición inicial de simulación mediante RViz2 o un mensaje válido en `/initialpose`.

Verifica:

```bash
ros2 run tf2_ros tf2_echo map base_link
```

Solicita mi intervención si necesitas seleccionar visualmente una posición, comprobar la correspondencia LiDAR-mapa o identificar una zona transitable.

## B.4. Batería experimental

```bash
ros2 topic pub -r 2 /battery_state_test sensor_msgs/msg/BatteryState \
"{header: {frame_id: 'base_link'}, percentage: 0.80, voltage: 16.0, present: true}"
```

## B.5. Nav2 personalizado

```bash
ros2 launch tb4_autonomy urgent_navigation.launch.py \
use_sim_time:=true \
battery_topic:=/battery_state_test
```

Comprueba los estados lifecycle y las interfaces de navegación.

## B.6. Pruebas de aceptación

Realiza las siguientes pruebas:

| ID | Prueba |
|---|---|
| PA-01 | Arranque de Gazebo headless |
| PA-02 | Recepción de LiDAR |
| PA-03 | Recepción de odometría |
| PA-04 | Localización AMCL |
| PA-05 | Activación de Nav2 |
| PA-06 | Navegación normal |
| PA-07 | Interrupción mediante meta urgente |
| PA-08 | Finalización de meta urgente |
| PA-09 | Retorno a misión normal |
| PA-10 | Protección por batería al 19 % |
| PA-11 | Prioridad de batería sobre emergencia |
| PA-12 | Recuperación al 80 % |
| PA-13 | Verificación de parámetros de tiempo |
| PA-14 | Bloqueo de batería experimental en modo físico |

No reutilices las coordenadas del mapa warehouse.

Selecciona metas válidas del mapa actual. Puedes analizar el mapa de ocupación para identificar puntos candidatos, pero debes comprobar que sean transitables y solicitar mi intervención cuando sea necesario.

Documenta cada prueba con:

- Comando utilizado.
- Resultado esperado.
- Resultado observado.
- Evidencia disponible.
- Estado: PASS, FAIL, BLOCKED o NOT TESTED.

No inventes evidencias ni marques como aprobadas pruebas que no se ejecutaron.

# 10. FASE C — COMPATIBILIDAD CON ROBOT FÍSICO

El objetivo es conservar los mismos nodos, Behavior Tree y archivos de configuración.

No crear un launch maestro.

En simulación se utilizará:

```bash
use_sim_time:=true
```

En el robot físico:

```bash
use_sim_time:=false
```

Modo físico:

1. Detener todos los componentes de simulación.
2. Encender el TurtleBot4.
3. Configurar la comunicación DDS según el robot real.
4. Verificar los tópicos físicos.
5. Levantar localización.
6. Levantar RViz2.
7. Establecer la posición física real.
8. Levantar Nav2 personalizado.
9. Ejecutar las misiones.

Localización física:

```bash
ros2 launch turtlebot4_navigation localization.launch.py \
use_sim_time:=false \
map:=$(ros2 pkg prefix tb4_autonomy)/share/tb4_autonomy/maps/mapa_laboratorio_01.yaml
```

RViz2:

```bash
ros2 launch turtlebot4_viz view_robot.launch.py use_sim_time:=false
```

Nav2:

```bash
ros2 launch tb4_autonomy urgent_navigation.launch.py \
use_sim_time:=false \
battery_topic:=/battery_state
```

No ejecutar Gazebo en modo físico.

No utilizar la posición inicial de simulación como posición física automática.

No conectar ni mover un robot físico sin mi autorización expresa.

Si el robot físico no está disponible, clasifica su validación experimental como pendiente.

# 11. FASE D — ACTUALIZACIÓN DEL README

Actualiza el archivo `README.md` en español, utilizando una estructura profesional, técnica y fácil de seguir.

Debe incluir:

1. Nombre del proyecto.
2. Descripción.
3. Objetivo general.
4. Arquitectura del sistema.
5. Jerarquía de prioridades.
6. Diagrama Mermaid del flujo de navegación.
7. Estructura de directorios.
8. Requisitos de software.
9. Dependencias.
10. Instalación desde GitHub.
11. Instalación desde ZIP.
12. Configuración del workspace.
13. Compilación con Colcon.
14. Configuración DDS.
15. Simulación con Gazebo.
16. Simulación headless.
17. Localización AMCL.
18. Visualización RViz2.
19. Posición inicial del robot.
20. Obtención de coordenadas mediante Publish Point.
21. Navegación normal.
22. Navegación urgente.
23. Interfaz `/mission_goal`, únicamente según su implementación comprobada.
24. Prueba de batería baja.
25. Procedimiento completo para robot físico.
26. Tabla de equivalencia simulación versus robot físico.
27. Tópicos y acciones ROS 2.
28. Resultados de validación.
29. Solución de problemas.
30. Limitaciones.
31. Autoría, atribuciones y licencia.

Utiliza bloques de comandos directamente copiables.

Incluye la asignación de terminales que utilizamos durante las pruebas:

- T1: Gazebo.
- T2: Diagnóstico y compilación.
- T3: Localización.
- T4: RViz2.
- T5: Nav2.
- T7: Navegación normal.
- T8: Navegación urgente.
- T9: Batería experimental.

Evita utilizar rutas absolutas específicas de mi computadora en los comandos destinados a terceros.

Explica claramente que en el robot físico no se ejecutan T1 ni T9.

No modifiques la licencia ni elimines atribuciones existentes sin autorización.

# 12. FASE E — ACTUALIZACIÓN DE GITHUB

Inspecciona el repositorio Git existente.

Ejecuta inicialmente operaciones de lectura:

```bash
git status
git remote -v
git branch --show-current
git log -5 --oneline
```

Si el workspace de validación no contiene `.git`, identifica el repositorio original sin inicializar otro innecesariamente.

No crees un repositorio remoto nuevo.

No borres el historial anterior.

Compara el contenido funcional del paquete limpio contra el repositorio existente.

Presenta:

- Archivos nuevos.
- Archivos modificados.
- Archivos retirados.
- Diferencias relevantes.
- Rama de destino.
- URL remota verificada.

Comprueba que no se incluyan archivos sensibles, credenciales, tokens, configuraciones personales ni información innecesaria.

Excluye:

```text
build/
install/
log/
.vscode/
__pycache__/
*.pyc
*.bak
*.backup
*.swp
```

Propón un commit descriptivo, por ejemplo:

```text
Finalize portable TurtleBot4 priority navigation package
```

Solicita mi autorización antes de realizar el commit y el push.

No ejecutes force push.

Después de actualizar GitHub, verifica que los archivos publicados correspondan a la versión validada.

# 13. FASE F — GENERACIÓN DEL ZIP DEFINITIVO

Genera un archivo:

`tb4_autonomy_final.zip`

Debe contener únicamente:

- Código fuente.
- Behavior Tree.
- Configuración Nav2.
- Archivos launch.
- Mapa YAML y PGM.
- Mundo SDF.
- CMakeLists.txt.
- package.xml.
- README.md.
- .gitignore.
- Archivos de licencia y atribución correspondientes, si existen.
- Documentación final pertinente.

No incluir:

- Binarios compilados.
- Directorios build, install o log.
- Historial `.git`.
- Archivos de Visual Studio Code.
- Respaldos.
- Archivos temporales.
- Configuraciones específicas de mi computadora.

Verifica el contenido del ZIP y genera su hash SHA-256.

El ZIP debe poder extraerse dentro de `src/` de un workspace ROS 2.

Realiza una prueba de extracción en un nuevo workspace independiente, verifica dependencias y compila con:

```bash
source /opt/ros/humble/setup.bash

colcon build --packages-select tb4_autonomy
```

No sobrescribas los workspaces existentes.

# 14. FASE G — GUÍA DEFINITIVA

Genera adicionalmente un archivo:

`GUIA_OPERACION.md`

Debe ser un manual práctico centrado en los comandos de instalación y operación.

Organízalo en:

- Instalación inicial.
- Configuración de terminales.
- Simulación gráfica.
- Simulación headless.
- Navegación normal.
- Navegación urgente.
- Prueba de batería baja.
- Recuperación de misión.
- Implementación en TurtleBot4 físico.
- Diagnóstico de errores.
- Apagado ordenado del sistema.

Incluye una sección de referencia rápida para utilizar durante las demostraciones y exposiciones.

# 15. METODOLOGÍA DE TRABAJO

Trabaja por fases y mantén un checklist actualizado.

No ejecutes todas las tareas de manera desordenada.

Utiliza herramientas de terminal para verificar resultados reales.

No declares que algo funciona únicamente porque el código parece correcto.

Cuando una tarea requiera interacción visual o física, detente en ese punto, indícame exactamente qué debo hacer y continúa después de recibir mi confirmación.

Conserva respaldos de los archivos que modifiques.

Registra las modificaciones realizadas.

Diferencia siempre:

- Funcionalidad previamente validada.
- Funcionalidad comprobada durante esta sesión.
- Funcionalidad pendiente.
- Hipótesis técnica.
- Error confirmado.

# 16. ENTREGABLES FINALES

Al terminar, presenta:

1. Informe de pruebas de aceptación.
2. README actualizado.
3. Guía de operación.
4. Resumen de modificaciones.
5. Repositorio GitHub actualizado, previa autorización.
6. ZIP definitivo.
7. Hash SHA-256 del ZIP.
8. Resultado de compilación desde el ZIP.
9. Checklist final.
10. Lista de limitaciones pendientes.
11. Procedimiento para validación física.

# INSTRUCCIÓN DE INICIO

Comienza únicamente por la FASE A.

Inspecciona el workspace `~/tb4_validacion_final`, comprueba la estructura existente y presenta un diagnóstico breve.

Después, procede con la última prueba funcional.

No comiences a modificar el código ni a actualizar GitHub antes de verificar el estado real del proyecto.

Recuerda: el sistema ya funciona. Tu misión es finalizarlo y prepararlo para su distribución, no reconstruirlo.