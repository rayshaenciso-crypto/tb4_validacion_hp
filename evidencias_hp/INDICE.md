# Evidencia HP

Registros ROS seleccionados de la sesión del 29 de noviembre de 2026. Se conservaron tiempos de pared y tiempos simulados del mensaje. Se normalizaron la ruta de inicio personal, el nombre de la HP y los escapes ANSI en los logs copiados. Los hashes de origen se indican abajo. Los temporales XML/YAML se preservan como evidencia histórica, fuera de src. La ruta /tmp del YAML corresponde a la ejecución HP. No usar esos archivos para arrancar.

Gazebo se documenta con el log ROS de su servidor, los spawners, bridges y el registro de launch. No se recuperó una grabación íntegra de la consola de Gazebo ni rosbag. Los datos DDS de la auditoría se consignan como transcripción. El inventario de versiones es el de la HP al preparar la copia. Los paquetes del sistema se resuelven con las dependencias de Humble en la Legion.

| Registro en registros/ | Origen relativo a ~/.ros/log | SHA-256 del origen |
|---|---|---|
| launch_gazebo.log | 2026-11-29-23-11-40-536432-HP-61254/launch.log | cfe392df5135579ffcfe500c5cc0ccfa14079981861a8b57283fe0d92e17f930 |
| launch_localizacion.log | 2026-11-29-23-12-47-691369-HP-62322/launch.log | 574964de06eb1ed95341fe8d130c9e01dd61acd1608ea0941e4fd45382938c63 |
| launch_nav2.log | 2026-11-29-23-14-16-878025-HP-62615/launch.log | cd0711dc49c046aa2782bd883be76f397e3577ca9f37ecbb3e1673a9b82a1888 |
| gazebo_servidor.log | ign gazebo server_61614_1796011903719.log | a2e74db781c42966a514c5cb33a7a0336109285d53b020a544caf459266a9056 |
| spawner_joint_state.log | python3_61403_1796011901576.log | 6fdebd676eb02f01b50d4d859e598e32a7f0ce494d94902a8ec6bbff7337b456 |
| spawner_diffdrive.log | python3_62150_1796011904592.log | 8c98f2e9b790c4f9e56bc03b0368df67b1cfdc8044c85636d76a671243864b32 |
| bridge_clock.log | parameter_bridge_61259_1796011901356.log | 86f963b462ba22986dd88ca4fcc0abc55b55877326929f6f44538b4b3c61c244 |
| bridge_lidar.log | parameter_bridge_61353_1796011901400.log | 664c1417ac278ccaa1adf617690b6653b1ea95f0738536ff87088a229a11b0d4 |
| create3_motion_control.log | motion_control_61432_1796011901386.log | 3e40f02016d47e28a9eb3b54bba1f9bdb890d15f089b94e8a7928ccfa1b76127 |
| amcl.log | amcl_62325_1796011967907.log | a14abd81d1d2ca1b06ac16a8e3342469d893d273e830b1a532a3cac16d99f7d4 |
| map_server.log | map_server_62323_1796011967924.log | f1e09dd43bb07a0a66975735f8619f1cb8229fdcd8034e8ddd22ab6a4eb15bfa |
| lifecycle_localizacion.log | lifecycle_manager_62327_1796011967903.log | 4d3d511ffc5f5b3758efe7bf3a0456a6c97c585fc6fbe2e7c6df75972f0130a9 |
| rviz.log | rviz2_62405_1796011980806.log | 884ebe74648d46b503b291b452bc3b8903ec943452dd1875512be13b0443af57 |
| controller.log | controller_server_62618_1796012057200.log | e3591b1a65cae4f0c360e270cccf422d9385b11f71cf2c08bdbd67894d76c4cb |
| planner.log | planner_server_62622_1796012057198.log | ad145d04fd459d0d816974a0cd9580508ca8c0adb75bca7cc107c1917f55cd3f |
| bt_navigator.log | bt_navigator_62626_1796012057213.log | 4ec7048f04e7f6bf10f4269b7e11240a88524adca7777ba3238f86434a85c627 |
| behavior_server.log | behavior_server_62624_1796012057203.log | aa8f3583b9fcf7f42414862c23e04687b06a7cdd114da59350a264c5a4e45ce8 |
| lifecycle_nav2.log | lifecycle_manager_62632_1796012057202.log | 41afb0a2551f8689bef65c489e8856d105e5cf03900ebcbdfd6f5963253416c3 |
| smoother.log | smoother_server_62620_1796012057198.log | c15ba829ecd49d7db58a28973a9a93867cced1eb7426132bbfb4d1b65169d86b |
| waypoint_follower.log | waypoint_follower_62628_1796012057199.log | b7aa6db8ce4bea8138e483d6a6f98d7180e2a1deb311479d06e0a6a2d7643f2b |
| velocity_smoother.log | velocity_smoother_62630_1796012057198.log | fd7eaf5f1ce62539debb1f55fe980a1416b1cff9dfbdb2f395a5b6787cd3aca5 |
| turtlebot4_node.log | turtlebot4_node_61376_1796011901368.log | 54d2e135e8fd1adfa74637aa4f22207cf5f3663986dae962c3249e43b9942417 |
