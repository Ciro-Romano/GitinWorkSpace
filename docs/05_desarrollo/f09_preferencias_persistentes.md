# F09 — Preferencias persistentes

## Alcance

- Apariencia: tema claro, oscuro o sistema; barra lateral compacta; densidad normal o compacta; estado del panel inferior de operaciones.
- Selección del último repositorio por workspace, restaurada al iniciar y cambiar de espacio. Si no existe un vínculo válido, no se selecciona ningún repositorio.
- Persistencia local mediante la tabla `preferences` de SQLite (V1). Sin migración ni dependencia nueva. No altera Git ni concede confianza.
- Solo se admiten valores y claves explícitamente permitidos. Las escrituras de apariencia se ordenan desde el frontend; los cambios de selección se validan transaccionalmente. Quitar un vínculo o eliminar un workspace elimina la selección correspondiente.
- Los cambios se aplican de inmediato y se guardan de forma asíncrona. Si falla el guardado, se muestra un aviso. No se garantiza guardar cambios pendientes si se cierra el proceso inmediatamente.

## Validación

- Backend: 130 pruebas aprobadas en Linux con adaptación temporal de la sintaxis de excepciones para Python 3.13.
- Frontend: 16 pruebas Node aprobadas; sintaxis de los archivos TS/TSX modificados verificada.
- Pendiente: Ruff, ESLint, comprobación completa de tipos, build y validación interactiva en Windows. Probar cambio de tema, densidad, panel y barra lateral, reinicio y cambio entre dos workspaces con repositorios distintos.
