
# Hoja de ruta de desarrollo

## Identificación

- Proyecto: Gitin WorkSpace.
- Documento: F00.12.
- Versión documental: 1.0.
- Versión objetivo: V0.1.0-alpha.
- Fecha: 26/11/2026.
- Estado: En revisión.

## 1. Objetivo

Establecer la planificación del desarrollo de
Gitin WorkSpace mediante fases incrementales,
actividades identificables y entregables verificables.

## 2. Metodología

Cada fase deberá contemplar:

1. Definición del alcance.
2. Identificación de requisitos.
3. Revisión de dependencias.
4. Implementación.
5. Pruebas específicas.
6. Pruebas de regresión.
7. Validación funcional.
8. Actualización documental.
9. Control de versiones.
10. Aprobación.

No se avanzará hacia una fase dependiente sin
validar los componentes requeridos.

## 3. F00 — Definición funcional y arquitectura

### Objetivo

Establecer la base documental, funcional y
arquitectónica del proyecto.

| Código | Actividad |
|---|---|
| F00.01 | Visión y objetivos. |
| F00.02 | Alcance funcional. |
| F00.03 | Definición de módulos. |
| F00.04 | Requisitos funcionales. |
| F00.05 | Requisitos no funcionales. |
| F00.06 | Arquitectura tecnológica. |
| F00.07 | Modelo de datos. |
| F00.08 | Diseño de interfaz. |
| F00.09 | Seguridad y operaciones Git. |
| F00.10 | Estructura del repositorio. |
| F00.11 | Estrategia de pruebas. |
| F00.12 | Hoja de ruta. |
| F00.13 | Revisión y aprobación. |

Entregable:

Documentación inicial consolidada y aprobada.

## 4. F01 — Inicialización del proyecto

### Objetivo

Construir la base técnica necesaria para iniciar
el desarrollo de la aplicación.

| Código | Actividad |
|---|---|
| F01.01 | Verificación del entorno de desarrollo. |
| F01.02 | Validación de versiones y compatibilidad. |
| F01.03 | Configuración de Git y GitHub. |
| F01.04 | Configuración de archivos del repositorio. |
| F01.05 | Inicialización del backend Python. |
| F01.06 | Inicialización del frontend React y TypeScript. |
| F01.07 | Configuración de Vite. |
| F01.08 | Integración inicial con pywebview. |
| F01.09 | Implementación del Bridge inicial. |
| F01.10 | Configuración de rutas de aplicación. |
| F01.11 | Inicialización de SQLite y migraciones. |
| F01.12 | Configuración de herramientas de calidad. |
| F01.13 | Configuración inicial de pruebas. |
| F01.14 | Configuración de integración continua. |
| F01.15 | Validación y cierre. |

Entregable:

Aplicación de escritorio ejecutable con comunicación
frontend-backend y persistencia inicial.

## 5. F02 — Interfaz gráfica y navegación

### Objetivo

Implementar la estructura visual y los mecanismos
de navegación de la aplicación.

| Código | Actividad |
|---|---|
| F02.01 | Definición de identidad visual. |
| F02.02 | Implementación de Design Tokens. |
| F02.03 | Implementación de temas. |
| F02.04 | Desarrollo de componentes básicos. |
| F02.05 | Implementación de AppShell. |
| F02.06 | Implementación de TitleBar. |
| F02.07 | Implementación de Sidebar. |
| F02.08 | Implementación de StatusBar. |
| F02.09 | Registro central de módulos. |
| F02.10 | Navegación global y contextual. |
| F02.11 | Implementación de paneles ajustables. |
| F02.12 | Diálogos y notificaciones. |
| F02.13 | Estados de carga, error y contenido vacío. |
| F02.14 | Validación de accesibilidad y dimensiones. |
| F02.15 | Validación y cierre. |

Entregable:

Interfaz estructural funcional y navegable.

## 6. F03 — Motor Git y seguridad operativa

### Objetivo

Implementar el motor central de operaciones Git
y los controles transversales de seguridad.

| Código | Actividad |
|---|---|
| F03.01 | Detección del ejecutable Git. |
| F03.02 | Validación de compatibilidad. |
| F03.03 | Ejecutor centralizado de procesos. |
| F03.04 | Catálogo de operaciones autorizadas. |
| F03.05 | Validación de argumentos. |
| F03.06 | Normalización de rutas. |
| F03.07 | Validación de referencias Git. |
| F03.08 | Interpretación de resultados. |
| F03.09 | Gestión centralizada de errores. |
| F03.10 | Gestión de tareas en segundo plano. |
| F03.11 | Control de concurrencia. |
| F03.12 | Política de confianza de repositorios. |
| F03.13 | Confirmaciones destructivas. |
| F03.14 | Sanitización de información sensible. |
| F03.15 | Registro inicial de operaciones. |
| F03.16 | Seguridad del Bridge y WebView. |
| F03.17 | Pruebas con repositorios temporales. |
| F03.18 | Validación y cierre. |

Entregable:

Motor Git operativo, centralizado y protegido
mediante controles de seguridad verificables.

## 7. F04 — Espacios de trabajo y repositorios

### Módulos

- MOD-002 — Espacios de trabajo.
- MOD-003 — Repositorios.

| Código | Actividad |
|---|---|
| F04.01 | Persistencia de espacios de trabajo. |
| F04.02 | Persistencia de repositorios. |
| F04.03 | Asociaciones entre espacios y repositorios. |
| F04.04 | Gestión de espacios de trabajo. |
| F04.05 | Registro de repositorios existentes. |
| F04.06 | Detección y validación de repositorios. |
| F04.07 | Inicialización de repositorios. |
| F04.08 | Clonación de repositorios. |
| F04.09 | Gestión de favoritos. |
| F04.10 | Selección del repositorio activo. |
| F04.11 | Consulta de información general. |
| F04.12 | Búsqueda y filtrado. |
| F04.13 | Apertura de herramientas externas. |
| F04.14 | Detección de repositorios inaccesibles. |
| F04.15 | Desvinculación y actualización de rutas. |
| F04.16 | Validación y cierre. |

Entregable:

Administración funcional de múltiples repositorios
mediante espacios de trabajo.

## 8. F05 — Cambios, diferencias y commits

### Módulos

- MOD-004 — Cambios y diferencias.
- MOD-005 — Commits.

| Código | Actividad |
|---|---|
| F05.01 | Consulta de Git status. |
| F05.02 | Clasificación de archivos modificados. |
| F05.03 | Visualización de staging area. |
| F05.04 | Operaciones stage y unstage. |
| F05.05 | Procesamiento de diferencias. |
| F05.06 | Implementación de DiffViewer. |
| F05.07 | Gestión de archivos binarios. |
| F05.08 | Descarte controlado de cambios. |
| F05.09 | Creación de commits. |
| F05.10 | Consulta del historial. |
| F05.11 | Paginación de commits. |
| F05.12 | Visualización de detalles. |
| F05.13 | Comparación de commits. |
| F05.14 | Búsquedas y filtros. |
| F05.15 | Representación gráfica del historial. |
| F05.16 | Validación y cierre. |

Entregable:

Flujo completo de consulta de cambios, staging,
creación de commits e historial.

## 9. F06 — Ramas, tags y stash

### Módulos

- MOD-006 — Ramas.
- MOD-007 — Tags.
- MOD-008 — Stash.

| Código | Actividad |
|---|---|
| F06.01 | Consulta de ramas locales y remotas. |
| F06.02 | Creación de ramas. |
| F06.03 | Cambio de rama. |
| F06.04 | Renombrado de ramas. |
| F06.05 | Eliminación controlada. |
| F06.06 | Operaciones merge. |
| F06.07 | Detección de conflictos. |
| F06.08 | Continuación y cancelación de merge. |
| F06.09 | Consulta de tags. |
| F06.10 | Creación de tags. |
| F06.11 | Eliminación controlada de tags. |
| F06.12 | Consulta de stash. |
| F06.13 | Creación de stash. |
| F06.14 | Aplicación y recuperación de stash. |
| F06.15 | Eliminación controlada de stash. |
| F06.16 | Validación y cierre. |

Entregable:

Administración funcional de ramas, etiquetas
y cambios almacenados temporalmente.

## 10. F07 — Sincronización remota

### Módulo

- MOD-009 — Sincronización.

| Código | Actividad |
|---|---|
| F07.01 | Consulta de remotos. |
| F07.02 | Creación y modificación de remotos. |
| F07.03 | Eliminación controlada de remotos. |
| F07.04 | Validación de destinos. |
| F07.05 | Integración con mecanismos de autenticación Git. |
| F07.06 | Implementación de fetch. |
| F07.07 | Implementación de pull fast-forward only. |
| F07.08 | Implementación de push no forzado. |
| F07.09 | Configuración de upstream. |
| F07.10 | Cálculo de estados ahead y behind. |
| F07.11 | Publicación de etiquetas. |
| F07.12 | Gestión de errores de sincronización. |
| F07.13 | Persistencia de metadatos. |
| F07.14 | Pruebas con remotos bare locales. |
| F07.15 | Validación y cierre. |

Entregable:

Sincronización funcional y segura con
repositorios remotos.

## 11. F08 — Dashboard y registro de operaciones

### Módulos

- MOD-001 — Dashboard.
- MOD-010 — Registro de operaciones.

| Código | Actividad |
|---|---|
| F08.01 | Consolidación de indicadores. |
| F08.02 | Estado general de repositorios. |
| F08.03 | Repositorios que requieren atención. |
| F08.04 | Indicadores de sincronización. |
| F08.05 | Repositorios recientes y favoritos. |
| F08.06 | Actividad reciente. |
| F08.07 | Panel de operaciones. |
| F08.08 | Historial de comandos sanitizados. |
| F08.09 | Detalles de operaciones. |
| F08.10 | Búsqueda y filtros. |
| F08.11 | Política de retención del historial. |
| F08.12 | Actualización de indicadores. |
| F08.13 | Validación y cierre. |

Entregable:

Supervisión centralizada de repositorios y
trazabilidad de operaciones.

El registro interno de operaciones deberá existir
desde F03. Esta fase completará su interfaz.

## 12. F09 — Configuración y personalización

### Módulo

- MOD-011 — Configuración.

| Código | Actividad |
|---|---|
| F09.01 | Persistencia de preferencias. |
| F09.02 | Configuración de temas. |
| F09.03 | Configuración de densidad visual. |
| F09.04 | Persistencia de paneles y navegación. |
| F09.05 | Configuración del ejecutable Git. |
| F09.06 | Configuración del editor externo. |
| F09.07 | Configuración de terminal externa. |
| F09.08 | Configuración de rutas predeterminadas. |
| F09.09 | Configuración de identidad Git local. |
| F09.10 | Restauración de preferencias. |
| F09.11 | Gestión de datos y respaldos. |
| F09.12 | Información de versión y licencias. |
| F09.13 | Validación y cierre. |

Entregable:

Sistema de configuración y personalización
persistente.

Las preferencias fundamentales deberán implementarse
cuando sean requeridas por las fases anteriores.

## 13. F10 — Pruebas integrales y estabilización

### Objetivo

Validar el funcionamiento completo de la aplicación
antes de su distribución.

| Código | Actividad |
|---|---|
| F10.01 | Auditoría de requisitos funcionales. |
| F10.02 | Auditoría de requisitos no funcionales. |
| F10.03 | Revisión de decisiones arquitectónicas. |
| F10.04 | Pruebas integrales backend. |
| F10.05 | Pruebas integrales frontend. |
| F10.06 | Pruebas de contratos. |
| F10.07 | Pruebas de seguridad. |
| F10.08 | Pruebas de persistencia. |
| F10.09 | Pruebas de recuperación. |
| F10.10 | Pruebas de rendimiento. |
| F10.11 | Pruebas de compatibilidad. |
| F10.12 | Validación visual completa. |
| F10.13 | Pruebas de aceptación. |
| F10.14 | Corrección de defectos. |
| F10.15 | Pruebas de regresión finales. |
| F10.16 | Validación y cierre. |

Entregable:

Versión candidata a distribución con evidencias
de cumplimiento y defectos críticos resueltos.

## 14. F11 — Distribución V0.1.0-alpha

### Objetivo

Generar la primera distribución verificable
de Gitin WorkSpace.

| Código | Actividad |
|---|---|
| F11.01 | Configuración de compilación. |
| F11.02 | Validación de PyInstaller. |
| F11.03 | Integración de recursos gráficos. |
| F11.04 | Generación del ejecutable. |
| F11.05 | Validación en entorno Windows independiente. |
| F11.06 | Verificación de persistencia local. |
| F11.07 | Documentación de instalación. |
| F11.08 | Documentación de uso inicial. |
| F11.09 | Consolidación de CHANGELOG.md. |
| F11.10 | Revisión de dependencias y licencias. |
| F11.11 | Generación del tag de versión. |
| F11.12 | Publicación de release en GitHub. |
| F11.13 | Validación y cierre. |

Entregable:

Gitin WorkSpace V0.1.0-alpha.

La distribución deberá informar las limitaciones
y funcionalidades pendientes propias de una
versión alpha.

## 15. Hitos del proyecto

| Código | Hito | Fase |
|---|---|---|
| HITO-001 | Documentación aprobada. | F00 |
| HITO-002 | Primera aplicación ejecutable. | F01 |
| HITO-003 | Interfaz estructural funcional. | F02 |
| HITO-004 | Motor Git operativo y validado. | F03 |
| HITO-005 | Administración de repositorios. | F04 |
| HITO-006 | Primer flujo completo de commit. | F05 |
| HITO-007 | Administración de ramas y versiones. | F06 |
| HITO-008 | Primera sincronización remota. | F07 |
| HITO-009 | Supervisión centralizada. | F08 |
| HITO-010 | Personalización persistente. | F09 |
| HITO-011 | Versión candidata validada. | F10 |
| HITO-012 | Primera distribución alpha. | F11 |

## 16. Estados de seguimiento

Cada fase y actividad deberá disponer de uno
de los siguientes estados:

- Pendiente.
- En desarrollo.
- Implementado.
- En pruebas.
- En revisión.
- Validado.
- Aprobado.
- Bloqueado.
- Diferido.

## 17. Medición del avance

El avance se calculará considerando las
actividades correspondientes a cada fase.

Se distinguirán:

- Avance de implementación.
- Avance de pruebas.
- Avance de validación.
- Avance documental.

La finalización de una actividad no implicará
automáticamente su aprobación.

El porcentaje de actividades completadas no
constituirá una estimación del esfuerzo restante.

## 18. Control de versiones

Rama principal:

    main

Tag previsto para la primera distribución:

    v0.1.0-alpha

Los mensajes de commits se redactarán en inglés.

Los commits deberán agrupar cambios relacionados,
verificados y documentados.

No se registrarán credenciales, datos operativos
ni archivos generados innecesariamente.

## 19. Versiones futuras

Las siguientes líneas de evolución serán evaluadas
después de validar la primera versión.

### V0.2 — Integraciones y productividad

- Integración directa con GitHub.
- Pull requests.
- Issues.
- Terminal integrada.
- Herramientas avanzadas de búsqueda.

### V0.3 — Operaciones avanzadas

- Resolución gráfica de conflictos.
- Rebase interactivo.
- Cherry-pick.
- Git worktrees.
- Submódulos.
- Operaciones avanzadas sujetas a controles de seguridad.

### V0.4 — Expansión

- Compatibilidad multiplataforma.
- Integraciones con otros proveedores.
- Extensiones.
- Automatizaciones.

Estas versiones representan líneas de evolución
tentativas y no compromisos de implementación.

## 20. Control de cambios

La hoja de ruta constituye una propuesta inicial
pendiente de aprobación.

Las modificaciones deberán considerar:

- Dependencias.
- Complejidad.
- Seguridad.
- Requisitos.
- Resultados de pruebas.
- Prioridades del proyecto.

No se establecerán fechas de entrega hasta contar
con una estimación técnica fundamentada.
