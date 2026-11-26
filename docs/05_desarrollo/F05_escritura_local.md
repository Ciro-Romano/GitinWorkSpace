# F05 — Stage, Unstage y Commit local

Estado: implementación inicial; pendiente de validación en Windows.

## Alcance

- Stage individual mediante `git add -- <ruta>`.
- Unstage individual mediante `git restore --staged -- <ruta>`.
- Commit local del índice completo, previa revisión explícita de sus rutas y mensaje.
- Huella SHA-256 del índice, HEAD y rutas preparadas, comprobada nuevamente antes de confirmar.
- Registro básico de las escrituras en SQLite, sin persistir argumentos ni mensajes de commit.
- Actualización del estado tras una ejecución exitosa.

## Restricciones

Se exige confianza vigente, estructura convencional y configuración admitida. Se rechazan hooks no de ejemplo, submódulos, conflictos, detached HEAD, operaciones en curso, rutas no admitidas y configuraciones de commit avanzadas. Los commits son sin firma y requieren identidad Git local. No se modifica la configuración del usuario; unstage antes del primer commit no está soportado. La configuración global sigue excluida del perfil de ejecución. No se ofrece descarte, amend ni sincronización.

El bloqueo interno y la huella no constituyen aislamiento frente a procesos Git externos: no ejecutar operaciones concurrentes desde otros clientes. El perfil no es un sandbox; la seguridad completa de F03 sigue pendiente. Si se interrumpe una operación o su resultado no se confirma, actualizar el estado antes de reintentar. El historial de operaciones todavía no tiene una interfaz conectada.

## Validación

43 pruebas aprobadas sobre la reconstrucción de los paquetes disponibles, con Git 2.47.3 en Linux. Seis pruebas nuevas cubren stage, unstage, commit, archivos nuevos, confianza, hooks, argumentos y confirmaciones obsoletas. El código TypeScript modificado pasó transpilación sintáctica; faltan comprobación de tipos completa, Ruff, compilación y validación visual en el entorno Windows del proyecto. No se incluye SQLite operativo ni dependencias.
