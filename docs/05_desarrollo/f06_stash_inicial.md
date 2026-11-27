# F06 — Stash (implementación inicial)

- Consulta y búsqueda de entradas locales con fecha, descripción, hash y commit base.
- Guardado de cambios rastreados, preparados y no preparados, con descripción y revisión. Los archivos no rastreados o ignorados no se incluyen.
- Recuperación mediante `git stash apply --index` sobre el commit base exacto y con área de trabajo limpia; conserva la entrada guardada.
- Eliminación individual con confirmación explícita y advertencia de posible pérdida definitiva. No hay eliminación masiva ni pop automático.
- Revisión vinculada al estado del stash, rama, HEAD, índice y diferencias rastreadas para guardado; verificación antes de ejecutar y bloqueo compartido de la aplicación.
- Se rechazan colisiones detectadas con archivos existentes y operaciones incompatibles. No se modifica la configuración global ni se agrega una migración SQLite. Las operaciones se registran en la tabla existente.
- Límites: no guarda archivos no rastreados; no recupera entradas externas que los incluyen; no aplica sobre otro commit base. El bloqueo no controla procesos Git externos; evitar operaciones concurrentes desde otra herramienta.

Validación: 7 pruebas nuevas, 81 en total en Linux (Git 2.47.3, Python 3.13 con adaptación de sintaxis de excepciones en copia de prueba). Sintaxis TypeScript verificada mediante transpileModule. Pendientes: Ruff, verificación de tipos, lint, build y prueba visual/funcional en Windows. No se instalaron dependencias frontend en el entorno de prueba.
