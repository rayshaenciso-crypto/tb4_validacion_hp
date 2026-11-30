# Checklist de cierre — `tb4_autonomy`

Actualizado: 2026-11-27. Estados: **PASS**, **HISTÓRICO**, **PENDIENTE** y **BLOCKED**.

## Fase A — Auditoría previa

- [x] **PASS** Instrucciones, estructura, ROS 2 Humble, launch, BT, C++, Nav2, mapa y mundo revisados.
- [x] **PASS** Plugins, ejecutables y recursos instalados verificados.
- [x] **PASS** Sin procesos previos de Gazebo, AMCL ni Nav2 detectados antes de la prueba.
- [x] **PASS** Referencia Git identificada: `main`, remoto `https://github.com/rayshaenciso-crypto/tb4_autonomy.git`.
- [x] **PASS** Cambios locales de la referencia Git identificados y preservados.

## Fase B — aceptación en workspace limpio

- [x] **PASS** PA-01 arranque Gazebo headless.
- [x] **PASS** PA-02 LiDAR (`/scan`).
- [x] **PASS** PA-03 odometría (`/odom`).
- [x] **PASS** PA-04 AMCL y Map Server.
- [x] **PASS** PA-05 Nav2 personalizado.
- [x] **PASS** PA-06 navegación normal.
- [x] **PASS** PA-07 meta urgente.
- [x] **PASS** PA-08 finalización urgente.
- [x] **PASS** PA-09 retorno normal.
- [x] **PASS** PA-10 batería al 19 %.
- [x] **PASS** PA-11 prioridad batería sobre urgente.
- [x] **PASS** PA-12 recuperación al 80 %.
- [ ] **PENDIENTE** PA-13 parámetros de tiempo.

El intento en esta sesión quedó **BLOCKED**: el sandbox impidió crear sockets DDS/Fast RTPS. No es un fallo confirmado del paquete; las pruebas deben repetirse en una terminal normal de Ubuntu.

## Validaciones históricas

- [x] **HISTÓRICO** Navegación normal, urgencia, retorno a misión y protección por batería.
- [x] **HISTÓRICO** Prioridad batería > urgente > normal.
- [x] **HISTÓRICO** Simulación gráfica/headless, warehouse y laboratorio.
- [x] **HISTÓRICO** Compilación limpia, rosdep, cinco plugins BT y dos ejecutables.

## Cierre

- [x] **PASS** README y guía de operación preparados.
- [x] **PASS** Diferencias con la referencia Git revisadas.
- [x] **PASS** Manifiesto de ZIP preparado.
- [ ] **PENDIENTE** Validación física, ZIP, hash, extracción/compilación y actualización de GitHub.
- [ ] **PENDIENTE** Commit y push, previa autorización expresa.

## Preparación del repositorio HP — 2026-11-30

- [x] **PASS** Copia separada de fuentes, documentación y evidencias; no se modificó el workspace de origen.
- [x] **PASS** Excluidos de la copia los directorios `build/`, `install/`, `log/` y temporales locales.
- [x] **PASS** La última misión simulada conservada se declara inconclusa en `README_REPOSITORIO.md`.
- [ ] **PENDIENTE** Confirmar destino remoto, realizar commit y push con autorización explícita.
- [ ] **PENDIENTE** Repetir aceptación funcional de la última configuración y validación física tras recuperar Create 3.
- [x] **PASS** Compilación de la copia nueva con `colcon build --packages-select tb4_autonomy --base-paths src --symlink-install` en ROS 2 Humble; 1 paquete completado. El launch resolvió sus argumentos sin arrancar Gazebo.
