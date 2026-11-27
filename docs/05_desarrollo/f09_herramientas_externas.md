# F09 — Herramientas externas

- El encabezado permite abrir el repositorio seleccionado en VS Code, VS Code Insiders o VSCodium, CMD y Explorador de Windows.
- El editor predeterminado se guarda como `interface.editor` en SQLite, sin migración. Valor inicial: `vscode`.
- Solo se buscan ejecutables en las rutas habituales de instalación de Windows; no se aceptan comandos ni rutas de ejecutable desde el frontend. Se usa `shell=False`. CMD se abre con `/d`, sin ejecutar un comando, en la carpeta del repositorio.
- Se requiere autorización vigente y se comprueba la identidad del repositorio bajo el bloqueo existente. Si cambia, vuelve a pendiente. No se lanza Git para abrir una herramienta.
- El bloqueo termina al solicitar el lanzamiento, no al cerrar el proceso externo. Las operaciones realizadas fuera de GitinWorkSpace no están controladas por sus protecciones.
- Las notificaciones confirman la solicitud de apertura, no la inicialización completa de la aplicación externa. No son operaciones Git y no se incorporan al historial SQLite de Git.
- Alcance inicial: Windows; no incluye instalaciones portables o rutas personalizadas, PowerShell ni Windows Terminal. Se requiere una prueba interactiva local.
- Validación en Linux: pruebas de lanzamiento simulado, 139 pruebas Python y 16 pruebas Node aprobadas. La ejecución de Python 3.13 utiliza una copia con sintaxis de excepciones adaptada; el paquete mantiene Python 3.14. Validación de Ruff, ESLint y build completo pendiente.
