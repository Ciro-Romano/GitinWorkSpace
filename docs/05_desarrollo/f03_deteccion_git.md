# F03.01 — Detección de Git

Estado: implementado parcialmente; pendiente de validación Windows.

- Se agrega una consulta específica `get_git_info` al Bridge sin alterar `get_app_info`.
- Se busca Git en rutas absolutas del PATH, excluyendo el directorio de trabajo. Se ejecuta únicamente `git --version`, sin shell, con tiempo máximo de cinco segundos y entorno reducido, en un directorio temporal.
- Se presenta la versión detectada en la barra de estado y la ruta en Configuración. La detección no equivale a verificar la firma o procedencia del ejecutable ni a aprobar una versión mínima; esos controles corresponden a F03.02 y posteriores.
- No se inspeccionan ni modifican repositorios, ni se ejecutan comandos proporcionados por el frontend.
- Se verificaron siete pruebas aisladas y una consulta real de versión en Linux; no se ha comprobado el funcionamiento en Windows, la compilación completa con dependencias locales ni Ruff.

## Validación local

Desde la raíz: `python -m ruff format backend tests main.py`, `python -m ruff check backend tests main.py`, `python -m pytest -q`. Desde frontend: `npm run lint`, `npm run build`. Ejecutar `python main.py` desde la raíz y comprobar que Configuración y la barra inferior muestran la versión de Git instalada.

Este paquete supone que se conserva la interfaz F02 original y el Bridge inicial de F01. Si fueron modificados localmente, integrar los cambios manualmente. No cierra F02 ni F03.
