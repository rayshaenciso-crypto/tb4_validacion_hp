# TurtleBot 4: validación HP y paquete tb4_autonomy

Esta copia reúne el paquete ROS 2 Humble en `src/tb4_autonomy`, la documentación de continuidad y diagnóstico, y las evidencias seleccionadas de la sesión de simulación HP del 29 de noviembre de 2026. `evidencias_hp/INDICE.md` describe el origen y los límites de los registros. Los archivos temporales XML/YAML en `evidencias_hp` son históricos; no deben usarse para arrancar el sistema.

## Estado de validación

- Existen validaciones históricas de navegación normal, urgencia, reanudación y batería, registradas en `src/tb4_autonomy/CHECKLIST.md`.
- La última misión simulada conservada en `INFORME_DIAGNOSTICO_TB4.md` no tiene resultado `SUCCEEDED`: hubo rechazo de trayectorias, fallo de replanificación y cierre mediante SIGINT. No se presenta como prueba de aceptación completada.
- La navegación física actual no está validada. En el diagnóstico del 30 de noviembre de 2026 faltaban `/odom`, `/imu` y `/battery_state` efectivos. El portal Create 3 mostró firmware G.5.4/Galactic frente al entorno Humble; no se cambió el robot.

## Estructura

- `src/tb4_autonomy/`: código, Behavior Tree, launches, configuración, mapa, mundo y guías.
- `evidencias_hp/`: mediciones e históricos de la simulación HP.
- `CONTINUIDAD_TB4.md`, `DIAGNOSTICO_TB4.md`, `INFORME_DIAGNOSTICO_TB4.md`: procedimientos y hallazgos.
- `AGENTS.md` y `PROMPT_MAESTRO.md`: instrucciones históricas del proyecto.

`build/`, `install/` y `log/` quedan fuera de Git. Para instalación y uso del paquete, consulta `src/tb4_autonomy/README.md` y `src/tb4_autonomy/GUIA_OPERACION.md`.
