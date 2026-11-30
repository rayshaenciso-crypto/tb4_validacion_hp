# Manifiesto de distribución pendiente

El ZIP definitivo se llamará `tb4_autonomy_final.zip` y se generará después de confirmar la Fase B. Debe extraerse dentro de `src/` de un workspace ROS 2 Humble.

## Contenido

Se incluirá únicamente `tb4_autonomy/` con código fuente, Behavior Tree, configuración Nav2, launches, mapas, mundo SDF, `CMakeLists.txt`, `package.xml`, `.gitignore`, `README.md`, `GUIA_OPERACION.md`, `CHECKLIST.md` y este manifiesto. Se conservará cualquier licencia o atribución aprobada.

## Exclusiones

No incluir `build/`, `install/`, `log/`, `.git/`, `.vscode/`, `__pycache__/`, `*.pyc`, `*.bak`, `*.backup`, `*.swp`, archivos de grafo, registros, monitores auxiliares ni configuraciones locales.

## Verificación antes de entrega

1. Revisar la lista de archivos del ZIP.
2. Calcular SHA-256.
3. Extraer en un workspace nuevo fuera de los existentes.
4. Ejecutar `rosdep install --from-paths src --ignore-src -r -y` cuando corresponda.
5. Compilar con `colcon build --packages-select tb4_autonomy`.
6. Registrar el resultado en `CHECKLIST.md`.

El ZIP, su hash y la prueba de extracción continúan pendientes para no declarar definitiva una distribución antes de completar la validación funcional limpia.
