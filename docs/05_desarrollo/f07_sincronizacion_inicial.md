# F07 — Sincronización remota inicial

Base: commit `06b3809f842ad16e5971b56a9ec43ce1009f2e8e`.
Estado: implementación inicial, pendiente de validación en Windows.

## Alcance

- Pestaña Remotos y accesos desde la barra superior.
- Consulta de remotos, rama y upstream; ahead/behind según referencias locales.
- Fetch de ramas sin tags ni prune; Pull con fetch explícito del upstream y merge fast-forward only; Push de una rama explícita sin force ni tags.
- Primer Push configura upstream si no existe. Agregar origin cuando no existe; no reemplaza configuraciones existentes.
- Revisión previa de destino y comprobación de snapshot antes de ejecutar. No es una protección atómica frente a otros procesos Git ni un token de autorización de un solo uso.
- Reutilización del bloqueo, validaciones de confianza y restricciones de escritura anteriores. Pull requiere árbol limpio, rechaza divergencias y no utiliza autostash.
- Registro de resultado y metadatos de sincronización en las tablas existentes. No requiere migración SQLite. El registro de operaciones general de la UI sigue pendiente.
- HTTPS estándar sin credenciales embebidas, con verificación TLS; GCM no interactivo en Windows. No se aceptan SSH, URLs con credenciales, remotos de transporte local o refspecs personalizados en producción. No se leen configuraciones globales Git para ejecutar la sincronización.
- Errores sanitizados, timeout de red de 120 segundos por proceso; un error no implica reversión. No se implementa cancelación ni resolución de conflictos.

## Validación

- 59 pruebas aprobadas (52 existentes y 7 nuevas) en Linux, Git 2.47.3, Python 3.13. Se adaptó únicamente la sintaxis de las cláusulas except múltiples de Python 3.14 en una copia temporal para ejecutar pruebas; el código distribuido conserva Python 3.14.
- Pruebas de integración con remotos bare temporales mediante habilitación de transporte file exclusivamente en fixtures. No se contactó GitHub ni se usaron credenciales reales.
- Sintaxis TypeScript de los tres archivos nuevos/modificados verificada mediante transpileModule. No se pudo instalar la combinación exacta de dependencias sin red; compilación, ESLint, Ruff y GCM pendientes de comprobación local.

## Uso

1. Seleccionar un repositorio autorizado, entrar en Remotos y revisar la URL.
2. Ejecutar Fetch y confirmar. Revisar ahead/behind.
3. Para publicar commits, revisar y confirmar Push. Pull solo si el árbol está limpio y hay upstream.
4. Si falla la autenticación, revisar la sesión de Git Credential Manager; no ingresar tokens en la URL.

Validar con `python -m ruff format backend tests main.py`, `python -m ruff check backend tests main.py`, `python -m pytest -q`, `npm run lint` y `npm run build` en frontend antes de operar sobre repositorios reales.
