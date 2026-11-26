
# Seguridad y operaciones Git

## Identificación

- Proyecto: Gitin WorkSpace.
- Documento: F00.09.
- Versión documental: 1.0.
- Versión objetivo: V0.1.0-alpha.
- Fecha: 26/11/2026.
- Estado: En revisión.

## 1. Objetivo

Establecer las políticas de seguridad, validación,
ejecución y supervisión de las operaciones realizadas
por Gitin WorkSpace.

La aplicación deberá preservar la integridad de los
repositorios y minimizar el riesgo de pérdida de
información, ejecución no autorizada y exposición
de credenciales.

## 2. Principios de seguridad

- Seguridad por diseño.
- Principio de mínimo privilegio.
- Validación obligatoria en el backend.
- Ejecución controlada de comandos.
- Protección de información sensible.
- Prevención de operaciones destructivas accidentales.
- Trazabilidad de las operaciones.
- Aislamiento operativo entre repositorios.
- Confirmación explícita de acciones sensibles.
- Verificación del resultado real de cada operación.

## 3. Modelo de seguridad

Gitin WorkSpace será inicialmente una aplicación
local de uso individual.

No se incorporará en V0.1:

- Sistema de autenticación propio.
- Administración de usuarios.
- Roles y permisos RBAC.
- Servidor de autenticación externo.
- Almacenamiento propio de credenciales Git.

La aplicación operará con los permisos del usuario
del sistema operativo.

La ausencia de autenticación propia no elimina
la necesidad de controles internos de seguridad.

## 4. Clasificación de operaciones

| Código | Nivel | Descripción |
|---|---|---|
| SEG-N0 | Lectura | Consulta de información. |
| SEG-N1 | Controlado | Modificación ordinaria. |
| SEG-N2 | Sensible | Operación con impacto relevante. |
| SEG-N3 | Destructivo | Riesgo de pérdida de información. |
| SEG-N4 | Restringido | Operación no habilitada en V0.1. |

La clasificación dependerá del comando, sus argumentos,
el contexto y el estado actual del repositorio.

## 5. Catálogo de operaciones autorizadas

| Código | Operación | Nivel |
|---|---|---|
| OPG-001 | git status | N0 |
| OPG-002 | git log | N0 |
| OPG-003 | git diff | N0 |
| OPG-004 | git show | N0 |
| OPG-005 | git branch --list | N0 |
| OPG-006 | git tag --list | N0 |
| OPG-007 | git remote -v | N0 |
| OPG-008 | git stash list | N0 |
| OPG-009 | git rev-parse | N0 |
| OPG-010 | git for-each-ref | N0 |
| OPG-011 | git add | N1 |
| OPG-012 | git restore --staged | N1 |
| OPG-013 | git commit | N1 |
| OPG-014 | git branch (creación) | N1 |
| OPG-015 | git tag (creación) | N1 |
| OPG-016 | git init | N1 |
| OPG-017 | git fetch | N2 |
| OPG-018 | git pull | N2 |
| OPG-019 | git push | N2 |
| OPG-020 | git switch | N2 |
| OPG-021 | git merge | N2 |
| OPG-022 | git stash push | N2 |
| OPG-023 | git stash apply | N2 |
| OPG-024 | git stash pop | N2 |
| OPG-025 | git clone | N2 |
| OPG-026 | git remote add | N2 |
| OPG-027 | git remote set-url | N2 |
| OPG-028 | git branch -m | N2 |
| OPG-029 | git branch -d | N3 |
| OPG-030 | git tag -d | N3 |
| OPG-031 | git stash drop | N3 |
| OPG-032 | git restore (working tree) | N3 |
| OPG-033 | git remote remove | N3 |
| OPG-034 | git merge --abort | N3 |
| OPG-035 | git push --force | N4 |
| OPG-036 | git push --force-with-lease | N4 |
| OPG-037 | git reset --hard | N4 |
| OPG-038 | git clean | N4 |
| OPG-039 | git branch -D | N4 |
| OPG-040 | git rebase | N4 |
| OPG-041 | git commit --amend | N4 |
| OPG-042 | git stash clear | N4 |

El catálogo representa operaciones funcionales,
no comandos completos listos para ejecutar.

Cada operación tendrá un esquema explícito de
argumentos, restricciones y condiciones previas.

No se autorizarán variantes arbitrarias de los
comandos incluidos en el catálogo.

## 6. Motor de ejecución Git

Todas las operaciones Git deberán ejecutarse
mediante SRV-001.

El motor deberá:

- Utilizar un ejecutable Git validado.
- Construir argumentos estructurados.
- Evitar la concatenación de comandos.
- Ejecutar procesos sin interpretación por shell.
- Definir explícitamente el directorio de trabajo.
- Capturar stdout y stderr.
- Registrar códigos de salida.
- Gestionar tiempos máximos de ejecución.
- Controlar cancelaciones.
- Interpretar errores.
- Verificar el estado posterior a la ejecución.

El frontend no podrá ejecutar directamente comandos
del sistema operativo.

No se expondrá una función genérica execute_command.

## 7. Validación de parámetros

Se deberán validar:

- Identificadores de repositorios.
- Rutas absolutas.
- Nombres de ramas.
- Nombres de etiquetas.
- Referencias Git.
- Identificadores de commits.
- Mensajes de commit.
- Nombres de remotos.
- URL de repositorios.
- Rutas de archivos seleccionados.
- Argumentos específicos de cada operación.

Las referencias deberán validarse mediante mecanismos
compatibles con Git.

Se deberán prevenir:

- Inyección de comandos.
- Inyección de argumentos.
- Interpretación de nombres como opciones.
- Manipulación de rutas.
- Referencias ambiguas.
- Acceso a repositorios distintos del autorizado.

## 8. Validación de repositorios

Antes de ejecutar una operación se deberá verificar:

- Existencia de la ubicación.
- Accesibilidad.
- Correspondencia con el repositorio registrado.
- Directorio raíz real del repositorio.
- Disponibilidad de Git.
- Estado de confianza del repositorio.
- Estado operativo actual.
- Existencia de operaciones incompatibles.

La existencia de una carpeta .git no constituirá
por sí sola una validación suficiente.

No se modificarán automáticamente las excepciones
de seguridad safe.directory de Git.

## 9. Confianza de repositorios

Los repositorios externos o desconocidos podrán
contener configuraciones capaces de ejecutar
programas externos.

Se deberán contemplar:

- Git hooks.
- Filtros de contenido.
- External diff.
- Textconv.
- Credential helpers.
- Configuraciones locales.
- Protocolos de transporte.
- Ejecutables externos.
- Configuración SSH.
- Mecanismos de firma de commits.

Se propone distinguir los siguientes estados:

| Estado | Descripción |
|---|---|
| pending | Repositorio pendiente de evaluación. |
| trusted | Repositorio autorizado por el usuario. |
| restricted | Repositorio con operaciones restringidas. |

Los repositorios no confiables no podrán ejecutar
operaciones Git potencialmente peligrosas.

La declaración de confianza no constituirá una
garantía absoluta de seguridad.

La aplicación no deberá desactivar globalmente
las protecciones nativas de Git.


### 9.4. Seguridad de operaciones de lectura

Las operaciones clasificadas como SEG-N0 no deberán
considerarse automáticamente seguras.

Git puede utilizar configuraciones, atributos y
programas externos durante consultas aparentemente
pasivas.

Las operaciones de lectura deberán ejecutarse
mediante un perfil de seguridad específico.

#### Controles obligatorios

- Verificar previamente la confianza del repositorio.
- Utilizar exclusivamente el ejecutable Git validado.
- Deshabilitar paginadores externos.
- Deshabilitar external diff.
- Deshabilitar textconv.
- Deshabilitar FSMonitor.
- Deshabilitar verificaciones externas de firmas.
- Evitar escrituras opcionales sobre el índice.
- Impedir solicitudes interactivas de autenticación.
- Controlar las variables de entorno heredadas.
- Validar la configuración efectiva de Git.
- Limitar el tiempo de ejecución.
- Limitar el volumen de salida.
- Evitar conexiones remotas implícitas.

#### Configuración y filtros externos

Se deberán contemplar los riesgos asociados a:

- Filtros clean, smudge y process.
- Atributos definidos en .gitattributes.
- Configuraciones incluidas mediante include e includeIf.
- Configuraciones locales, globales y del sistema.
- Repositorios parcialmente clonados.
- Submódulos.
- Directorios Git compartidos.
- Programas externos configurados por el usuario.

Deshabilitar external diff y textconv no será
suficiente para controlar todos los filtros externos.

Las consultas que puedan activar filtros externos
deberán bloquearse cuando no exista una política
específica que permita ejecutarlos de forma controlada.

Si no puede garantizarse el cumplimiento del perfil
de lectura, la operación deberá rechazarse.

### 9.5. Perfil de ejecución SEG-N0

El motor Git deberá construir los comandos de lectura
utilizando opciones compatibles con cada operación.

| Control | Mecanismo de referencia |
|---|---|
| Paginadores | --no-pager |
| Escrituras opcionales | --no-optional-locks |
| FSMonitor | -c core.fsmonitor=false |
| External diff | --no-ext-diff |
| Textconv | --no-textconv |
| Firmas en historial | --no-show-signature |
| Autenticación interactiva | GIT_TERMINAL_PROMPT=0 |

Las opciones deberán aplicarse únicamente a los
comandos que las admitan.

La desactivación de solicitudes de terminal no
garantizará por sí sola el bloqueo de otros
mecanismos de autenticación interactiva.

La compatibilidad de cada mecanismo deberá
verificarse durante F01 y F03.

Las configuraciones temporales no deberán modificar
permanentemente la configuración Git del usuario.

### 9.6. Control del entorno de ejecución

El backend deberá construir un entorno controlado
para los procesos Git.

Se deberá impedir la utilización no autorizada de
variables capaces de modificar:

- Directorio Git.
- Directorio de trabajo.
- Índice Git.
- Configuración efectiva.
- Ubicación de objetos.
- Ejecutables auxiliares.
- Paginadores.
- Programas de diferencias.
- Mecanismos de autenticación.

Las variables necesarias deberán incorporarse
mediante una política explícita.

No se heredará indiscriminadamente el entorno
del proceso principal.

### 9.7. Restricciones adicionales

Las operaciones de lectura no deberán:

- Modificar archivos del directorio de trabajo.
- Modificar referencias Git.
- Alterar el contenido preparado para commit.
- Ejecutar programas externos no autorizados.
- Realizar conexiones remotas implícitas.
- Modificar configuraciones Git permanentes.
- Exponer credenciales.
- Acceder a repositorios no autorizados.

Cuando una consulta no pueda completarse debido
a estas restricciones, la interfaz deberá informar
que el estado del repositorio es desconocido.

No se presentarán resultados incompletos como
información verificada.

El perfil SEG-N0 constituye una medida de reducción
de riesgos y no un mecanismo de aislamiento
absoluto del proceso.


## 10. Operaciones destructivas

Las operaciones SEG-N3 requerirán confirmación
explícita antes de su ejecución.

La confirmación deberá informar:

- Repositorio afectado.
- Rama activa.
- Operación solicitada.
- Archivos o referencias afectados.
- Consecuencias.
- Posibilidad de pérdida de información.

La autorización deberá corresponder a una operación
específica y no podrá reutilizarse indefinidamente.

El backend verificará nuevamente las condiciones
antes de ejecutar la acción confirmada.

Si el estado del repositorio cambia después de la
confirmación, se solicitará una nueva autorización.

Las operaciones SEG-N4 permanecerán bloqueadas
desde la interfaz y el Bridge durante V0.1.

## 11. Política de commits

Antes de crear un commit se deberá verificar:

- Existencia de cambios preparados.
- Mensaje válido.
- Identidad Git configurada.
- Ausencia de conflictos sin resolver.
- Estado operativo compatible.

No se incorporarán automáticamente archivos
no seleccionados por el usuario.

No se modificarán commits existentes.

No se desactivarán automáticamente las validaciones
o hooks legítimos de repositorios confiables.

Los errores de commit deberán conservarse
como resultados operativos verificables.

## 12. Política de ramas

Antes de cambiar de rama se deberá verificar:

- Existencia de la rama.
- Estado del directorio de trabajo.
- Cambios staged y unstaged.
- Archivos no registrados relevantes.
- Operaciones Git pendientes.
- Posibles incompatibilidades.

No se descartarán cambios automáticamente.

La eliminación de ramas utilizará mecanismos
no forzados.

Las ramas no integradas deberán permanecer
protegidas frente a eliminaciones accidentales.

No se permitirá eliminar la rama activa.

## 13. Política de sincronización

### Fetch

- Identificar el remoto seleccionado.
- Registrar el resultado.
- Actualizar referencias conocidas.
- Actualizar indicadores de sincronización.

### Pull

- Verificar la rama activa y su upstream.
- Verificar el estado del repositorio.
- Utilizar inicialmente una política fast-forward only.
- Informar divergencias sin resolverlas automáticamente.
- No ejecutar rebase ni autostash implícitamente.

### Push

- Identificar el remoto y la rama de destino.
- Verificar las referencias seleccionadas.
- Informar rechazos del servidor remoto.
- Bloquear variantes forzadas.
- No publicar ramas o etiquetas adicionales
  sin autorización.

Las operaciones remotas deberán mostrar claramente
el destino antes de su ejecución.

## 14. Gestión de credenciales

Gitin WorkSpace delegará la autenticación remota
en los mecanismos compatibles con Git.

Se contemplarán:

- Git Credential Manager.
- Credential helpers autorizados.
- Autenticación SSH.
- Agentes SSH.
- Autenticación HTTPS.

No se almacenarán en SQLite:

- Contraseñas.
- Personal Access Tokens.
- Claves privadas.
- Cookies de autenticación.
- Credenciales de servicios externos.

No se habilitará el almacenamiento de credenciales
en texto plano.

Las solicitudes de autenticación deberán utilizar
mecanismos controlados y compatibles con la
aplicación de escritorio.

Las URL que contengan credenciales no deberán
persistirse ni mostrarse sin sanitización.

## 15. Gestión de concurrencia

Se implementará un mecanismo centralizado de
coordinación de operaciones por repositorio.

Reglas:

- Una operación de escritura incompatible a la vez.
- Bloqueo de acciones incompatibles en la interfaz.
- Validación adicional en el backend.
- Liberación segura de bloqueos internos.
- Independencia entre repositorios.
- Detección de recursos Git compartidos.
- Detección de modificaciones externas.

Las operaciones sobre distintos repositorios podrán
ejecutarse simultáneamente cuando resulte seguro.

Las lecturas no deberán presentar información
inconsistente durante modificaciones relevantes.

Los bloqueos internos no impedirán necesariamente
operaciones ejecutadas mediante herramientas externas.

La aplicación no eliminará archivos de bloqueo
de Git automáticamente.

## 16. Gestión de conflictos

Se deberá detectar:

- Conflictos de merge.
- Conflictos durante stash apply.
- Conflictos durante stash pop.
- Operaciones incompletas.
- Estados detached HEAD.
- Operaciones externas en curso.

Ante un conflicto:

1. Interrumpir el flujo normal.
2. Identificar el estado real.
3. Informar los archivos afectados.
4. Restringir acciones incompatibles.
5. Presentar alternativas autorizadas.
6. Permitir continuar o cancelar cuando corresponda.
7. Actualizar el estado después de la resolución.

No se resolverán conflictos automáticamente
mediante sobrescritura de archivos.

## 17. Cancelación de operaciones

La cancelación deberá considerar el estado
del proceso y sus posibles consecuencias.

Estados posibles:

- cancelled
- interrupted
- indeterminate

Cancelar un proceso no garantiza que sus efectos
sobre el repositorio o servidor remoto hayan sido
revertidos.

Después de una interrupción se deberá verificar
el estado real del repositorio.

No se ejecutarán mecanismos de recuperación
destructivos automáticamente.

## 18. Seguridad del Bridge

El Bridge deberá:

- Exponer métodos explícitos.
- Validar tipos y estructuras.
- Rechazar parámetros desconocidos.
- Restringir operaciones no autorizadas.
- Evitar la exposición de excepciones sensibles.
- Normalizar las respuestas.
- Mantener separados los métodos internos y públicos.
- Impedir la ejecución arbitraria de código.

Las validaciones realizadas por el frontend
no reemplazarán las validaciones del backend.

No se expondrán conexiones directas a SQLite
ni mecanismos genéricos de acceso al sistema de archivos.

## 19. Seguridad del WebView

La aplicación deberá:

- Cargar recursos frontend locales.
- Restringir la navegación hacia páginas externas.
- Abrir enlaces externos en el navegador del sistema.
- Evitar la ejecución de JavaScript no autorizado.
- Tratar el contenido de repositorios como datos.
- Escapar contenido antes de renderizarlo.
- Aplicar una política de seguridad de contenido
  compatible con la arquitectura seleccionada.
- Evitar la exposición innecesaria del Bridge.

Los mensajes de commit, nombres de archivos y diferencias
de código no deberán interpretarse como HTML ejecutable.

Las herramientas de depuración deberán permanecer
deshabilitadas en las distribuciones de producción.

## 20. Registro de operaciones

Cada operación deberá registrar, cuando corresponda:

- Identificador de operación.
- Repositorio asociado.
- Tipo de operación.
- Comando sanitizado.
- Fecha y hora de inicio.
- Fecha y hora de finalización.
- Duración.
- Código de salida.
- Estado final.
- Mensaje de resultado.

Estados admitidos:

- pending
- running
- succeeded
- failed
- cancelled
- rejected
- interrupted
- indeterminate

No deberán registrarse secretos ni información
sensible innecesaria.

El registro será de carácter operativo local.
No constituirá una auditoría inmutable.

## 21. Protección de datos locales

- Utilizar consultas SQL parametrizadas.
- Separar datos de aplicación y repositorios.
- Aplicar integridad referencial.
- Mantener respaldos consistentes.
- Proteger archivos mediante permisos del sistema.
- Limitar el almacenamiento de información sensible.
- Gestionar la retención del historial.
- Evitar registros ilimitados de stdout y stderr.

La base SQLite no se considerará cifrada por defecto.

## 22. Catálogo de riesgos

| Código | Riesgo | Severidad |
|---|---|---|
| RSK-001 | Inyección de comandos. | Crítica |
| RSK-002 | Inyección de argumentos. | Crítica |
| RSK-003 | Pérdida accidental de cambios. | Crítica |
| RSK-004 | Exposición de credenciales. | Crítica |
| RSK-005 | Ejecución sobre otro repositorio. | Alta |
| RSK-006 | Operaciones concurrentes incompatibles. | Alta |
| RSK-007 | Interrupción de procesos Git. | Alta |
| RSK-008 | Ejecución de hooks no confiables. | Crítica |
| RSK-009 | Configuración Git maliciosa. | Crítica |
| RSK-010 | Inyección de contenido en el WebView. | Crítica |
| RSK-011 | Exposición de métodos internos del Bridge. | Crítica |
| RSK-012 | Corrupción de la persistencia local. | Alta |
| RSK-013 | Manipulación de rutas. | Alta |
| RSK-014 | Uso de ejecutables Git no confiables. | Crítica |
| RSK-015 | Información de sincronización desactualizada. | Media |
| RSK-016 | Crecimiento excesivo del historial. | Media |
| RSK-017 | Dependencias vulnerables. | Alta |
| RSK-018 | Modificaciones externas durante operaciones. | Alta |

## 23. Validaciones de seguridad

| Código | Validación |
|---|---|
| VAL-001 | Ejecutable Git disponible y validado. |
| VAL-002 | Repositorio registrado y accesible. |
| VAL-003 | Ruta normalizada y autorizada. |
| VAL-004 | Operación incluida en el catálogo. |
| VAL-005 | Argumentos compatibles. |
| VAL-006 | Referencias Git válidas. |
| VAL-007 | Estado operativo compatible. |
| VAL-008 | Ausencia de bloqueos incompatibles. |
| VAL-009 | Confirmación destructiva vigente. |
| VAL-010 | Estado de confianza admitido. |
| VAL-011 | Destino remoto validado. |
| VAL-012 | Resultado posterior verificado. |
| VAL-013 | Información sensible sanitizada. |

## 24. Decisiones arquitectónicas

| Código | Decisión propuesta |
|---|---|
| ADR-024 | Catálogo cerrado de operaciones Git. |
| ADR-025 | Clasificación de operaciones por riesgo. |
| ADR-026 | Validación obligatoria en el backend. |
| ADR-027 | Confirmaciones destructivas específicas. |
| ADR-028 | Autenticación delegada en mecanismos Git. |
| ADR-029 | Bloqueo de operaciones Git incompatibles. |
| ADR-030 | Política de confianza de repositorios. |
| ADR-031 | Restricción del Bridge y WebView. |
| ADR-032 | Pull mediante fast-forward only por defecto. |
| ADR-033 | Verificación posterior a cada operación. |
| ADR-034 | Registro de operaciones sanitizado. |
| ADR-035 | Exclusión de operaciones forzadas en V0.1. |

## 25. Criterios de aceptación

La implementación deberá demostrar:

- Ausencia de ejecución arbitraria de comandos.
- Rechazo de argumentos no autorizados.
- Bloqueo de operaciones restringidas.
- Protección de credenciales.
- Confirmación de operaciones destructivas.
- Aislamiento entre repositorios.
- Detección de conflictos.
- Gestión segura de operaciones interrumpidas.
- Validación de rutas y referencias.
- Tratamiento seguro del contenido visualizado.
- Registro verificable de operaciones.

## 26. Control de cambios

Las políticas de seguridad constituyen una propuesta
inicial pendiente de aprobación.

Toda modificación deberá evaluarse considerando
su impacto sobre la integridad de los repositorios,
la privacidad y la seguridad del usuario.

Las medidas deberán validarse mediante pruebas
automatizadas y pruebas de integración con Git real.
