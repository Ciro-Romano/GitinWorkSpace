# Definición de módulos

## Identificación

- Proyecto: Gitin WorkSpace.
- Documento: F00.03.
- Versión documental: 1.0.
- Fecha: 26/11/2026.
- Estado: En revisión.

## 1. Catálogo de módulos

| Código | Módulo | Prioridad |
|---|---|---|
| MOD-001 | Dashboard | Alta |
| MOD-002 | Espacios de trabajo | Crítica |
| MOD-003 | Repositorios | Crítica |
| MOD-004 | Cambios y diferencias | Crítica |
| MOD-005 | Commits | Crítica |
| MOD-006 | Ramas | Alta |
| MOD-007 | Tags | Media |
| MOD-008 | Stash | Media |
| MOD-009 | Sincronización | Crítica |
| MOD-010 | Registro de operaciones | Alta |
| MOD-011 | Configuración | Alta |
| MOD-012 | Integraciones externas | Futura |

## 2. Responsabilidades funcionales

### MOD-001 — Dashboard

Centralizar la información general del espacio de trabajo.

- Indicadores generales.
- Estado de los repositorios.
- Cambios pendientes.
- Estado de sincronización conocido.
- Actividad reciente.
- Accesos rápidos.

### MOD-002 — Espacios de trabajo

Organizar los repositorios en agrupaciones lógicas.

- Creación y edición de espacios.
- Asociación de repositorios.
- Organización y clasificación.
- Repositorios favoritos.
- Selección del espacio activo.

### MOD-003 — Repositorios

Administrar los repositorios registrados.

- Registro de repositorios existentes.
- Inicialización de repositorios.
- Clonación.
- Detección de repositorios.
- Validación de rutas.
- Consulta de información Git.
- Acceso mediante herramientas externas.

### MOD-004 — Cambios y diferencias

Administrar los cambios del directorio de trabajo.

- Estado de archivos.
- Visualización de diferencias.
- Staging y unstaging.
- Archivos nuevos, modificados y eliminados.
- Descarte controlado de cambios.

### MOD-005 — Commits

Administrar el historial de versiones.

- Creación de commits.
- Historial de commits.
- Información de autoría.
- Archivos afectados.
- Comparación de commits.
- Búsqueda y filtrado.

### MOD-006 — Ramas

Administrar las ramas de los repositorios.

- Listado de ramas.
- Creación de ramas.
- Cambio de rama.
- Renombrado.
- Eliminación controlada.
- Merge.
- Detección de conflictos.

### MOD-007 — Tags

Administrar las etiquetas de versiones.

- Listado de etiquetas.
- Creación de etiquetas.
- Eliminación controlada.
- Asociación con commits.
- Identificación de versiones.

### MOD-008 — Stash

Administrar cambios almacenados temporalmente.

- Creación de stash.
- Consulta de stash existentes.
- Aplicación de stash.
- Recuperación mediante pop.
- Eliminación mediante drop.

### MOD-009 — Sincronización

Administrar la comunicación con repositorios remotos.

- Fetch.
- Pull.
- Push.
- Configuración de remotos.
- Estado ahead y behind.
- Detección de errores.
- Gestión de ramas upstream.

### MOD-010 — Registro de operaciones

Proporcionar trazabilidad sobre las operaciones ejecutadas.

- Historial de comandos Git.
- Registro de resultados.
- Registro de errores.
- Fecha y hora de ejecución.
- Repositorio asociado.
- Apertura de terminal externa.
- Protección de información sensible en los registros.

### MOD-011 — Configuración

Administrar las preferencias de la aplicación.

- Temas visuales.
- Preferencias de interfaz.
- Rutas predeterminadas.
- Configuración de Git.
- Configuración del editor externo.
- Persistencia de preferencias.

### MOD-012 — Integraciones externas

Ampliar las capacidades mediante servicios externos.

- GitHub.
- GitLab.
- Bitbucket.
- Pull requests.
- Issues.

Este módulo queda reservado para versiones posteriores.

## 3. Servicios transversales

Los siguientes servicios serán compartidos por los módulos:

| Código | Servicio |
|---|---|
| SRV-001 | Motor de operaciones Git |
| SRV-002 | Persistencia local |
| SRV-003 | Validación y seguridad |
| SRV-004 | Gestión de errores |
| SRV-005 | Gestión de tareas y procesos |
| SRV-006 | Notificaciones internas |

La arquitectura e implementación de estos servicios
serán definidas en F00.06.

## 4. Principios de modularidad

- Responsabilidades claramente delimitadas.
- Bajo acoplamiento entre módulos.
- Reutilización de servicios comunes.
- Separación entre interfaz y lógica operativa.
- Pruebas independientes por módulo.
- Comunicación mediante interfaces definidas.
- Implementación incremental.

## 5. Control de cambios

La incorporación, eliminación o modificación de módulos
deberá quedar registrada en la documentación de decisiones.
