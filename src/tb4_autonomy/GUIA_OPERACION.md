# Guía de operación — `tb4_autonomy`

Manual práctico para ROS 2 Humble y TurtleBot4 Standard. Consulte `CHECKLIST.md` para conocer qué resultados están confirmados en la sesión actual.

## Instalación inicial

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

En toda terminal de trabajo:

```bash
source /opt/ros/humble/setup.bash
source ~/tb4_ws/install/setup.bash
export ROS_DOMAIN_ID=0
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
```

Confirme el paquete activo con `ros2 pkg prefix tb4_autonomy`.

## Configuración de terminales

| Terminal | Propósito |
|---|---|
| T1 | Gazebo |
| T2 | Diagnóstico |
| T3 | AMCL y Map Server |
| T4 | RViz2 |
| T5 | Nav2 personalizado |
| T7 | Misión normal |
| T8 | Meta urgente |
| T9 | Batería experimental |

No ejecute `priority_navigation_node` con el BT personalizado durante la operación normal.

## Simulación gráfica y headless

T1, con ventana gráfica:

```bash
ros2 launch tb4_autonomy laboratorio_sim.launch.py headless:=false
```

T1, sin interfaz gráfica:

```bash
ros2 launch tb4_autonomy laboratorio_sim.launch.py headless:=true
```

T2, confirme datos antes de continuar:

```bash
timeout 15s ros2 topic echo /clock --once
timeout 15s ros2 topic echo /odom --once
timeout 15s ros2 topic hz /scan
```

## Localización y visualización

T3:

```bash
ros2 launch turtlebot4_navigation localization.launch.py \
  use_sim_time:=true \
  map:=$(ros2 pkg prefix tb4_autonomy)/share/tb4_autonomy/maps/mapa_laboratorio_01.yaml
```

T4:

```bash
ros2 launch turtlebot4_viz view_robot.launch.py use_sim_time:=true
```

En RViz2, seleccione **2D Pose Estimate** y marque la posición inicial del robot. Use **Publish Point** para obtener metas en zonas transitables. Verifique la localización desde T2:

```bash
timeout 15s ros2 run tf2_ros tf2_echo map base_link
```

## Nav2, misión normal y meta urgente

T9 inicia primero la fuente de batería experimental:

```bash
ros2 topic pub -r 2 /battery_state_test sensor_msgs/msg/BatteryState \
"{header: {frame_id: 'base_link'}, percentage: 0.80, voltage: 16.0, present: true}"
```

T5 inicia Nav2:

```bash
ros2 launch tb4_autonomy urgent_navigation.launch.py \
  use_sim_time:=true \
  battery_topic:=/battery_state_test
```

En T7, envíe la misión normal desde RViz2 mediante **Nav2 Goal**. Espere que el robot avance antes de continuar.

En T8, publique una meta urgente válida del mismo mapa:

```bash
ros2 topic pub --once /urgent_goal geometry_msgs/msg/PoseStamped \
"{header: {frame_id: map}, pose: {position: {x: X, y: Y, z: 0.0}, orientation: {w: 1.0}}}"
```

Sustituya `X` e `Y` por una ubicación libre comprobada. El resultado esperado es la interrupción de la misión normal, atención de la urgente y retorno a la original.

## Batería baja y recuperación

Detenga el publicador de 80 % de T9 con `Ctrl+C`, y publique 19 %:

```bash
ros2 topic pub -r 2 /battery_state_test sensor_msgs/msg/BatteryState \
"{header: {frame_id: 'base_link'}, percentage: 0.19, voltage: 16.0, present: true}"
```

El BT debe priorizar la batería: cancelar navegación, intentar retroceso, intentar giro y esperar. Las protecciones nativas pueden impedir el movimiento. Para recuperar, sustituya `0.19` por `0.80`; una meta urgente pendiente tiene prioridad sobre la misión normal conservada.

## TurtleBot4 físico

Detenga T1, T5 y T9 de la simulación antes de conectar con el robot. Configure la comunicación DDS del robot, confirme los tópicos reales y establezca la pose inicial física en RViz2. No use datos ficticios de batería ni la pose inicial simulada.

```bash
ros2 launch turtlebot4_navigation localization.launch.py \
  use_sim_time:=false \
  map:=$(ros2 pkg prefix tb4_autonomy)/share/tb4_autonomy/maps/mapa_laboratorio_01.yaml

ros2 launch turtlebot4_viz view_robot.launch.py use_sim_time:=false

ros2 launch tb4_autonomy urgent_navigation.launch.py \
  use_sim_time:=false \
  battery_topic:=/battery_state
```

No se ejecutan T1 ni T9 en el robot físico. No mueva ni conecte el robot sin autorización expresa.

## Diagnóstico de errores

| Síntoma | Acción |
|---|---|
| No aparece el paquete | Cargue el `install/setup.bash` del workspace correcto y compruebe `ros2 pkg prefix`. |
| No hay `/clock`, `/odom` o `/scan` | Revise Gazebo, `ROS_DOMAIN_ID`, Fast RTPS y los puentes antes de iniciar AMCL/Nav2. |
| No existe `map -> base_link` | Reenvíe la pose inicial y compruebe la correspondencia LiDAR-mapa. |
| Nav2 no se activa | Consulte `ros2 lifecycle nodes` y los estados lifecycle. |
| El modo físico rechaza batería de prueba | Es la protección intencional del launch. Use `/battery_state`. |

## Apagado ordenado

1. Cancele las metas activas en RViz2 o espere su finalización.
2. Detenga T8, T7 y T9 con `Ctrl+C`.
3. Detenga Nav2 en T5, RViz2 en T4, localización en T3 y Gazebo en T1.
4. En robot físico, detenga los nodos ROS antes de apagar el robot siguiendo el procedimiento operativo del fabricante.

## Referencia rápida para demostración

```bash
# T1
ros2 launch tb4_autonomy laboratorio_sim.launch.py headless:=false

# T3
ros2 launch turtlebot4_navigation localization.launch.py use_sim_time:=true map:=$(ros2 pkg prefix tb4_autonomy)/share/tb4_autonomy/maps/mapa_laboratorio_01.yaml

# T4
ros2 launch turtlebot4_viz view_robot.launch.py use_sim_time:=true

# T9
ros2 topic pub -r 2 /battery_state_test sensor_msgs/msg/BatteryState "{header: {frame_id: 'base_link'}, percentage: 0.80, voltage: 16.0, present: true}"

# T5
ros2 launch tb4_autonomy urgent_navigation.launch.py use_sim_time:=true battery_topic:=/battery_state_test
```
