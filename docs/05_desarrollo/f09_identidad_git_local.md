# F09 — Identidad Git local (RF-117)

Implementación adelantada para completar el flujo de commit sin consola.

- Consultar y guardar `user.name` y `user.email` exclusivamente en el repositorio seleccionado y autorizado, utilizando el perfil de ejecución y bloqueo existentes.
- Editor accesible desde Configuración y desde Commit. Si falta identidad, la revisión abre el editor; conserva el mensaje y los cambios preparados.
- Revisión del commit muestra el autor. El token incluye la identidad revisada; cambios posteriores invalidan la confirmación.
- Se validan ambos campos antes de escribir; los dos comandos de configuración no forman una transacción conjunta. Si falla una parte, se pide recargar y revisar los valores antes de reintentar.
- El registro SQLite guarda el tipo de operación y su resultado, no el nombre ni el correo.
- No se cambia la configuración Git global ni se amplían las operaciones de sincronización.
- Las restricciones de seguridad y limitaciones de F03/F05 permanecen vigentes.

## Validación

61 pruebas backend aprobadas con Git real y repositorios temporales en Linux, Python 3.13 (adaptación únicamente de sintaxis de excepciones de Python 3.14 en una copia de pruebas). Cinco archivos TypeScript transpilados sin diagnósticos de sintaxis. Pendiente: Ruff, ESLint, compilación completa, pruebas visuales y ejecución en Windows con las dependencias del proyecto.

## Base

Código fuente del commit `06b3809` más el paquete F07 de sincronización. Aplicar únicamente sobre esa base o revisar cambios locales antes de reemplazar los archivos.
