# Navegación autónoma priorizada para TurtleBot4

`tb4_autonomy` es un paquete ROS 2 Humble para TurtleBot4 Standard que integra Nav2, AMCL y plugins de BehaviorTree.CPP v3. Su objetivo es conservar una misión normal, atender una meta urgente y aplicar protección por batería baja.

**Autora:** Raysha Enciso Ravelo  
**Compatibilidad:** Ubuntu 22.04, ROS 2 Humble, TurtleBot4 Standard e Ignition Gazebo Fortress.

## Arquitectura y prioridades

La jerarquía es: batería baja, meta urgente y meta normal. Con batería inferior a `0.20`, el árbol interrumpe la navegación, intenta retroceder 0.10 m a 0.10 m/s, intenta girar aproximadamente 90° y espera la recuperación. Los movimientos siguen sujetos a las protecciones nativas del Create 3.

```mermaid
flowchart TD
  N[Meta normal] --> B{¿Batería < 20 %?}
  U[Meta urgente] --> B
  B -- Sí --> R[BackUp, Spin y espera]
  R --> B
  B -- No --> Q{¿Meta urgente?}
  Q -- Sí --> E[Navegar a urgente]
  E --> N
  Q -- No --> M[Navegar a misión normal]
```

El launch `urgent_navigation.launch.py` crea versiones temporales del XML y YAML para seleccionar el tópico de batería sin modificar el árbol fuente. En modo físico rechaza un tópico distinto de `/battery_state`.

`priority_navigation_node` implementa `/mission_goal` y `/urgent_goal` como alternativa de operación. No debe iniciarse junto con el sistema de prioridades del Behavior Tree sin comprobar previamente sus interacciones.

## Estructura

```text
tb4_autonomy/
├── behavior_trees/urgent_route.xml
├── config/nav2_urgent.yaml
├── launch/{laboratorio_sim,urgent_navigation}.launch.py
├── maps/mapa_laboratorio_01.{yaml,pgm}
├── src/*.cpp
├── worlds/laboratorio.sdf
├── GUIA_OPERACION.md
├── CMakeLists.txt
├── package.xml
└── README.md
```

El paquete instala cinco plugins BT: `urgent_goal_bt_node`, `get_urgent_goal_bt_node`, `clear_urgent_goal_bt_node`, `navigation_goal_selector_bt_node` y `urgent_goal_completed_bt_node`; además de `log_status_node` y `priority_navigation_node`.

El mapa usa 0.05 m/píxel, 104 × 375 píxeles, origen `[-3.9, -11.3, 0]` y modo `trinary`. El mundo SDF es una reconstrucción operativa desde el mapa, no una réplica 3D exacta del laboratorio.

## Requisitos e instalación

Se requiere Ubuntu 22.04, ROS 2 Humble, Nav2, TurtleBot4 Navigation, TurtleBot4 Viz, BehaviorTree.CPP v3, dependencias de simulación TurtleBot4/Ignition, `ros_ign_gazebo`, `ros_gz_bridge` y `colcon`.

### Desde GitHub

```bash
mkdir -p ~/tb4_ws/src
cd ~/tb4_ws/src
git clone https://github.com/rayshaenciso-crypto/tb4_autonomy.git
cd ..
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --packages-select tb4_autonomy
source install/setup.bash
```

### Desde ZIP

La generación de `tb4_autonomy_final.zip` sigue pendiente de la validación funcional limpia. Cuando esté disponible:

```bash
mkdir -p ~/tb4_ws/src
unzip tb4_autonomy_final.zip -d ~/tb4_ws/src
cd ~/tb4_ws
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --packages-select tb4_autonomy
source install/setup.bash
```

En cada terminal:

```bash
source /opt/ros/humble/setup.bash
source ~/tb4_ws/install/setup.bash
export ROS_DOMAIN_ID=0
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
ros2 pkg prefix tb4_autonomy
```

## Terminales de operación

| Terminal | Función |
|---|---|
| T1 | Gazebo |
| T2 | Diagnóstico y compilación |
| T3 | Localización AMCL |
| T4 | RViz2 |
| T5 | Nav2 personalizado |
| T7 | Navegación normal |
| T8 | Navegación urgente |
| T9 | Batería experimental |

## Simulación

### T1: Gazebo

```bash
ros2 launch tb4_autonomy laboratorio_sim.launch.py headless:=false
```

Para modo headless:

```bash
ros2 launch tb4_autonomy laboratorio_sim.launch.py headless:=true
```

Este launch no inicia AMCL, Nav2 ni RViz2.

### T2: sensores

```bash
timeout 15s ros2 topic echo /clock --once
timeout 15s ros2 topic echo /odom --once
timeout 15s ros2 topic hz /scan
```

### T3: AMCL y Map Server

```bash
ros2 launch turtlebot4_navigation localization.launch.py \
  use_sim_time:=true \
  map:=$(ros2 pkg prefix tb4_autonomy)/share/tb4_autonomy/maps/mapa_laboratorio_01.yaml
```

### T4: RViz2 y pose inicial

```bash
ros2 launch turtlebot4_viz view_robot.launch.py use_sim_time:=true
```

Establezca la pose con **2D Pose Estimate**. Use **Publish Point** para obtener coordenadas de celdas libres antes de enviar metas y compruebe:

```bash
ros2 run tf2_ros tf2_echo map base_link
```

### T9: batería experimental

```bash
ros2 topic pub -r 2 /battery_state_test sensor_msgs/msg/BatteryState \
"{header: {frame_id: 'base_link'}, percentage: 0.80, voltage: 16.0, present: true}"
```

### T5: Nav2 personalizado

```bash
ros2 launch tb4_autonomy urgent_navigation.launch.py \
  use_sim_time:=true \
  battery_topic:=/battery_state_test
```

Compruebe los lifecycle nodes de AMCL, Map Server, `bt_navigator`, `planner_server` y `controller_server` antes de enviar misiones.

### T7: misión normal y T8: misión urgente

En T7 use **Nav2 Goal** en RViz2 sobre una celda libre. La acción normal es `/navigate_to_pose` (`nav2_msgs/action/NavigateToPose`). Durante el desplazamiento, publique en T8 una meta comprobada del mapa actual:

```bash
ros2 topic pub --once /urgent_goal geometry_msgs/msg/PoseStamped \
"{header: {frame_id: map}, pose: {position: {x: X, y: Y, z: 0.0}, orientation: {w: 1.0}}}"
```

Sustituya `X` e `Y` por coordenadas transitables. El resultado esperado es interrupción de la misión normal, atención de la urgente y retorno a la original.

### Batería baja

Para la prueba de protección, publique `percentage: 0.19` sobre `/battery_state_test`; para recuperar, publique `0.80`. Una meta urgente pendiente debe atenderse antes de reanudar la misión normal. Nunca publique datos ficticios sobre `/battery_state` en el robot físico.

## Operación en TurtleBot4 físico

Detenga la simulación, configure DDS del robot, verifique tópicos reales y establezca la pose física en RViz2. No ejecute T1 ni T9 en el robot físico y no use la pose simulada como pose física.

```bash
ros2 launch turtlebot4_navigation localization.launch.py \
  use_sim_time:=false \
  map:=$(ros2 pkg prefix tb4_autonomy)/share/tb4_autonomy/maps/mapa_laboratorio_01.yaml

ros2 launch turtlebot4_viz view_robot.launch.py use_sim_time:=false

ros2 launch tb4_autonomy urgent_navigation.launch.py \
  use_sim_time:=false \
  battery_topic:=/battery_state
```

| Aspecto | Simulación | Robot físico |
|---|---|---|
| Tiempo | `use_sim_time:=true` | `use_sim_time:=false` |
| Gazebo | T1 | No ejecutar |
| Batería | `/battery_state_test` | `/battery_state` |
| Pose inicial | RViz2 en simulación | Estimación física en RViz2 |

No conecte ni mueva el robot físico sin autorización expresa.

## Interfaces

| Interfaz | Tipo | Uso |
|---|---|---|
| `/navigate_to_pose` | `nav2_msgs/action/NavigateToPose` | Navegación normal Nav2 |
| `/urgent_goal` | `geometry_msgs/msg/PoseStamped` | Meta urgente del BT |
| `/mission_goal` | `geometry_msgs/msg/PoseStamped` | Entrada de `priority_navigation_node` |
| `/battery_state` | `sensor_msgs/msg/BatteryState` | Batería nativa/física |
| `/battery_state_test` | `sensor_msgs/msg/BatteryState` | Batería experimental |
| `/scan`, `/odom`, `/clock`, `/tf`, `/tf_static` | ROS 2 estándar | Sensores, tiempo y transformaciones |

## Resultados, solución de problemas y limitaciones

Las validaciones históricas incluyen navegación normal, prioridad urgente, retorno de misión, protección de batería, simulación gráfica/headless y compilación limpia. La última prueba funcional de `tb4_validacion_final` permanece pendiente de confirmación en Ubuntu normal: el sandbox de Codex bloqueó sockets DDS y no constituye un fallo confirmado del paquete. Consulte `CHECKLIST.md`.

- Si el prefijo apunta a otro workspace, cargue el `install/setup.bash` correcto.
- Si faltan `/clock`, `/odom` o `/scan`, revise T1, `ROS_DOMAIN_ID`, Fast RTPS y los puentes antes de iniciar Nav2.
- Si AMCL no converge, reenvíe la pose inicial y compruebe la coincidencia LiDAR-mapa.
- Si el launch físico rechaza el tópico de prueba, es una protección intencional: use `/battery_state`.

La validación física sigue pendiente. Este paquete no es un sistema de seguridad industrial certificado.

## Autoría, atribuciones y licencia

Desarrollado por Raysha Enciso Ravelo. `package.xml` declara licencia **Proprietary**. Esta documentación no modifica licencias ni atribuciones existentes.
