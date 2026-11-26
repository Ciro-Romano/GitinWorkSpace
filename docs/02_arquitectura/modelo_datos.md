
# Modelo de datos

## Identificación

- Proyecto: Gitin WorkSpace.
- Documento: F00.07.
- Versión documental: 1.0.
- Versión objetivo: V0.1.0-alpha.
- Fecha: 26/11/2026.
- Estado: En revisión.

## 1. Objetivo

Definir el modelo de persistencia local de Gitin WorkSpace,
estableciendo entidades, relaciones, restricciones,
reglas de integridad y mecanismos de mantenimiento.

## 2. Motor de persistencia

- Motor: SQLite.
- Arquitectura: base de datos local.
- Nombre propuesto: gitin_workspace.sqlite.
- Codificación: UTF-8.
- Identificadores: claves primarias enteras,
  excepto cuando corresponda utilizar claves naturales.
- Fechas: ISO 8601 en UTC.
- Integridad referencial habilitada.
- Esquema versionado mediante migraciones.

## 3. Principios de persistencia

La base de datos almacenará exclusivamente información
propia de Gitin WorkSpace.

Git será la fuente de verdad respecto de:

- Commits.
- Ramas.
- Tags.
- Stash.
- Archivos modificados.
- Staging area.
- Referencias remotas.
- Configuración Git.
- Estado del directorio de trabajo.

La aplicación no duplicará permanentemente estos datos.

## 4. Catálogo de entidades persistentes

| Código | Entidad | Tabla |
|---|---|---|
| DAT-001 | Espacios de trabajo | workspaces |
| DAT-002 | Repositorios registrados | repositories |
| DAT-003 | Asociaciones | workspace_repositories |
| DAT-004 | Registro de operaciones | operations |
| DAT-005 | Metadatos de repositorios | repository_metadata |
| DAT-006 | Preferencias | preferences |
| DAT-007 | Migraciones | schema_migrations |

## 5. DAT-001 — workspaces

Almacena los espacios de trabajo definidos por el usuario.

| Campo | Tipo | Restricción |
|---|---|---|
| id | INTEGER | PK |
| name | TEXT | NOT NULL |
| description | TEXT | Opcional |
| color | TEXT | Opcional |
| icon | TEXT | Opcional |
| sort_order | INTEGER | NOT NULL |
| created_at | TEXT | NOT NULL |
| updated_at | TEXT | NOT NULL |

Reglas:

- Los nombres no podrán estar vacíos.
- Los nombres deberán ser únicos según la política de normalización.
- El orden deberá poder modificarse.
- Eliminar un espacio no eliminará archivos físicos.
- Se dispondrá de un espacio de trabajo predeterminado.


## 6. DAT-002 — repositories

Almacena el catálogo de repositorios registrados.

| Campo | Tipo | Restricción |
|---|---|---|
| id | INTEGER | PK |
| name | TEXT | NOT NULL |
| path | TEXT | NOT NULL |
| normalized_path | TEXT | UNIQUE, NOT NULL |
| description | TEXT | Opcional |
| trust_status | TEXT | NOT NULL, DEFAULT 'pending' |
| trust_decided_at | TEXT | Opcional |
| trust_identity | TEXT | Opcional |
| created_at | TEXT | NOT NULL |
| updated_at | TEXT | NOT NULL |

### Estados de confianza

| Estado | Descripción |
|---|---|
| pending | Pendiente de autorización. |
| trusted | Repositorio autorizado por el usuario. |
| restricted | Repositorio con operaciones restringidas. |

### Reglas de integridad

- Las rutas deberán ser absolutas.
- Se normalizarán las rutas según el sistema operativo.
- Se evitarán registros duplicados del mismo repositorio.
- Se conservará la ruta original para su visualización.
- Se permitirá actualizar la ubicación del repositorio.
- Quitar un registro no eliminará archivos físicos.
- Un repositorio podrá pertenecer a varios espacios.
- trust_status utilizará una restricción CHECK que
  admita únicamente pending, trusted y restricted.
- Los nuevos repositorios tendrán estado pending.
- trust_decided_at registrará la última decisión
  explícita de confianza en formato UTC.
- trust_identity identificará los recursos del
  repositorio asociados a la autorización.
- Un repositorio trusted deberá contar con una
  identidad verificada y una fecha de autorización.
- Los repositorios existentes sin autorización
  registrada tendrán estado pending.

### Invalidación de confianza

La confianza deberá invalidarse cuando:

- Se modifique la ubicación registrada.
- Cambie la identidad del repositorio.
- Se detecte una sustitución del directorio Git.
- No pueda verificarse la identidad autorizada.

El repositorio volverá al estado pending y deberá
ser evaluado nuevamente.

La identidad no deberá depender exclusivamente
de la ruta textual del repositorio.

La estrategia de identificación de recursos Git
será completada durante la corrección HAL-005.

La rama activa y el estado actual del repositorio
se consultarán directamente mediante Git cuando
la política de confianza permita la operación.


## 7. DAT-003 — workspace_repositories

Representa la relación entre espacios de trabajo
y repositorios registrados.

| Campo | Tipo | Restricción |
|---|---|---|
| workspace_id | INTEGER | PK, FK |
| repository_id | INTEGER | PK, FK |
| is_favorite | INTEGER | NOT NULL, DEFAULT 0 |
| sort_order | INTEGER | NOT NULL |
| created_at | TEXT | NOT NULL |

Reglas:

- Relación muchos a muchos.
- Clave primaria compuesta.
- No se permitirán asociaciones duplicadas.
- Los favoritos serán específicos de cada espacio.
- Eliminar una asociación no eliminará el repositorio.
- Eliminar un espacio eliminará sus asociaciones.
- Eliminar un registro de repositorio eliminará sus asociaciones.
- is_favorite únicamente admitirá valores 0 y 1.

## 8. DAT-004 — operations

Almacena el historial de operaciones realizadas
por Gitin WorkSpace.

| Campo | Tipo | Restricción |
|---|---|---|
| id | INTEGER | PK |
| repository_id | INTEGER | FK, admite NULL |
| repository_name | TEXT | Opcional |
| operation_type | TEXT | NOT NULL |
| command | TEXT | Opcional |
| status | TEXT | NOT NULL |
| exit_code | INTEGER | Opcional |
| message | TEXT | Opcional |
| started_at | TEXT | NOT NULL |
| finished_at | TEXT | Opcional |
| duration_ms | INTEGER | Opcional |

Estados admitidos:

- pending
- running
- succeeded
- failed
- cancelled
- rejected
- interrupted
- indeterminate

Reglas:

- No almacenar credenciales.
- No registrar variables sensibles.
- Sanitizar comandos y mensajes antes de persistirlos.
- Limitar el tamaño de los mensajes registrados.
- Conservar el historial aunque se quite un repositorio.
- Permitir eliminar el historial mediante una acción explícita.
- Las operaciones interrumpidas deberán revisarse al iniciar
  nuevamente la aplicación.

## 9. DAT-005 — repository_metadata

Almacena información auxiliar de los repositorios.

| Campo | Tipo | Restricción |
|---|---|---|
| repository_id | INTEGER | PK, FK |
| last_fetch_at | TEXT | Opcional |
| last_pull_at | TEXT | Opcional |
| last_push_at | TEXT | Opcional |
| last_accessed_at | TEXT | Opcional |
| last_scan_at | TEXT | Opcional |

Reglas:

- Cada repositorio tendrá como máximo un registro.
- Las fechas de sincronización se actualizarán únicamente
  cuando exista una operación exitosa confirmada.
- Los metadatos no reemplazarán las consultas Git.
- No se interpretará last_fetch_at como garantía de que
  las referencias remotas continúan actualizadas.


### 9.1. Política de autorización

| Acción | pending | trusted | restricted |
|---|---|---|---|
| Consultar datos del catálogo | Sí | Sí | Sí |
| Editar metadatos internos | Sí | Sí | Sí |
| Inspección pasiva del sistema de archivos | Sí | Sí | Sí |
| Ejecutar consultas Git | No | Sí | No |
| Ejecutar modificaciones Git | No | Sí | No |
| Sincronizar con remotos | No | Sí | No |
| Quitar del catálogo | Sí | Sí | Sí |
| Modificar estado de confianza | Sí | Sí | Sí |

Toda operación Git sobre repositorios trusted
continuará sujeta al catálogo de operaciones
autorizadas y a las validaciones de seguridad.

### 9.2. Transiciones de confianza

| Estado inicial | Estado final | Condición |
|---|---|---|
| pending | trusted | Autorización explícita. |
| pending | restricted | Rechazo explícito. |
| trusted | restricted | Revocación de autorización. |
| trusted | pending | Invalidación de identidad. |
| restricted | trusted | Nueva autorización explícita. |
| restricted | pending | Solicitud de reevaluación. |

### 9.3. Reglas de autorización

- La autorización será específica de cada repositorio.
- No se heredará la confianza del espacio de trabajo.
- No se autorizarán repositorios automáticamente.
- La confianza se conservará entre sesiones.
- El usuario podrá revocarla en cualquier momento.
- La identidad deberá verificarse antes de ejecutar Git.
- Una autorización no habilitará operaciones SEG-N4.
- La aplicación informará los riesgos de autorizar
  repositorios de origen desconocido.
- No se modificará automáticamente safe.directory.
- Toda decisión de confianza deberá registrarse.
- Revocar la confianza no revertirá operaciones
  previamente ejecutadas.

La inspección de repositorios no autorizados deberá
limitarse inicialmente a operaciones pasivas que
no invoquen Git ni ejecutables externos.


## 10. DAT-006 — preferences

Almacena las preferencias locales de la aplicación.

| Campo | Tipo | Restricción |
|---|---|---|
| key | TEXT | PK |
| value | TEXT | NOT NULL |
| updated_at | TEXT | NOT NULL |

Preferencias iniciales propuestas:

| Clave | Valor predeterminado |
|---|---|
| interface.theme | system |
| interface.language | es |
| interface.sidebar_compact | false |
| interface.density | normal |
| workspace.active_id | null |
| repository.default_path | null |
| git.executable_path | null |
| editor.executable_path | null |
| dashboard.refresh_interval | 0 |
| operations.retention_days | 90 |

Los valores utilizarán una representación JSON válida.

Reglas:

- Validar el tipo y rango de cada preferencia.
- Centralizar los valores predeterminados.
- Permitir restaurar la configuración inicial.
- No almacenar contraseñas ni tokens.
- Validar las referencias a espacios de trabajo existentes.
- No activar tareas de red periódicas sin autorización.

## 11. DAT-007 — schema_migrations

Registra las migraciones aplicadas.

| Campo | Tipo | Restricción |
|---|---|---|
| version | INTEGER | PK |
| description | TEXT | NOT NULL |
| applied_at | TEXT | NOT NULL |

Reglas:

- Las migraciones serán incrementales.
- Cada migración tendrá un identificador único.
- Se registrarán únicamente migraciones exitosas.
- Las modificaciones se ejecutarán mediante transacciones
  siempre que sean técnicamente compatibles.
- Se verificará la integridad después de cada migración.
- No se abrirán esquemas de versiones posteriores
  incompatibles con la aplicación instalada.

## 12. Relaciones

| Origen | Destino | Cardinalidad |
|---|---|---|
| workspaces | workspace_repositories | 1:N |
| repositories | workspace_repositories | 1:N |
| repositories | operations | 1:N opcional |
| repositories | repository_metadata | 1:0..1 |

Políticas de eliminación:

| Relación | Política |
|---|---|
| workspace - asociaciones | CASCADE |
| repository - asociaciones | CASCADE |
| repository - metadata | CASCADE |
| repository - operations | SET NULL |

Las operaciones de eliminación afectarán exclusivamente
los registros internos de Gitin WorkSpace.

## 13. Índices

Se evaluará la incorporación de índices sobre:

- Nombre normalizado de espacios de trabajo.
- Ruta normalizada de repositorios.
- Asociaciones por repository_id.
- Orden de repositorios por espacio de trabajo.
- Operaciones por repository_id.
- Operaciones por fecha.
- Operaciones por estado.
- Operaciones por tipo.

No se crearán índices redundantes respecto de
las claves primarias y restricciones UNIQUE.

## 14. Ubicación de datos

Ubicación propuesta en Windows:

%LOCALAPPDATA%\GitinWorkSpace\

Estructura:

GitinWorkSpace/
    data/
        gitin_workspace.sqlite
    backups/
    logs/
    cache/

Reglas:

- Los datos estarán separados del código fuente.
- No se almacenará la base de datos dentro de
  los repositorios administrados.
- Las actualizaciones conservarán los datos del usuario.
- Los archivos operativos no serán registrados en Git.

## 15. Configuración SQLite

Configuraciones propuestas:

- foreign_keys = ON.
- journal_mode = WAL.
- busy_timeout = 5000.

Las claves foráneas deberán habilitarse en cada conexión.

Se verificará la compatibilidad de la configuración
con el gestor de procesos y la estrategia de respaldo.

## 16. Transacciones y concurrencia

- Utilizar transacciones para operaciones relacionadas.
- Evitar escrituras concurrentes incompatibles.
- Mantener transacciones de corta duración.
- Gestionar correctamente los errores de bloqueo.
- No mantener transacciones abiertas mientras se ejecutan
  operaciones Git prolongadas.
- Cerrar las conexiones correctamente.
- Utilizar consultas parametrizadas.

## 17. Respaldo y recuperación

- Generar respaldos antes de migraciones estructurales.
- Permitir respaldos manuales.
- Utilizar mecanismos de respaldo consistentes de SQLite.
- Verificar la integridad de los respaldos.
- Documentar procedimientos de recuperación.
- No restaurar respaldos automáticamente sin autorización.

Los respaldos incluirán únicamente datos de Gitin WorkSpace.

No constituirán respaldos de los repositorios Git.

## 18. Entidades de dominio no persistentes

Las siguientes entidades serán obtenidas dinámicamente
mediante consultas Git:

| Código | Entidad |
|---|---|
| ENT-001 | GitStatus |
| ENT-002 | GitFileChange |
| ENT-003 | GitDiff |
| ENT-004 | GitCommit |
| ENT-005 | GitBranch |
| ENT-006 | GitTag |
| ENT-007 | GitStash |
| ENT-008 | GitRemote |
| ENT-009 | GitConflict |
| ENT-010 | GitRepositoryState |

Estas entidades podrán mantenerse temporalmente en memoria,
pero no constituirán registros permanentes de SQLite.

## 19. Decisiones de persistencia

| Código | Decisión propuesta |
|---|---|
| ADR-016 | Almacenar únicamente datos propios de la aplicación. |
| ADR-017 | Relación muchos a muchos entre espacios y repositorios. |
| ADR-018 | Utilizar LOCALAPPDATA para la persistencia. |
| ADR-019 | Utilizar fechas ISO 8601 en UTC. |
| ADR-020 | Preservar el historial al quitar repositorios. |
| ADR-021 | Utilizar SQLite en modo WAL. |
| ADR-022 | Almacenar preferencias mediante claves y valores JSON. |
| ADR-023 | Respaldar la base antes de migraciones estructurales. |

## 20. Control de cambios

El modelo de datos constituye una propuesta inicial.

La implementación del esquema SQL, las migraciones,
los repositorios de persistencia y las pruebas
correspondientes se realizará durante las fases
de desarrollo.

Toda modificación estructural deberá documentarse
y mantener trazabilidad con las decisiones
arquitectónicas del proyecto.
