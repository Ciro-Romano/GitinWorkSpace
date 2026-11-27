# F10 — Auditoría de seguridad inicial

Estado: revisión parcial y endurecimiento inicial. No constituye una certificación de seguridad ni una autorización de distribución comercial.

## Alcance y base

Código acumulado de GitinWorkSpace hasta F10 Rendimiento, reconstruido a partir de las entregas anteriores. Se revisaron los puntos de entrada del puente, el catálogo y confianza, ejecución Git local y remota, configuración, rutas, herramientas externas, SQLite y tratamiento de texto en frontend. Referencia normativa interna: `docs/02_arquitectura/seguridad.md`.

## Hallazgos y acciones

| ID | Prioridad | Hallazgo | Estado |
|---|---|---|---|
| SEG-F10-01 | P1 | Primera consulta de configuración ejecutada con contexto del repositorio antes de completar la validación. | Corregido: consulta `config --file --no-includes` en directorio temporal con Git dir neutral y entorno aislado. |
| SEG-F10-02 | P1 | Validación de identidad no comprobaba varios metadatos críticos ni enlaces físicos o redirecciones. | Mitigado: comprobación de archivos y directorios concretos, rechazo de alternates, grafts, config.worktree y estructuras externas. Revocación de confianza ante metadatos inválidos. |
| SEG-F10-03 | P1 | Las referencias de reemplazo podían modificar la interpretación de objetos fuera de la consulta de historial. | Corregido: `GIT_NO_REPLACE_OBJECTS=1` en ejecución local, sincronización y clonación. |
| SEG-F10-04 | P1 | El ejecutable detectado por PATH podía pertenecer al repositorio seleccionado. | Mitigado: rechazo de ese ejecutable en consultas autorizadas; sigue pendiente validar origen de Git y cadena de confianza en Windows. |
| SEG-F10-05 | P2 | Mantenimiento automático posible en escrituras locales. | Mitigado: desactivación de `gc.auto` y `maintenance.auto` en perfil local. |

## Controles existentes observados

- Registro pasivo y autorización explícita; identificación de raíz y directorio Git; bloqueo local por repositorio.
- Comandos con argumentos separados y `shell=False`, entorno restringido, tiempos límite y protocolos de red acotados.
- Confirmaciones con huella del estado para acciones sensibles; Push no forzado y Merge/Pull fast-forward.
- Consultas SQL parametrizadas en los servicios revisados; historial visual sin salida Git cruda.

## Riesgos y trabajos pendientes antes de publicar

1. P1: Verificar en Windows la selección del ejecutable Git, búsqueda de DLL y helpers, Credential Manager y autenticación HTTPS real. Evaluar directorio de ejecución neutral y control de integridad del ejecutable.
2. P1: Revisión de carreras TOCTOU frente a modificaciones por procesos externos, alias de referencias, enlaces en subdirectorios de metadatos y rutas de trabajo. Los controles actuales no constituyen aislamiento del sistema operativo. Validar trabajo en paralelo entre instancias.
3. P1: Revisar navegación y origen de contenido en pywebview, exposición del puente, política CSP compatible y entradas malformadas. Realizar pruebas específicas de contenido hostil.
4. P1: Auditar dependencias directas y transitivas, versiones de Git/WebView2, avisos de seguridad y licencias. No se ejecutó un escáner de vulnerabilidades ni se verificaron CVE actuales en esta entrega.
5. P2: Los archivos temporales de salida se limitan al leer, no durante la escritura del proceso. Evaluar límites efectivos de disco, cancelación y terminación del árbol de procesos.
6. P2: Revisar recuperación de operaciones interrumpidas, permisos de la base SQLite, backups y sanitización de todos los mensajes. Comprobar integridad y firma del instalador.

## Pruebas

- 147 pruebas backend aprobadas (8 casos nuevos; fixtures de herramientas externas ajustadas para simular un repositorio convencional completo). Linux, Git 2.47.3, Python 3.13.5; se adaptó únicamente la sintaxis de excepciones de Python 3.14 en una copia temporal de pruebas.
- 22 pruebas frontend aprobadas con Node 22.16.0. Sin cambios en frontend.
- Se verificaron configuración externa, metadatos alternativos, enlace físico de config, índice redirigido, ejecutable ubicado dentro del repositorio y objetos de reemplazo.
- Pendientes: Ruff (no instalado en el entorno de revisión), ESLint, build completo, pruebas de Windows y auditoría integral de dependencias.

## Compatibilidad

Sin migraciones ni dependencias adicionales. El perfil conservador puede rechazar repositorios con metadatos redirigidos o configuraciones avanzadas legítimas; no elimina ni repara automáticamente sus archivos. El control se aplica a los metadatos enumerados en el código, no a todos los archivos del repositorio.
