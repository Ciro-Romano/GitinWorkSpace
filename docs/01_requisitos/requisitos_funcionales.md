# Requisitos funcionales

## Identificación

- Proyecto: Gitin WorkSpace.
- Documento: F00.04.
- Versión documental: 1.0.
- Versión objetivo: V0.1.0-alpha.
- Fecha: 26/11/2026.
- Estado: En revisión.

## 1. Convenciones

Cada requisito funcional tendrá un identificador único
con el formato RF-XXX.

Prioridades:

- P0: Imprescindible.
- P1: Importante.
- P2: Complementario.

Todos los requisitos tendrán inicialmente el estado
Pendiente de implementación.

## 2. MOD-001 — Dashboard

| Código | Requisito funcional | Prioridad |
|---|---|---|
| RF-001 | Mostrar la cantidad de repositorios registrados. | P1 |
| RF-002 | Mostrar repositorios con cambios pendientes. | P0 |
| RF-003 | Mostrar el estado de sincronización conocido. | P0 |
| RF-004 | Mostrar la actividad reciente. | P1 |
| RF-005 | Proporcionar accesos rápidos a repositorios. | P1 |
| RF-006 | Filtrar información por espacio de trabajo. | P1 |
| RF-007 | Actualizar manualmente los indicadores. | P0 |

## 3. MOD-002 — Espacios de trabajo

| Código | Requisito funcional | Prioridad |
|---|---|---|
| RF-008 | Crear espacios de trabajo. | P0 |
| RF-009 | Editar espacios de trabajo. | P0 |
| RF-010 | Eliminar espacios sin borrar repositorios físicos. | P0 |
| RF-011 | Asociar repositorios a espacios de trabajo. | P0 |
| RF-012 | Desvincular repositorios de espacios de trabajo. | P0 |
| RF-013 | Cambiar el espacio de trabajo activo. | P0 |
| RF-014 | Marcar repositorios como favoritos. | P1 |
| RF-015 | Personalizar nombres y descripciones. | P1 |
| RF-016 | Restaurar el último espacio seleccionado. | P1 |

## 4. MOD-003 — Repositorios

| Código | Requisito funcional | Prioridad |
|---|---|---|
| RF-017 | Registrar repositorios locales existentes. | P0 |
| RF-018 | Validar que una ruta corresponda a un repositorio Git. | P0 |
| RF-019 | Inicializar nuevos repositorios Git. | P0 |
| RF-020 | Clonar repositorios remotos. | P0 |
| RF-021 | Detectar repositorios en directorios seleccionados. | P1 |
| RF-022 | Evitar registros duplicados del mismo repositorio. | P0 |
| RF-023 | Consultar información general del repositorio. | P0 |
| RF-024 | Identificar la rama activa o el estado detached HEAD. | P0 |
| RF-025 | Quitar repositorios del catálogo sin eliminar archivos. | P0 |
| RF-026 | Abrir la ubicación en el explorador de archivos. | P1 |
| RF-027 | Abrir el repositorio en un editor externo. | P1 |
| RF-028 | Detectar repositorios inaccesibles o desplazados. | P0 |
| RF-029 | Actualizar la ubicación de un repositorio registrado. | P1 |
| RF-030 | Buscar y filtrar repositorios. | P1 |

## 5. MOD-004 — Cambios y diferencias

| Código | Requisito funcional | Prioridad |
|---|---|---|
| RF-031 | Consultar el estado del directorio de trabajo. | P0 |
| RF-032 | Identificar archivos modificados. | P0 |
| RF-033 | Identificar archivos nuevos y eliminados. | P0 |
| RF-034 | Diferenciar cambios staged y unstaged. | P0 |
| RF-035 | Visualizar diferencias de contenido. | P0 |
| RF-036 | Incorporar archivos al staging area. | P0 |
| RF-037 | Retirar archivos del staging area. | P0 |
| RF-038 | Incorporar múltiples archivos seleccionados. | P0 |
| RF-039 | Retirar múltiples archivos seleccionados. | P1 |
| RF-040 | Descartar cambios con confirmación explícita. | P0 |
| RF-041 | Identificar archivos binarios. | P1 |
| RF-042 | Actualizar el estado de los cambios. | P0 |
| RF-043 | Identificar archivos con conflictos. | P0 |
| RF-044 | Diferenciar archivos ignorados y no registrados. | P1 |

## 6. MOD-005 — Commits

| Código | Requisito funcional | Prioridad |
|---|---|---|
| RF-045 | Crear commits con los cambios preparados. | P0 |
| RF-046 | Validar el mensaje del commit. | P0 |
| RF-047 | Consultar el historial de commits. | P0 |
| RF-048 | Visualizar el identificador completo del commit. | P0 |
| RF-049 | Mostrar autor, fecha y mensaje. | P0 |
| RF-050 | Consultar archivos afectados por un commit. | P0 |
| RF-051 | Visualizar las diferencias de un commit. | P0 |
| RF-052 | Buscar commits por texto. | P1 |
| RF-053 | Filtrar commits por autor o fecha. | P1 |
| RF-054 | Comparar dos commits seleccionados. | P1 |
| RF-055 | Copiar el identificador de un commit. | P1 |
| RF-056 | Actualizar el historial después de cada operación. | P0 |

## 7. MOD-006 — Ramas

| Código | Requisito funcional | Prioridad |
|---|---|---|
| RF-057 | Listar ramas locales. | P0 |
| RF-058 | Listar referencias de ramas remotas conocidas. | P0 |
| RF-059 | Identificar la rama activa. | P0 |
| RF-060 | Crear ramas. | P0 |
| RF-061 | Cambiar de rama. | P0 |
| RF-062 | Renombrar ramas locales. | P1 |
| RF-063 | Eliminar ramas mediante validación. | P0 |
| RF-064 | Ejecutar merge. | P0 |
| RF-065 | Detectar conflictos de integración. | P0 |
| RF-066 | Advertir sobre cambios incompatibles con el cambio de rama. | P0 |
| RF-067 | Visualizar relaciones entre ramas y commits. | P1 |
| RF-068 | Crear ramas a partir de commits seleccionados. | P1 |
| RF-069 | Cancelar un merge en curso mediante confirmación. | P0 |
| RF-070 | Identificar ramas integradas y no integradas. | P1 |

## 8. MOD-007 — Tags

| Código | Requisito funcional | Prioridad |
|---|---|---|
| RF-071 | Listar etiquetas existentes. | P0 |
| RF-072 | Crear etiquetas ligeras. | P0 |
| RF-073 | Crear etiquetas anotadas. | P1 |
| RF-074 | Asociar etiquetas a commits seleccionados. | P0 |
| RF-075 | Eliminar etiquetas locales con confirmación. | P0 |
| RF-076 | Consultar información de las etiquetas. | P1 |

## 9. MOD-008 — Stash

| Código | Requisito funcional | Prioridad |
|---|---|---|
| RF-077 | Crear stash. | P0 |
| RF-078 | Listar stash existentes. | P0 |
| RF-079 | Incorporar mensajes descriptivos. | P1 |
| RF-080 | Aplicar un stash. | P0 |
| RF-081 | Recuperar un stash mediante pop. | P0 |
| RF-082 | Eliminar stash mediante confirmación. | P0 |
| RF-083 | Visualizar cambios almacenados en un stash. | P1 |
| RF-084 | Permitir incluir archivos no registrados de forma explícita. | P1 |

## 10. MOD-009 — Sincronización

| Código | Requisito funcional | Prioridad |
|---|---|---|
| RF-085 | Ejecutar fetch. | P0 |
| RF-086 | Ejecutar pull. | P0 |
| RF-087 | Ejecutar push. | P0 |
| RF-088 | Consultar repositorios remotos configurados. | P0 |
| RF-089 | Incorporar repositorios remotos. | P0 |
| RF-090 | Modificar configuraciones remotas. | P1 |
| RF-091 | Eliminar configuraciones remotas. | P1 |
| RF-092 | Mostrar commits ahead y behind respecto del upstream conocido. | P0 |
| RF-093 | Configurar ramas upstream. | P0 |
| RF-094 | Detectar errores de autenticación. | P0 |
| RF-095 | Detectar errores de conectividad. | P0 |
| RF-096 | Informar el resultado de la sincronización. | P0 |
| RF-097 | Registrar la fecha de la última sincronización exitosa. | P1 |
| RF-098 | Publicar etiquetas seleccionadas. | P1 |

## 11. MOD-010 — Registro de operaciones

| Código | Requisito funcional | Prioridad |
|---|---|---|
| RF-099 | Registrar las operaciones Git ejecutadas. | P0 |
| RF-100 | Mostrar los comandos ejecutados sin exponer secretos. | P0 |
| RF-101 | Registrar resultados y códigos de salida. | P0 |
| RF-102 | Registrar errores. | P0 |
| RF-103 | Registrar fecha y hora. | P0 |
| RF-104 | Asociar operaciones con repositorios. | P0 |
| RF-105 | Consultar el historial de operaciones. | P1 |
| RF-106 | Filtrar el historial. | P1 |
| RF-107 | Abrir una terminal externa en el repositorio. | P1 |
| RF-108 | Ocultar credenciales e información sensible de los registros. | P0 |

## 12. MOD-011 — Configuración

| Código | Requisito funcional | Prioridad |
|---|---|---|
| RF-109 | Seleccionar el tema visual. | P1 |
| RF-110 | Persistir las preferencias de interfaz. | P0 |
| RF-111 | Configurar rutas predeterminadas. | P1 |
| RF-112 | Detectar la instalación de Git. | P0 |
| RF-113 | Consultar la versión instalada de Git. | P0 |
| RF-114 | Configurar la ubicación del ejecutable Git. | P1 |
| RF-115 | Configurar el editor de código externo. | P1 |
| RF-116 | Restaurar preferencias predeterminadas. | P2 |
| RF-117 | Configurar la identidad Git local del repositorio. | P1 |
| RF-118 | Consultar información de la aplicación. | P2 |

## 13. Requisitos transversales

| Código | Requisito funcional | Prioridad |
|---|---|---|
| RF-119 | Solicitar confirmación para operaciones destructivas. | P0 |
| RF-120 | Informar errores mediante mensajes comprensibles. | P0 |
| RF-121 | Mostrar el progreso de operaciones prolongadas. | P0 |
| RF-122 | Impedir operaciones simultáneas incompatibles sobre un repositorio. | P0 |
| RF-123 | Actualizar el estado del repositorio después de una operación. | P0 |
| RF-124 | Mantener aisladas las operaciones de cada repositorio. | P0 |
| RF-125 | Detectar operaciones Git pendientes de finalización. | P0 |
| RF-126 | Validar las condiciones previas de cada operación. | P0 |
| RF-127 | Permitir cancelar tareas cuando sea técnicamente seguro. | P1 |
| RF-128 | Identificar operaciones rechazadas o incompletas. | P0 |

## 14. Trazabilidad

Cada requisito deberá vincularse progresivamente con:

- Módulo responsable.
- Fase de implementación.
- Componente de software.
- Caso de prueba.
- Resultado de validación.
- Estado de implementación.

## 15. Estados de implementación

- Pendiente.
- En desarrollo.
- Implementado.
- En pruebas.
- Validado.
- Bloqueado.
- Diferido.

## 16. Control de alcance

MOD-012 queda reservado para versiones posteriores.

Los requisitos de este documento constituyen una
propuesta inicial sujeta a revisión y aprobación.

Toda modificación deberá quedar registrada mediante
el sistema de decisiones del proyecto.
