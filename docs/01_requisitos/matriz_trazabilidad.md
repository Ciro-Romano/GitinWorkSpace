# Matriz inicial de trazabilidad

- Fecha: 26/11/2026.
- Estado: En revisión.
- Fuente: requisitos funcionales y no funcionales del ZIP.
- Las fases y métodos se asignan como propuesta. La fase indicada lidera la implementación; F10 consolida la verificación integral. No existen todavía casos ejecutados, componentes implementados ni evidencias. El criterio detallado y el identificador del caso deberán completarse antes de validar cada requisito.

## RF

| Requisito | Módulo / categoría | Descripción original | Prioridad | Fase propuesta | Método de verificación | Estado |
|---|---|---|---|---|---|---|
| RF-001 | MOD-001 — Dashboard | Mostrar la cantidad de repositorios registrados. | P1 | F08 | TST-003 + TST-007 | Pendiente |
| RF-002 | MOD-001 — Dashboard | Mostrar repositorios con cambios pendientes. | P0 | F08 | TST-003 + TST-007 | Pendiente |
| RF-003 | MOD-001 — Dashboard | Mostrar el estado de sincronización conocido. | P0 | F08 | TST-003 + TST-007 | Pendiente |
| RF-004 | MOD-001 — Dashboard | Mostrar la actividad reciente. | P1 | F08 | TST-003 + TST-007 | Pendiente |
| RF-005 | MOD-001 — Dashboard | Proporcionar accesos rápidos a repositorios. | P1 | F08 | TST-003 + TST-007 | Pendiente |
| RF-006 | MOD-001 — Dashboard | Filtrar información por espacio de trabajo. | P1 | F08 | TST-003 + TST-007 | Pendiente |
| RF-007 | MOD-001 — Dashboard | Actualizar manualmente los indicadores. | P0 | F08 | TST-003 + TST-007 | Pendiente |
| RF-008 | MOD-002 — Espacios de trabajo | Crear espacios de trabajo. | P0 | F04 | TST-003 + TST-007 | Pendiente |
| RF-009 | MOD-002 — Espacios de trabajo | Editar espacios de trabajo. | P0 | F04 | TST-003 + TST-007 | Pendiente |
| RF-010 | MOD-002 — Espacios de trabajo | Eliminar espacios sin borrar repositorios físicos. | P0 | F04 | TST-003 + TST-007 | Pendiente |
| RF-011 | MOD-002 — Espacios de trabajo | Asociar repositorios a espacios de trabajo. | P0 | F04 | TST-003 + TST-007 | Pendiente |
| RF-012 | MOD-002 — Espacios de trabajo | Desvincular repositorios de espacios de trabajo. | P0 | F04 | TST-003 + TST-007 | Pendiente |
| RF-013 | MOD-002 — Espacios de trabajo | Cambiar el espacio de trabajo activo. | P0 | F04 | TST-003 + TST-007 | Pendiente |
| RF-014 | MOD-002 — Espacios de trabajo | Marcar repositorios como favoritos. | P1 | F04 | TST-003 + TST-007 | Pendiente |
| RF-015 | MOD-002 — Espacios de trabajo | Personalizar nombres y descripciones. | P1 | F04 | TST-003 + TST-007 | Pendiente |
| RF-016 | MOD-002 — Espacios de trabajo | Restaurar el último espacio seleccionado. | P1 | F04 | TST-003 + TST-007 | Pendiente |
| RF-017 | MOD-003 — Repositorios | Registrar repositorios locales existentes. | P0 | F04 | TST-002 + TST-003 | Pendiente |
| RF-018 | MOD-003 — Repositorios | Validar que una ruta corresponda a un repositorio Git. | P0 | F04 | TST-002 + TST-003 | Pendiente |
| RF-019 | MOD-003 — Repositorios | Inicializar nuevos repositorios Git. | P0 | F04 | TST-002 + TST-003 | Pendiente |
| RF-020 | MOD-003 — Repositorios | Clonar repositorios remotos. | P0 | F04 | TST-002 + TST-003 | Pendiente |
| RF-021 | MOD-003 — Repositorios | Detectar repositorios en directorios seleccionados. | P1 | F04 | TST-002 + TST-003 | Pendiente |
| RF-022 | MOD-003 — Repositorios | Evitar registros duplicados del mismo repositorio. | P0 | F04 | TST-002 + TST-003 | Pendiente |
| RF-023 | MOD-003 — Repositorios | Consultar información general del repositorio. | P0 | F04 | TST-002 + TST-003 | Pendiente |
| RF-024 | MOD-003 — Repositorios | Identificar la rama activa o el estado detached HEAD. | P0 | F04 | TST-002 + TST-003 | Pendiente |
| RF-025 | MOD-003 — Repositorios | Quitar repositorios del catálogo sin eliminar archivos. | P0 | F04 | TST-002 + TST-003 | Pendiente |
| RF-026 | MOD-003 — Repositorios | Abrir la ubicación en el explorador de archivos. | P1 | F04 | TST-002 + TST-003 | Pendiente |
| RF-027 | MOD-003 — Repositorios | Abrir el repositorio en un editor externo. | P1 | F04 | TST-002 + TST-003 | Pendiente |
| RF-028 | MOD-003 — Repositorios | Detectar repositorios inaccesibles o desplazados. | P0 | F04 | TST-002 + TST-003 | Pendiente |
| RF-029 | MOD-003 — Repositorios | Actualizar la ubicación de un repositorio registrado. | P1 | F04 | TST-002 + TST-003 | Pendiente |
| RF-030 | MOD-003 — Repositorios | Buscar y filtrar repositorios. | P1 | F04 | TST-002 + TST-003 | Pendiente |
| RF-031 | MOD-004 — Cambios y diferencias | Consultar el estado del directorio de trabajo. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-032 | MOD-004 — Cambios y diferencias | Identificar archivos modificados. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-033 | MOD-004 — Cambios y diferencias | Identificar archivos nuevos y eliminados. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-034 | MOD-004 — Cambios y diferencias | Diferenciar cambios staged y unstaged. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-035 | MOD-004 — Cambios y diferencias | Visualizar diferencias de contenido. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-036 | MOD-004 — Cambios y diferencias | Incorporar archivos al staging area. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-037 | MOD-004 — Cambios y diferencias | Retirar archivos del staging area. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-038 | MOD-004 — Cambios y diferencias | Incorporar múltiples archivos seleccionados. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-039 | MOD-004 — Cambios y diferencias | Retirar múltiples archivos seleccionados. | P1 | F05 | TST-002 + TST-003 | Pendiente |
| RF-040 | MOD-004 — Cambios y diferencias | Descartar cambios con confirmación explícita. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-041 | MOD-004 — Cambios y diferencias | Identificar archivos binarios. | P1 | F05 | TST-002 + TST-003 | Pendiente |
| RF-042 | MOD-004 — Cambios y diferencias | Actualizar el estado de los cambios. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-043 | MOD-004 — Cambios y diferencias | Identificar archivos con conflictos. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-044 | MOD-004 — Cambios y diferencias | Diferenciar archivos ignorados y no registrados. | P1 | F05 | TST-002 + TST-003 | Pendiente |
| RF-045 | MOD-005 — Commits | Crear commits con los cambios preparados. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-046 | MOD-005 — Commits | Validar el mensaje del commit. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-047 | MOD-005 — Commits | Consultar el historial de commits. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-048 | MOD-005 — Commits | Visualizar el identificador completo del commit. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-049 | MOD-005 — Commits | Mostrar autor, fecha y mensaje. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-050 | MOD-005 — Commits | Consultar archivos afectados por un commit. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-051 | MOD-005 — Commits | Visualizar las diferencias de un commit. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-052 | MOD-005 — Commits | Buscar commits por texto. | P1 | F05 | TST-002 + TST-003 | Pendiente |
| RF-053 | MOD-005 — Commits | Filtrar commits por autor o fecha. | P1 | F05 | TST-002 + TST-003 | Pendiente |
| RF-054 | MOD-005 — Commits | Comparar dos commits seleccionados. | P1 | F05 | TST-002 + TST-003 | Pendiente |
| RF-055 | MOD-005 — Commits | Copiar el identificador de un commit. | P1 | F05 | TST-002 + TST-003 | Pendiente |
| RF-056 | MOD-005 — Commits | Actualizar el historial después de cada operación. | P0 | F05 | TST-002 + TST-003 | Pendiente |
| RF-057 | MOD-006 — Ramas | Listar ramas locales. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-058 | MOD-006 — Ramas | Listar referencias de ramas remotas conocidas. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-059 | MOD-006 — Ramas | Identificar la rama activa. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-060 | MOD-006 — Ramas | Crear ramas. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-061 | MOD-006 — Ramas | Cambiar de rama. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-062 | MOD-006 — Ramas | Renombrar ramas locales. | P1 | F06 | TST-002 + TST-003 | Pendiente |
| RF-063 | MOD-006 — Ramas | Eliminar ramas mediante validación. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-064 | MOD-006 — Ramas | Ejecutar merge. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-065 | MOD-006 — Ramas | Detectar conflictos de integración. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-066 | MOD-006 — Ramas | Advertir sobre cambios incompatibles con el cambio de rama. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-067 | MOD-006 — Ramas | Visualizar relaciones entre ramas y commits. | P1 | F06 | TST-002 + TST-003 | Pendiente |
| RF-068 | MOD-006 — Ramas | Crear ramas a partir de commits seleccionados. | P1 | F06 | TST-002 + TST-003 | Pendiente |
| RF-069 | MOD-006 — Ramas | Cancelar un merge en curso mediante confirmación. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-070 | MOD-006 — Ramas | Identificar ramas integradas y no integradas. | P1 | F06 | TST-002 + TST-003 | Pendiente |
| RF-071 | MOD-007 — Tags | Listar etiquetas existentes. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-072 | MOD-007 — Tags | Crear etiquetas ligeras. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-073 | MOD-007 — Tags | Crear etiquetas anotadas. | P1 | F06 | TST-002 + TST-003 | Pendiente |
| RF-074 | MOD-007 — Tags | Asociar etiquetas a commits seleccionados. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-075 | MOD-007 — Tags | Eliminar etiquetas locales con confirmación. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-076 | MOD-007 — Tags | Consultar información de las etiquetas. | P1 | F06 | TST-002 + TST-003 | Pendiente |
| RF-077 | MOD-008 — Stash | Crear stash. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-078 | MOD-008 — Stash | Listar stash existentes. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-079 | MOD-008 — Stash | Incorporar mensajes descriptivos. | P1 | F06 | TST-002 + TST-003 | Pendiente |
| RF-080 | MOD-008 — Stash | Aplicar un stash. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-081 | MOD-008 — Stash | Recuperar un stash mediante pop. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-082 | MOD-008 — Stash | Eliminar stash mediante confirmación. | P0 | F06 | TST-002 + TST-003 | Pendiente |
| RF-083 | MOD-008 — Stash | Visualizar cambios almacenados en un stash. | P1 | F06 | TST-002 + TST-003 | Pendiente |
| RF-084 | MOD-008 — Stash | Permitir incluir archivos no registrados de forma explícita. | P1 | F06 | TST-002 + TST-003 | Pendiente |
| RF-085 | MOD-009 — Sincronización | Ejecutar fetch. | P0 | F07 | TST-002 + TST-003 | Pendiente |
| RF-086 | MOD-009 — Sincronización | Ejecutar pull. | P0 | F07 | TST-002 + TST-003 | Pendiente |
| RF-087 | MOD-009 — Sincronización | Ejecutar push. | P0 | F07 | TST-002 + TST-003 | Pendiente |
| RF-088 | MOD-009 — Sincronización | Consultar repositorios remotos configurados. | P0 | F07 | TST-002 + TST-003 | Pendiente |
| RF-089 | MOD-009 — Sincronización | Incorporar repositorios remotos. | P0 | F07 | TST-002 + TST-003 | Pendiente |
| RF-090 | MOD-009 — Sincronización | Modificar configuraciones remotas. | P1 | F07 | TST-002 + TST-003 | Pendiente |
| RF-091 | MOD-009 — Sincronización | Eliminar configuraciones remotas. | P1 | F07 | TST-002 + TST-003 | Pendiente |
| RF-092 | MOD-009 — Sincronización | Mostrar commits ahead y behind respecto del upstream conocido. | P0 | F07 | TST-002 + TST-003 | Pendiente |
| RF-093 | MOD-009 — Sincronización | Configurar ramas upstream. | P0 | F07 | TST-002 + TST-003 | Pendiente |
| RF-094 | MOD-009 — Sincronización | Detectar errores de autenticación. | P0 | F07 | TST-002 + TST-003 | Pendiente |
| RF-095 | MOD-009 — Sincronización | Detectar errores de conectividad. | P0 | F07 | TST-002 + TST-003 | Pendiente |
| RF-096 | MOD-009 — Sincronización | Informar el resultado de la sincronización. | P0 | F07 | TST-002 + TST-003 | Pendiente |
| RF-097 | MOD-009 — Sincronización | Registrar la fecha de la última sincronización exitosa. | P1 | F07 | TST-002 + TST-003 | Pendiente |
| RF-098 | MOD-009 — Sincronización | Publicar etiquetas seleccionadas. | P1 | F07 | TST-002 + TST-003 | Pendiente |
| RF-099 | MOD-010 — Registro de operaciones | Registrar las operaciones Git ejecutadas. | P0 | F03/F08 | TST-002 + TST-003 | Pendiente |
| RF-100 | MOD-010 — Registro de operaciones | Mostrar los comandos ejecutados sin exponer secretos. | P0 | F03/F08 | TST-002 + TST-003 | Pendiente |
| RF-101 | MOD-010 — Registro de operaciones | Registrar resultados y códigos de salida. | P0 | F03/F08 | TST-002 + TST-003 | Pendiente |
| RF-102 | MOD-010 — Registro de operaciones | Registrar errores. | P0 | F03/F08 | TST-002 + TST-003 | Pendiente |
| RF-103 | MOD-010 — Registro de operaciones | Registrar fecha y hora. | P0 | F03/F08 | TST-002 + TST-003 | Pendiente |
| RF-104 | MOD-010 — Registro de operaciones | Asociar operaciones con repositorios. | P0 | F03/F08 | TST-002 + TST-003 | Pendiente |
| RF-105 | MOD-010 — Registro de operaciones | Consultar el historial de operaciones. | P1 | F03/F08 | TST-002 + TST-003 | Pendiente |
| RF-106 | MOD-010 — Registro de operaciones | Filtrar el historial. | P1 | F03/F08 | TST-002 + TST-003 | Pendiente |
| RF-107 | MOD-010 — Registro de operaciones | Abrir una terminal externa en el repositorio. | P1 | F03/F08 | TST-002 + TST-003 | Pendiente |
| RF-108 | MOD-010 — Registro de operaciones | Ocultar credenciales e información sensible de los registros. | P0 | F03/F08 | TST-002 + TST-003 | Pendiente |
| RF-109 | MOD-011 — Configuración | Seleccionar el tema visual. | P1 | F01/F09 | TST-003 + TST-007 | Pendiente |
| RF-110 | MOD-011 — Configuración | Persistir las preferencias de interfaz. | P0 | F01/F09 | TST-003 + TST-007 | Pendiente |
| RF-111 | MOD-011 — Configuración | Configurar rutas predeterminadas. | P1 | F01/F09 | TST-003 + TST-007 | Pendiente |
| RF-112 | MOD-011 — Configuración | Detectar la instalación de Git. | P0 | F01/F09 | TST-003 + TST-007 | Pendiente |
| RF-113 | MOD-011 — Configuración | Consultar la versión instalada de Git. | P0 | F01/F09 | TST-003 + TST-007 | Pendiente |
| RF-114 | MOD-011 — Configuración | Configurar la ubicación del ejecutable Git. | P1 | F01/F09 | TST-003 + TST-007 | Pendiente |
| RF-115 | MOD-011 — Configuración | Configurar el editor de código externo. | P1 | F01/F09 | TST-003 + TST-007 | Pendiente |
| RF-116 | MOD-011 — Configuración | Restaurar preferencias predeterminadas. | P2 | F01/F09 | TST-003 + TST-007 | Pendiente |
| RF-117 | MOD-011 — Configuración | Configurar la identidad Git local del repositorio. | P1 | F01/F09 | TST-003 + TST-007 | Pendiente |
| RF-118 | MOD-011 — Configuración | Consultar información de la aplicación. | P2 | F01/F09 | TST-003 + TST-007 | Pendiente |
| RF-119 | Requisitos transversales | Solicitar confirmación para operaciones destructivas. | P0 | F03–F09 | TST-003/004/010 | Pendiente |
| RF-120 | Requisitos transversales | Informar errores mediante mensajes comprensibles. | P0 | F03–F09 | TST-003/004/010 | Pendiente |
| RF-121 | Requisitos transversales | Mostrar el progreso de operaciones prolongadas. | P0 | F03–F09 | TST-003/004/010 | Pendiente |
| RF-122 | Requisitos transversales | Impedir operaciones simultáneas incompatibles sobre un repositorio. | P0 | F03–F09 | TST-003/004/010 | Pendiente |
| RF-123 | Requisitos transversales | Actualizar el estado del repositorio después de una operación. | P0 | F03–F09 | TST-003/004/010 | Pendiente |
| RF-124 | Requisitos transversales | Mantener aisladas las operaciones de cada repositorio. | P0 | F03–F09 | TST-003/004/010 | Pendiente |
| RF-125 | Requisitos transversales | Detectar operaciones Git pendientes de finalización. | P0 | F03–F09 | TST-003/004/010 | Pendiente |
| RF-126 | Requisitos transversales | Validar las condiciones previas de cada operación. | P0 | F03–F09 | TST-003/004/010 | Pendiente |
| RF-127 | Requisitos transversales | Permitir cancelar tareas cuando sea técnicamente seguro. | P1 | F03–F09 | TST-003/004/010 | Pendiente |
| RF-128 | Requisitos transversales | Identificar operaciones rechazadas o incompletas. | P0 | F03–F09 | TST-003/004/010 | Pendiente |

## RNF

| Requisito | Módulo / categoría | Descripción original | Prioridad | Fase propuesta | Método de verificación | Estado |
|---|---|---|---|---|---|---|
| RNF-001 | Rendimiento | Iniciar la aplicación en un máximo de 5 segundos en condiciones de referencia. | P1 | F01/F03/F05/F08 | TST-008 | Pendiente |
| RNF-002 | Rendimiento | Mantener la interfaz operativa durante procesos prolongados. | P0 | F01/F03/F05/F08 | TST-008 | Pendiente |
| RNF-003 | Rendimiento | Ejecutar operaciones Git sin bloquear el hilo de interfaz. | P0 | F01/F03/F05/F08 | TST-008 | Pendiente |
| RNF-004 | Rendimiento | Cargar historiales extensos mediante paginación. | P0 | F01/F03/F05/F08 | TST-008 | Pendiente |
| RNF-005 | Rendimiento | Limitar el consumo innecesario de memoria. | P1 | F01/F03/F05/F08 | TST-008 | Pendiente |
| RNF-006 | Rendimiento | Actualizar únicamente los componentes afectados por una operación. | P1 | F01/F03/F05/F08 | TST-008 | Pendiente |
| RNF-007 | Rendimiento | Evitar consultas Git repetitivas e innecesarias. | P1 | F01/F03/F05/F08 | TST-008 | Pendiente |
| RNF-008 | Rendimiento | Administrar al menos 100 repositorios registrados. | P1 | F01/F03/F05/F08 | TST-008 | Pendiente |
| RNF-009 | Seguridad | No almacenar credenciales en texto plano. | P0 | F03 | TST-004 | Pendiente |
| RNF-010 | Seguridad | Validar las rutas utilizadas en operaciones Git. | P0 | F03 | TST-004 | Pendiente |
| RNF-011 | Seguridad | Prevenir la inyección de comandos. | P0 | F03 | TST-004 | Pendiente |
| RNF-012 | Seguridad | Ejecutar comandos mediante argumentos estructurados. | P0 | F03 | TST-004 | Pendiente |
| RNF-013 | Seguridad | Solicitar confirmación informada para operaciones destructivas. | P0 | F03 | TST-004 | Pendiente |
| RNF-014 | Seguridad | Evitar modificaciones no autorizadas sobre repositorios. | P0 | F03 | TST-004 | Pendiente |
| RNF-015 | Seguridad | Excluir credenciales y secretos de los registros. | P0 | F03 | TST-004 | Pendiente |
| RNF-016 | Seguridad | Utilizar los mecanismos de autenticación compatibles con Git. | P0 | F03 | TST-004 | Pendiente |
| RNF-017 | Seguridad | No requerir privilegios de administrador para operaciones habituales. | P0 | F03 | TST-004 | Pendiente |
| RNF-018 | Seguridad | Validar los datos recibidos desde la interfaz. | P0 | F03 | TST-004 | Pendiente |
| RNF-019 | Seguridad | Impedir operaciones destructivas forzadas por defecto. | P0 | F03 | TST-004 | Pendiente |
| RNF-020 | Seguridad | Restringir las operaciones del backend a interfaces autorizadas. | P0 | F03 | TST-004 | Pendiente |
| RNF-021 | Usabilidad y accesibilidad | Mantener una navegación consistente entre módulos. | P0 | F02/F09 | TST-007 | Pendiente |
| RNF-022 | Usabilidad y accesibilidad | Presentar mensajes de error comprensibles. | P0 | F02/F09 | TST-007 | Pendiente |
| RNF-023 | Usabilidad y accesibilidad | Identificar visualmente el repositorio activo. | P0 | F02/F09 | TST-007 | Pendiente |
| RNF-024 | Usabilidad y accesibilidad | Mantener una jerarquía visual uniforme. | P1 | F02/F09 | TST-007 | Pendiente |
| RNF-025 | Usabilidad y accesibilidad | Adaptar la interfaz a diferentes tamaños de ventana. | P1 | F02/F09 | TST-007 | Pendiente |
| RNF-026 | Usabilidad y accesibilidad | Proporcionar temas claro y oscuro. | P1 | F02/F09 | TST-007 | Pendiente |
| RNF-027 | Usabilidad y accesibilidad | Mantener indicadores visibles de operaciones en curso. | P0 | F02/F09 | TST-007 | Pendiente |
| RNF-028 | Usabilidad y accesibilidad | Diferenciar visualmente acciones destructivas. | P0 | F02/F09 | TST-007 | Pendiente |
| RNF-029 | Usabilidad y accesibilidad | Mantener contraste adecuado entre textos y fondos. | P1 | F02/F09 | TST-007 | Pendiente |
| RNF-030 | Usabilidad y accesibilidad | Permitir navegación mediante teclado. | P1 | F02/F09 | TST-007 | Pendiente |
| RNF-031 | Usabilidad y accesibilidad | No depender exclusivamente del color para comunicar estados. | P1 | F02/F09 | TST-007 | Pendiente |
| RNF-032 | Usabilidad y accesibilidad | Mantener una interfaz en español con terminología Git reconocible. | P1 | F02/F09 | TST-007 | Pendiente |
| RNF-033 | Fiabilidad e integridad | Preservar la integridad de los repositorios administrados. | P0 | F03/F04 | TST-002/010 | Pendiente |
| RNF-034 | Fiabilidad e integridad | No modificar archivos sin una operación autorizada. | P0 | F03/F04 | TST-002/010 | Pendiente |
| RNF-035 | Fiabilidad e integridad | Gestionar errores sin provocar cierres inesperados. | P0 | F03/F04 | TST-002/010 | Pendiente |
| RNF-036 | Fiabilidad e integridad | Detectar operaciones Git incompletas. | P0 | F03/F04 | TST-002/010 | Pendiente |
| RNF-037 | Fiabilidad e integridad | Evitar operaciones concurrentes incompatibles. | P0 | F03/F04 | TST-002/010 | Pendiente |
| RNF-038 | Fiabilidad e integridad | Mantener la consistencia de la persistencia local. | P0 | F03/F04 | TST-002/010 | Pendiente |
| RNF-039 | Fiabilidad e integridad | Recuperar las preferencias después de reiniciar la aplicación. | P0 | F03/F04 | TST-002/010 | Pendiente |
| RNF-040 | Fiabilidad e integridad | Detectar cambios externos realizados sobre repositorios. | P1 | F03/F04 | TST-002/010 | Pendiente |
| RNF-041 | Fiabilidad e integridad | Verificar el estado real del repositorio después de cada operación. | P0 | F03/F04 | TST-002/010 | Pendiente |
| RNF-042 | Fiabilidad e integridad | Informar resultados parciales o estados indeterminados. | P0 | F03/F04 | TST-002/010 | Pendiente |
| RNF-043 | Compatibilidad | Garantizar compatibilidad con Windows 11. | P0 | F01/F04 | TST-011 | Pendiente |
| RNF-044 | Compatibilidad | Mantener compatibilidad con repositorios Git estándar. | P0 | F01/F04 | TST-011 | Pendiente |
| RNF-045 | Compatibilidad | Admitir repositorios alojados en diferentes proveedores. | P0 | F01/F04 | TST-011 | Pendiente |
| RNF-046 | Compatibilidad | Admitir rutas con espacios y caracteres Unicode. | P0 | F01/F04 | TST-011 | Pendiente |
| RNF-047 | Compatibilidad | Admitir repositorios ubicados en diferentes unidades de almacenamiento. | P0 | F01/F04 | TST-011 | Pendiente |
| RNF-048 | Compatibilidad | Mantener independencia de proveedores remotos específicos. | P0 | F01/F04 | TST-011 | Pendiente |
| RNF-049 | Compatibilidad | Facilitar futuras adaptaciones a Linux y macOS. | P2 | F01/F04 | TST-011 | Pendiente |
| RNF-050 | Compatibilidad | Detectar versiones de Git incompatibles. | P0 | F01/F04 | TST-011 | Pendiente |
| RNF-051 | Mantenibilidad | Mantener una arquitectura modular. | P0 | F01–F09 | Revisión técnica | Pendiente |
| RNF-052 | Mantenibilidad | Separar la interfaz de la lógica operativa. | P0 | F01–F09 | Revisión técnica | Pendiente |
| RNF-053 | Mantenibilidad | Centralizar la ejecución de operaciones Git. | P0 | F01–F09 | Revisión técnica | Pendiente |
| RNF-054 | Mantenibilidad | Mantener convenciones uniformes de programación. | P0 | F01–F09 | Revisión técnica | Pendiente |
| RNF-055 | Mantenibilidad | Documentar las decisiones arquitectónicas. | P0 | F01–F09 | Revisión técnica | Pendiente |
| RNF-056 | Mantenibilidad | Evitar duplicaciones innecesarias de lógica. | P1 | F01–F09 | Revisión técnica | Pendiente |
| RNF-057 | Mantenibilidad | Mantener dependencias explícitas y versionadas. | P0 | F01–F09 | Revisión técnica | Pendiente |
| RNF-058 | Mantenibilidad | Documentar interfaces entre componentes. | P1 | F01–F09 | Revisión técnica | Pendiente |
| RNF-059 | Mantenibilidad | Centralizar los estilos y tokens visuales. | P1 | F01–F09 | Revisión técnica | Pendiente |
| RNF-060 | Mantenibilidad | Mantener trazabilidad entre requisitos, código y pruebas. | P0 | F01–F09 | Revisión técnica | Pendiente |
| RNF-061 | Capacidad de prueba | Implementar pruebas unitarias para la lógica operativa. | P0 | F01–F10 | Revisión de pruebas | Pendiente |
| RNF-062 | Capacidad de prueba | Implementar pruebas de integración con Git real. | P0 | F01–F10 | Revisión de pruebas | Pendiente |
| RNF-063 | Capacidad de prueba | Utilizar repositorios temporales para las pruebas. | P0 | F01–F10 | Revisión de pruebas | Pendiente |
| RNF-064 | Capacidad de prueba | No ejecutar pruebas sobre repositorios productivos. | P0 | F01–F10 | Revisión de pruebas | Pendiente |
| RNF-065 | Capacidad de prueba | Validar escenarios de error y recuperación. | P0 | F01–F10 | Revisión de pruebas | Pendiente |
| RNF-066 | Capacidad de prueba | Automatizar las pruebas repetitivas. | P1 | F01–F10 | Revisión de pruebas | Pendiente |
| RNF-067 | Capacidad de prueba | Validar la interfaz gráfica. | P1 | F01–F10 | Revisión de pruebas | Pendiente |
| RNF-068 | Capacidad de prueba | Registrar los resultados de las pruebas. | P0 | F01–F10 | Revisión de pruebas | Pendiente |
| RNF-069 | Capacidad de prueba | Alcanzar una cobertura mínima del 80 % en la lógica crítica del backend. | P1 | F01–F10 | Revisión de pruebas | Pendiente |
| RNF-070 | Privacidad y funcionamiento local | Permitir operaciones locales sin conexión a Internet. | P0 | F03/F07/F09 | TST-004/005 | Pendiente |
| RNF-071 | Privacidad y funcionamiento local | No transmitir información sin autorización. | P0 | F03/F07/F09 | TST-004/005 | Pendiente |
| RNF-072 | Privacidad y funcionamiento local | No recopilar telemetría por defecto. | P0 | F03/F07/F09 | TST-004/005 | Pendiente |
| RNF-073 | Privacidad y funcionamiento local | Mantener los datos de configuración bajo control del usuario. | P0 | F03/F07/F09 | TST-004/005 | Pendiente |
| RNF-074 | Privacidad y funcionamiento local | No almacenar copias innecesarias del código fuente administrado. | P0 | F03/F07/F09 | TST-004/005 | Pendiente |
| RNF-075 | Privacidad y funcionamiento local | Permitir eliminar el historial local de operaciones. | P1 | F03/F07/F09 | TST-004/005 | Pendiente |
| RNF-076 | Distribución y actualización | Documentar los requisitos de instalación. | P0 | F11 | TST-011/012 | Pendiente |
| RNF-077 | Distribución y actualización | Mantener un procedimiento reproducible de compilación. | P0 | F11 | TST-011/012 | Pendiente |
| RNF-078 | Distribución y actualización | Permitir la distribución como aplicación de escritorio. | P1 | F11 | TST-011/012 | Pendiente |
| RNF-079 | Distribución y actualización | Conservar las preferencias durante las actualizaciones. | P1 | F11 | TST-011/012 | Pendiente |
| RNF-080 | Distribución y actualización | Identificar claramente la versión instalada. | P0 | F11 | TST-011/012 | Pendiente |

