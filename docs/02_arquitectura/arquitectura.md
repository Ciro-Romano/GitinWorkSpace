
# Arquitectura tecnológica

## Identificación

- Proyecto: Gitin WorkSpace.
- Documento: F00.06.
- Versión documental: 1.0.
- Versión objetivo: V0.1.0-alpha.
- Fecha: 26/11/2026.
- Estado: En revisión.

## 1. Objetivo

Establecer la arquitectura tecnológica y los principios
de organización interna de Gitin WorkSpace.

La arquitectura deberá garantizar modularidad,
seguridad, mantenibilidad, rendimiento y capacidad
de ampliación.

## 2. Modelo arquitectónico

Se propone una arquitectura de monolito modular
orientada a aplicaciones de escritorio.

La aplicación funcionará como una unidad distribuible,
con separación interna de responsabilidades.

No se requerirá un servidor web externo ni una
arquitectura de microservicios.

## 3. Stack tecnológico

| Componente | Tecnología |
|---|---|
| Backend | Python |
| Frontend | React |
| Lenguaje frontend | TypeScript |
| Escritorio | pywebview |
| Compilación frontend | Vite |
| Persistencia | SQLite |
| Motor Git | Git CLI |
| Comunicación | JavaScript-Python Bridge |
| Estilos | CSS y Design Tokens |
| Iconografía | Lucide |
| Pruebas backend | pytest |
| Pruebas frontend | Vitest |
| Distribución | PyInstaller, sujeto a validación |

Las versiones específicas de las dependencias serán
establecidas durante F01, previa validación de
compatibilidad.

## 4. Capas arquitectónicas

### CAP-001 — Presentación

Responsable de la interacción con el usuario.

- Páginas.
- Componentes visuales.
- Formularios.
- Navegación.
- Gestión de estados.
- Notificaciones.
- Temas y estilos.
- Visualización de resultados.

Tecnología: React y TypeScript.

### CAP-002 — Comunicación

Responsable de conectar el frontend con el backend.

- Exposición controlada de operaciones.
- Validación de solicitudes.
- Normalización de respuestas.
- Comunicación de errores.
- Gestión de contratos.
- Comunicación del progreso de tareas.

Tecnología: pywebview Bridge.

No se expondrá una interfaz genérica que permita
ejecutar comandos arbitrarios desde el frontend.

### CAP-003 — Aplicación

Responsable de coordinar los casos de uso.

- Gestión de espacios de trabajo.
- Gestión de repositorios.
- Cambios y diferencias.
- Commits.
- Ramas.
- Tags.
- Stash.
- Sincronización.
- Configuración.

Cada módulo tendrá responsabilidades delimitadas.

### CAP-004 — Dominio

Responsable de representar las entidades y reglas
funcionales del sistema.

Entidades preliminares:

- Workspace.
- Repository.
- Branch.
- Commit.
- Tag.
- Remote.
- Stash.
- Operation.
- Preferences.

Las entidades de dominio no deberán depender
directamente de componentes visuales ni de SQLite.

### CAP-005 — Infraestructura

Responsable de la interacción con recursos externos.

- Sistema de archivos.
- Git CLI.
- SQLite.
- Procesos del sistema operativo.
- Configuración local.
- Editores externos.
- Mecanismos de autenticación Git.

## 5. Servicios transversales

### SRV-001 — Motor de operaciones Git

Centralizar todas las operaciones realizadas sobre
los repositorios.

Responsabilidades:

- Detectar el ejecutable Git.
- Consultar su versión.
- Construir comandos autorizados.
- Ejecutar procesos.
- Capturar resultados.
- Interpretar códigos de salida.
- Normalizar información.
- Gestionar errores.
- Informar resultados parciales.

La ejecución utilizará argumentos estructurados
y evitará la interpretación mediante shell.

Se utilizarán formatos de salida Git adecuados
para procesamiento automatizado cuando existan.

Git será la fuente de verdad respecto del estado
de los repositorios.

### SRV-002 — Persistencia local

Administrar los datos propios de Gitin WorkSpace.

- Espacios de trabajo.
- Repositorios registrados.
- Asociaciones.
- Favoritos.
- Preferencias.
- Historial de operaciones.
- Metadatos de sincronización.

Tecnología: SQLite.

Los datos de aplicación se almacenarán en una
ubicación independiente de los repositorios
administrados.

Se implementará un mecanismo de versionado
y migración del esquema de datos.

### SRV-003 — Validación y seguridad

Centralizar las validaciones operativas.

- Validación de rutas.
- Validación de referencias Git.
- Validación de argumentos.
- Confirmación de operaciones destructivas.
- Protección de credenciales.
- Prevención de inyección de comandos.
- Verificación de condiciones previas.
- Control de operaciones autorizadas.

### SRV-004 — Gestión de errores

Centralizar el tratamiento de errores.

- Clasificación de errores.
- Normalización de excepciones.
- Mensajes comprensibles.
- Registro técnico.
- Diferenciación entre errores operativos,
  de validación y de infraestructura.
- Identificación de estados indeterminados.

### SRV-005 — Gestión de tareas y procesos

Administrar la ejecución de operaciones prolongadas.

- Tareas en segundo plano.
- Seguimiento de progreso.
- Estados de ejecución.
- Cancelación controlada.
- Gestión de concurrencia.
- Bloqueo de operaciones incompatibles.
- Liberación segura de recursos.

Las operaciones de escritura sobre un mismo
repositorio deberán ejecutarse de manera controlada.

La interfaz gráfica no deberá bloquearse mientras
se ejecutan operaciones Git.

### SRV-006 — Notificaciones internas

Comunicar eventos relevantes dentro de la aplicación.

- Operaciones exitosas.
- Errores.
- Advertencias.
- Cambios de estado.
- Finalización de tareas.
- Actualización de información.

## 6. Comunicación frontend y backend

El frontend solicitará operaciones mediante
interfaces explícitamente definidas.

Las respuestas tendrán una estructura normalizada
que permita identificar:

- Resultado.
- Datos.
- Código de error.
- Mensaje.
- Identificador de operación, cuando corresponda.

Los contratos serán definidos mediante tipos
TypeScript y modelos Python compatibles.

El frontend no accederá directamente a SQLite
ni ejecutará comandos Git.

El backend será responsable de realizar las
validaciones definitivas de cada operación.

## 7. Flujo de ejecución

1. El usuario solicita una operación.
2. El frontend valida los datos básicos.
3. El Bridge recibe la solicitud.
4. El backend valida los parámetros.
5. El servicio responsable verifica las condiciones.
6. El gestor de procesos ejecuta la operación.
7. Se obtiene y verifica el resultado.
8. Se registra la operación.
9. Se actualiza el estado del repositorio.
10. El frontend presenta el resultado.

## 8. Persistencia y fuente de verdad

SQLite almacenará exclusivamente los datos propios
de Gitin WorkSpace.

Git continuará administrando:

- Historial de commits.
- Ramas.
- Tags.
- Stash.
- Configuración de los repositorios.
- Referencias remotas.
- Directorio de trabajo.
- Staging area.

No se duplicará innecesariamente la información Git
en la base de datos de la aplicación.

Podrán utilizarse cachés temporales identificadas
como información no necesariamente actualizada.

## 9. Seguridad arquitectónica

- Ejecución sin privilegios administrativos.
- Validación obligatoria en el backend.
- Comandos Git definidos y controlados.
- Confirmación de operaciones destructivas.
- Protección de información sensible.
- Prohibición de credenciales en texto plano.
- Restricción de navegación externa en el WebView.
- Utilización de recursos frontend locales.
- Gestión de credenciales mediante mecanismos Git.
- Separación entre datos operativos y código fuente.

Se deberán evaluar los riesgos asociados a hooks,
filtros, configuraciones y ejecutables externos
utilizados por repositorios Git no confiables.

## 10. Gestión de dependencias

### Backend

- Entorno virtual independiente.
- Dependencias explícitas y versionadas.
- Organización mediante pyproject.toml.
- Procedimiento reproducible de instalación.

### Frontend

- Gestión de dependencias mediante npm.
- Archivo package.json.
- Archivo package-lock.json registrado en Git.
- Compilación mediante Vite.

No se registrarán entornos virtuales,
dependencias instaladas ni compilaciones generadas.

## 11. Principios arquitectónicos

- Separación de responsabilidades.
- Bajo acoplamiento.
- Alta cohesión.
- Independencia de proveedores remotos.
- Validación centralizada.
- Modularidad.
- Reutilización de servicios.
- Trazabilidad.
- Seguridad por diseño.
- Funcionamiento local prioritario.
- Evolución incremental.

## 12. Restricciones

- Plataforma inicial Windows 11.
- Git instalado en el sistema.
- Sin servidor remoto obligatorio.
- Sin base de datos centralizada externa.
- Sin dependencia obligatoria de GitHub.
- Sin arquitectura de microservicios.
- Sin ejecución arbitraria de comandos desde la interfaz.

## 13. Decisiones arquitectónicas

| Código | Decisión propuesta |
|---|---|
| ADR-001 | Arquitectura de monolito modular. |
| ADR-002 | Python como lenguaje backend. |
| ADR-003 | React y TypeScript como frontend. |
| ADR-004 | pywebview como integración de escritorio. |
| ADR-005 | SQLite como persistencia local. |
| ADR-006 | Git CLI como motor de operaciones. |
| ADR-007 | Bridge con contratos explícitos. |
| ADR-008 | Ejecución controlada de procesos. |
| ADR-009 | Git como fuente de verdad. |
| ADR-010 | Arquitectura local-first. |
| ADR-011 | Estilos centralizados mediante Design Tokens. |
| ADR-012 | Estrategia de pruebas automatizadas. |
| ADR-013 | Distribución mediante PyInstaller. |
| ADR-014 | Gestión centralizada de errores. |
| ADR-015 | Persistencia con migraciones versionadas. |

Todas las decisiones tendrán inicialmente
el estado Propuesta.

Cada decisión deberá documentarse y aprobarse
antes del cierre de F00.
