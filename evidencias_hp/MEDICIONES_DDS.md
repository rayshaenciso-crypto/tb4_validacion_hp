# Mediciones en vivo de la auditoría HP

Transcripción de la salida observada en las consultas fuera del sandbox. No representa un rosbag.

| Señal | Ventana 1 | Ventana 2 |
|---|---:|---:|
| /clock inicio → fin, tiempo simulado | 231.813 → 234.657 s | 249.579 → 252.481 s |
| RTF | 0.3098 | 0.2905 |
| /odom muestras, frecuencia real | 172, 18.80 Hz | 138, 18.11 Hz |
| /scan muestras, frecuencia real | 173, 18.80 Hz | 178, 18.17 Hz |
| Reloj menos stamp scan | 1–18 ms | 1–17 ms |
| TF odom→base_link muestras | 172 | 138 |
| TF exacta LiDAR→base_link y LiDAR→odom | sin consulta exacta | 98/98 cada enlace |
| TF exacta LiDAR→map | sin consulta exacta | 96/98, dos faltantes al inicio del búfer |

En la segunda muestra la suscripción transient local aisló al diferencial. Ambas políticas observaron 138 marcas de odom→base_link coincidentes. /clock, /odom y /scan tenían un publicador cada uno. Se observaron cambios de odom y TF en la segunda ventana. AMCL y Map Server estaban active, al igual que joint_state_broadcaster y diffdrive_controller. La pose AMCL pasó aproximadamente de (-1.6846,-3.4366), diagonal (2.07101,1.24454,0.82281), a (-1.708,-3.4472), diagonal (1.94145,1.25111,0.86591). /battery_state reportó 0.982946. La consulta final a NavigateToPose devolvió False y solo encontró amcl y map_server entre los nodos relevantes. No encontró priority_navigation_node. El YAML de la ejecución previa resolvió 52/52 bibliotecas.

La primera implementación de la sonda falló porque el executor estándar de rclpy Humble no entrega metadatos al callback. La medición válida adaptó la lectura y usó durabilidad para atribuir TF; el callback no obtuvo GID por mensaje. La medida exacta de TF se hizo con un búfer de esta sonda.
