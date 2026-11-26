# Auditoría documental F00

- Fecha: 26/11/2026.
- Fuente: GitinWorkSpace-F00.zip (contenido real inspeccionado).
- Estado: En revisión; no aprobado.
- Alcance: revisión estática documental, no pruebas de software.

## Inventario

14 archivos Markdown, 179 actividades, 128 RF, 80 RNF, 53 ADR, 12 MC, 12 módulos, 6 servicios, 7 entidades persistentes, 42 operaciones, 18 riesgos, 16 escenarios de seguridad y 16 fixtures. ZIP íntegro y Markdown decodificable en UTF-8. No se verificó el repositorio local, el índice Git ni el remoto.

## Hallazgos

| ID | Prioridad | Hallazgo | Evidencia | Corrección propuesta | Estado |
|---|---|---|---|---|---|
| HAL-001 | P0 | Confianza sin persistencia ni transición definida | modelo_datos.md §6; seguridad.md §9 | Añadir trust_status con CHECK y default pending; fecha de decisión; invalidar confianza al cambiar ubicación o identidad. Definir transición y operaciones permitidas por estado. | Abierto |
| HAL-002 | P0 | Lecturas Git no necesariamente inocuas | seguridad.md §5, §8–9 | Aplicar política de confianza antes de invocar Git en rutas desconocidas. Definir perfil de inspección mínima sin ejecución de auxiliares; desactivar external diff y textconv en consultas permitidas; probar configuración y entorno hostiles. Si no puede garantizarse, bloquear la consulta hasta decisión de confianza. | Abierto |
| HAL-003 | P0 | Conflictos y continuación de merge incompletamente especificados | seguridad.md §11, §16; roadmap.md F06.08; RF-043, RF-064, RF-069 | Definir resolución mediante editor externo, staging de archivos resueltos y finalización controlada del merge, incluso si no hay diff staged respecto de HEAD. Separar cancelación de merge de recuperación de stash; no prometer rollback genérico. | Abierto |
| HAL-004 | P0 | Política de push y pull no cubre todos los efectos de configuración | seguridad.md §5, §13–14; RF-085–098 | Definir argumentos y destinos explícitos, refspec único y prohibición de mirror, follow-tags implícito, refspecs forzados, rebase y autostash. Validar URL efectiva y protocolos admitidos; probar configuración que altere la operación. | Abierto |
| HAL-005 | P0 | Concurrencia y revalidación insuficientemente formalizadas | seguridad.md §10, §15; modelo_datos.md §16 | Definir identidad canónica de worktree y git common dir, exclusión por recurso compartido, huella de estado y confirmación de uso único. Documentar riesgo residual de modificaciones externas entre validación y ejecución. | Abierto |
| HAL-006 | P1 | Clonación anterior a la integración formal de autenticación | roadmap.md F04.08 y F07.05; alcance.md §2.3 | Adelantar soporte mínimo de autenticación y validación de transportes a F03/F04, o limitar expresamente F04 a clonación local/pública y completar autenticación en F07. | Abierto |
| HAL-007 | P1 | README promete funcionalidades reservadas | README.md Funcionalidades previstas; alcance.md §3; roadmap.md §19 | Distinguir V0.1 de futuras versiones: GitHub mediante Git CLI; API y terminal interactiva para V0.2. En V0.1, apertura de terminal externa y panel de operaciones. | Abierto |
| HAL-008 | P1 | Enlace roto y enlace ausente en el índice | docs/README.md; docs/03_diseno/diseño_interfaz.md; docs/06_pruebas/estrategia_pruebas.md | Renombrar diseño_interfaz.md a diseno_interfaz.md; eliminar directorio 03_diseño si está vacío; añadir enlace de estrategia de pruebas. | Abierto |
| HAL-009 | P1 | Preferencias visuales y operativas incompletas | modelo_datos.md §10; diseno_interfaz.md §19, §26 | Catalogar tamaño y posición de ventana, paneles, último repositorio por espacio, vista del catálogo y terminal externa; validar valores y referencias. Delimitar retención automática de operaciones y su aviso. | Abierto |
| HAL-010 | P1 | Normalización y unicidad de espacios no materializadas | modelo_datos.md §5, §6, §13 | Definir normalized_name NOT NULL UNIQUE o política equivalente; precisar tratamiento Unicode, mayúsculas y espacios. Diferenciar ruta normalizada de identidad Git real, junctions y alias. | Abierto |
| HAL-011 | P1 | Catálogo de operaciones sin configuración de identidad Git | RF-117; seguridad.md §5; roadmap.md F09.09 | Añadir operación autorizada específica para consultar/modificar user.name y user.email locales; prohibir claves arbitrarias y ámbitos global/system; definir pruebas. | Abierto |
| HAL-012 | P1 | Decisiones dispersas y pendientes de aprobación | arquitectura.md; modelo_datos.md; seguridad.md; estructura_repositorio.md; estrategia_pruebas.md; diseño_interfaz.md | Consolidar 53 ADR y 12 MC; documentar alternativas, consecuencias y aceptación explícita de las decisiones críticas. | Abierto |
| HAL-013 | P1 | Trazabilidad y criterios de aceptación aún sin materializar | requisitos_funcionales.md §14; requisitos_no_funcionales.md §11; estrategia_pruebas.md §19–20 | Usar matriz inicial adjunta; completar criterios medibles y casos reales por requisito durante la fase responsable. No confundir asignación con validación. | Abierto |
| HAL-014 | P1 | Alcance alpha potencialmente sobredimensionado | alcance.md §2; roadmap.md F02–F09; diseño_interfaz.md §11 | Distinguir mínimo P0 de mejoras P1/P2; decidir si grafo avanzado, vistas múltiples, paneles ajustables y respaldos manuales son obligatorios en la primera alpha. Documentar diferimientos. | Abierto |
| HAL-015 | P1 | Pruebas de Git necesitan aislamiento de configuración y credenciales | estrategia_pruebas.md §8, §17–18, §22 | Aislar HOME/configuración global y de sistema, helpers, variables Git y red en pruebas; usar identidades ficticias y repositorios temporales. Usar python -m dentro del entorno virtual y verificar intérprete. | Abierto |
| HAL-016 | P2 | Árboles de directorios sin bloques de código Markdown | estructura_repositorio.md §2–10; modelo_datos.md §14 | Encerrar árboles y rutas de ejemplo en bloques de código para preservar sangría y legibilidad. | Abierto |
| HAL-017 | P2 | Reglas de exclusión no cubren todos los artefactos previstos | .gitignore; estructura_repositorio.md §14 | Añadir .ruff_cache/, .coverage, htmlcov/, coverage/, build/, archivos temporales de empaquetado y WAL/SHM cuando corresponda; revisar excepciones de fixtures. No ignorar lockfiles. | Abierto |

## Criterio de cierre

- Resolver los P0 en la especificación antes de aprobar F00; validar los controles en F03 y fases responsables antes de operar sobre repositorios reales.
- Resolver P1 o aceptar expresamente su diferimiento, con responsable y fase.
- Corregir o registrar P2.
- Aprobar los ADR/MC aplicables y reconciliar README, alcance, datos, seguridad, pruebas y roadmap.
- Revisar los archivos reales corregidos y ejecutar git diff --cached --check antes del commit.

Las correcciones son propuestas: no se han aplicado sobre los archivos fuente.
