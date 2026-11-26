
# Estrategia de pruebas

## Identificación

- Proyecto: Gitin WorkSpace.
- Documento: F00.11.
- Versión documental: 1.0.
- Versión objetivo: V0.1.0-alpha.
- Fecha: 26/11/2026.
- Estado: En revisión.

## 1. Objetivo

Establecer una estrategia de pruebas que permita
verificar la calidad, seguridad, integridad y
funcionamiento de Gitin WorkSpace durante todas
las fases de desarrollo.

## 2. Principios fundamentales

- Desarrollo acompañado de pruebas.
- Validación incremental.
- Pruebas reproducibles.
- Aislamiento de entornos.
- Independencia entre casos de prueba.
- Trazabilidad con requisitos.
- Prevención de regresiones.
- Utilización de Git real.
- Protección de los repositorios del usuario.
- Automatización progresiva.

## 3. Herramientas de prueba

| Componente | Herramienta propuesta |
|---|---|
| Backend | pytest |
| Cobertura backend | pytest-cov |
| Frontend | Vitest |
| Componentes React | React Testing Library |
| Cobertura frontend | Vitest Coverage |
| Validación TypeScript | TypeScript Compiler |
| Calidad Python | Ruff |
| Calidad frontend | ESLint |
| Integración continua | GitHub Actions |
| Validación visual desktop | Pruebas manuales |

Las versiones específicas serán definidas durante F01.

## 4. Clasificación de pruebas

| Código | Tipo |
|---|---|
| TST-001 | Pruebas unitarias. |
| TST-002 | Pruebas de integración. |
| TST-003 | Pruebas funcionales. |
| TST-004 | Pruebas de seguridad. |
| TST-005 | Pruebas de persistencia. |
| TST-006 | Pruebas de contratos. |
| TST-007 | Pruebas de interfaz. |
| TST-008 | Pruebas de rendimiento. |
| TST-009 | Pruebas de regresión. |
| TST-010 | Pruebas de recuperación. |
| TST-011 | Pruebas de compatibilidad. |
| TST-012 | Pruebas de aceptación. |

## 5. TST-001 — Pruebas unitarias

Verificar componentes individuales de manera aislada.

Áreas principales:

- Entidades de dominio.
- Validaciones.
- Construcción de argumentos Git.
- Normalización de rutas.
- Interpretación de resultados.
- Gestión de errores.
- Clasificación de operaciones.
- Sanitización de información.
- Preferencias.
- Reglas funcionales.

Se podrán utilizar mocks cuando no resulte necesario
ejecutar dependencias reales.

Los mocks no reemplazarán las pruebas de integración.

## 6. TST-002 — Pruebas de integración

Verificar la interacción entre componentes reales.

### Integración con Git

- Inicialización de repositorios.
- Consulta de estados.
- Staging y unstaging.
- Creación de commits.
- Gestión de ramas.
- Merge.
- Tags.
- Stash.
- Fetch.
- Pull.
- Push.
- Detección de conflictos.

Las pruebas utilizarán repositorios temporales
creados específicamente para cada escenario.

### Integración con SQLite

- Creación del esquema.
- Migraciones.
- Consultas.
- Transacciones.
- Integridad referencial.
- Restricciones.
- Concurrencia.
- Respaldo y recuperación.

### Integración con el sistema operativo

- Gestión de rutas.
- Detección de ejecutables.
- Ejecución de procesos.
- Directorios temporales.
- Permisos de archivos.
- Cancelación de procesos.

## 7. TST-003 — Pruebas funcionales

Verificar el cumplimiento de los requisitos funcionales.

Cada módulo deberá disponer de casos de prueba
asociados a sus requisitos RF-XXX.

Los escenarios deberán contemplar:

- Operaciones exitosas.
- Datos inválidos.
- Condiciones previas incumplidas.
- Estados excepcionales.
- Operaciones rechazadas.
- Resultados parciales.
- Recuperación posterior a errores.

## 8. TST-004 — Pruebas de seguridad

Verificar las políticas definidas en F00.09.

| Código | Escenario |
|---|---|
| SEC-001 | Inyección de comandos. |
| SEC-002 | Inyección de argumentos. |
| SEC-003 | Manipulación de rutas. |
| SEC-004 | Referencias Git inválidas. |
| SEC-005 | Operaciones no autorizadas. |
| SEC-006 | Operaciones destructivas sin confirmación. |
| SEC-007 | Confirmaciones vencidas o reutilizadas. |
| SEC-008 | Exposición de credenciales. |
| SEC-009 | Sanitización de registros. |
| SEC-010 | Acceso a métodos internos del Bridge. |
| SEC-011 | Contenido malicioso en el WebView. |
| SEC-012 | Repositorios no confiables. |
| SEC-013 | Configuraciones Git inseguras. |
| SEC-014 | Operaciones concurrentes incompatibles. |
| SEC-015 | Ejecución sobre repositorios incorrectos. |
| SEC-016 | Bloqueo de operaciones SEG-N4. |
| SEC-017 | Estado de confianza pendiente por defecto. |
| SEC-018 | Persistencia de la autorización entre sesiones. |
| SEC-019 | Bloqueo de Git en repositorios no autorizados. |
| SEC-020 | Revocación de confianza. |
| SEC-021 | Invalidación por cambio de ubicación. |
| SEC-022 | Invalidación por sustitución del repositorio. |
| SEC-023 | Independencia de confianza entre repositorios. |
| SEC-024 | Rechazo de estados de confianza inválidos. |


Las pruebas de seguridad críticas deberán aprobarse
antes de habilitar operaciones sobre repositorios reales.

## 9. TST-005 — Pruebas de persistencia

Verificar el modelo de datos definido en F00.07.

Escenarios:

- Inicialización de una base vacía.
- Aplicación de migraciones.
- Reapertura de bases existentes.
- Detección de versiones incompatibles.
- Restricciones UNIQUE.
- Integridad referencial.
- Eliminación en cascada.
- Conservación del historial operativo.
- Persistencia de preferencias.
- Fallos durante transacciones.
- Respaldos consistentes.
- Restauración controlada.

No se utilizarán bases operativas del usuario.

## 10. TST-006 — Pruebas de contratos

Verificar la comunicación entre frontend y backend.

Se deberán validar:

- Métodos públicos del Bridge.
- Parámetros obligatorios.
- Tipos de datos.
- Parámetros desconocidos.
- Estructuras de respuesta.
- Códigos de error.
- Identificadores de operaciones.
- Serialización.
- Compatibilidad entre Python y TypeScript.

Los contratos deberán mantenerse sincronizados
durante la evolución del proyecto.

## 11. TST-007 — Pruebas de interfaz

Verificar los componentes visuales y los flujos
de interacción.

### Pruebas automatizadas

- Renderizado de componentes.
- Formularios.
- Navegación.
- Filtros.
- Búsquedas.
- Estados de carga.
- Estados de error.
- Confirmaciones.
- Disponibilidad de acciones.
- Gestión del contexto activo.

### Pruebas manuales

- Funcionamiento dentro de pywebview.
- Temas visuales.
- Paneles ajustables.
- Redimensionamiento de ventanas.
- Escalado de pantalla.
- Accesibilidad.
- Navegación mediante teclado.
- Visualización de diferencias.
- Representación del grafo de commits.

La compilación exitosa del frontend no constituirá
por sí sola una validación visual.

## 12. TST-008 — Pruebas de rendimiento

Verificar los objetivos establecidos en F00.05.

| Código | Indicador | Objetivo propuesto |
|---|---|---|
| PERF-001 | Tiempo de inicio | Hasta 5 segundos |
| PERF-002 | Capacidad del catálogo | 100 repositorios |
| PERF-003 | Respuesta de interfaz | Sin bloqueos prolongados |
| PERF-004 | Historial extenso | Carga paginada |
| PERF-005 | Consumo de memoria | Estable y medible |
| PERF-006 | Operaciones simultáneas | Concurrencia controlada |
| PERF-007 | Diferencias extensas | Renderizado controlado |

El entorno de referencia deberá registrar:

- Sistema operativo.
- Procesador.
- Memoria RAM.
- Almacenamiento.
- Versión de Git.
- Versión de Python.
- Versión de Node.js.
- Tamaño de los repositorios utilizados.

Los resultados deberán ser reproducibles.

## 13. TST-009 — Pruebas de regresión

Después de modificar funcionalidades existentes
se deberán ejecutar las pruebas relacionadas.

Todo defecto corregido deberá incorporar,
cuando resulte posible, un caso de prueba que
permita detectar su reaparición.

Antes del cierre de cada fase se ejecutará
la suite consolidada correspondiente.

## 14. TST-010 — Pruebas de recuperación

Verificar el comportamiento ante interrupciones
y estados operativos incompletos.

Escenarios:

- Cierre inesperado de la aplicación.
- Interrupción de operaciones Git.
- Pérdida de conectividad.
- Repositorios desplazados.
- Repositorios eliminados externamente.
- Conflictos de merge.
- Conflictos de stash.
- Bloqueos Git existentes.
- Errores de persistencia.
- Migraciones fallidas.

La aplicación no deberá asumir que una operación
interrumpida fue revertida automáticamente.

## 15. TST-011 — Pruebas de compatibilidad

Escenarios iniciales:

- Windows 11.
- Rutas con espacios.
- Rutas con caracteres Unicode.
- Diferentes unidades de almacenamiento.
- Repositorios vacíos.
- Repositorios con historial extenso.
- Repositorios sin remoto.
- Repositorios con múltiples remotos.
- Repositorios en detached HEAD.
- Repositorios con archivos binarios.
- Repositorios con archivos ignorados.
- Repositorios con conflictos.
- Versiones de Git admitidas.

Las versiones mínimas compatibles se definirán
durante la validación tecnológica de F01.

## 16. TST-012 — Pruebas de aceptación

Verificar el funcionamiento integral de la aplicación
desde la perspectiva del usuario.

Flujo principal propuesto:

1. Iniciar Gitin WorkSpace.
2. Crear un espacio de trabajo.
3. Registrar un repositorio local de prueba.
4. Consultar su estado.
5. Detectar archivos modificados.
6. Visualizar diferencias.
7. Preparar archivos.
8. Crear un commit.
9. Crear una rama.
10. Cambiar de rama.
11. Crear una etiqueta.
12. Sincronizar con un remoto de prueba.
13. Consultar el historial de operaciones.
14. Modificar preferencias.
15. Reiniciar la aplicación.
16. Verificar la persistencia de los datos.

## 17. Entornos de prueba

| Código | Entorno |
|---|---|
| ENV-001 | Desarrollo local. |
| ENV-002 | Pruebas automatizadas locales. |
| ENV-003 | Integración continua. |
| ENV-004 | Validación funcional desktop. |
| ENV-005 | Validación de distribución. |

Cada entorno deberá mantener aislados sus datos.

No se utilizarán credenciales personales ni
repositorios productivos en las pruebas automatizadas.

## 18. Repositorios de prueba

Se implementarán fixtures capaces de generar
repositorios con diferentes estados.

| Código | Escenario |
|---|---|
| FIX-001 | Repositorio vacío. |
| FIX-002 | Repositorio con commit inicial. |
| FIX-003 | Repositorio con cambios unstaged. |
| FIX-004 | Repositorio con cambios staged. |
| FIX-005 | Repositorio con archivos untracked. |
| FIX-006 | Repositorio con múltiples ramas. |
| FIX-007 | Repositorio con tags. |
| FIX-008 | Repositorio con stash. |
| FIX-009 | Repositorio con conflictos. |
| FIX-010 | Repositorio en detached HEAD. |
| FIX-011 | Repositorio con remoto local. |
| FIX-012 | Repositorio ahead del upstream. |
| FIX-013 | Repositorio behind del upstream. |
| FIX-014 | Repositorio con historial divergente. |
| FIX-015 | Repositorio con rutas Unicode. |
| FIX-016 | Repositorio con archivos binarios. |

Los repositorios temporales deberán generarse
y eliminarse de manera controlada.

Las operaciones remotas se probarán inicialmente
mediante repositorios bare locales.

Las pruebas contra proveedores externos serán
independientes y requerirán autorización explícita.

## 19. Identificación de casos de prueba

Formato:

TC-MOD-XXX-NNN

Ejemplo:

TC-MOD-005-001

Cada caso de prueba deberá documentar:

- Identificador.
- Módulo.
- Requisito asociado.
- Objetivo.
- Precondiciones.
- Datos de entrada.
- Procedimiento.
- Resultado esperado.
- Resultado obtenido.
- Estado.
- Evidencia.

Estados admitidos:

- Pending.
- Passed.
- Failed.
- Blocked.
- Skipped.

## 20. Cobertura de pruebas

Objetivos iniciales:

| Área | Objetivo |
|---|---|
| Lógica crítica backend | 80 % de cobertura de líneas |
| Validaciones de seguridad | Todos los escenarios críticos |
| Operaciones Git autorizadas | Al menos una prueba de integración por operación |
| Requisitos P0 | Todos vinculados a casos de prueba |
| Contratos públicos | Todos los métodos implementados |
| Frontend | Cobertura progresiva por módulo |

La cobertura cuantitativa no reemplazará la
validación del comportamiento funcional.

## 21. Integración continua

GitHub Actions ejecutará progresivamente:

### Backend

- Instalación de dependencias.
- Verificación de calidad.
- Pruebas unitarias.
- Pruebas de integración.
- Pruebas de seguridad.
- Generación de cobertura.

### Frontend

- Instalación reproducible de dependencias.
- Verificación de calidad.
- Validación TypeScript.
- Pruebas automatizadas.
- Compilación de producción.

La integración continua deberá informar
claramente los fallos detectados.

Los workflows de producción utilizarán
permisos mínimos y no expondrán secretos.

## 22. Comandos de referencia

Backend:

    py -m pytest

Cobertura:

    py -m pytest --cov=backend --cov-report=term-missing

Calidad Python:

    py -m ruff check .

Frontend:

    npm run test
    npm run build

Estos comandos constituyen objetivos de configuración.

Su disponibilidad dependerá de las herramientas
y scripts implementados durante F01.

## 23. Criterios de cierre de módulos

Un módulo podrá considerarse validado cuando:

- Los requisitos asignados estén implementados.
- Las pruebas correspondientes sean exitosas.
- No existan defectos críticos abiertos.
- Las condiciones de seguridad estén verificadas.
- La documentación se encuentre actualizada.
- La compilación sea exitosa.
- La validación visual se haya realizado cuando corresponda.
- Los resultados estén documentados.

## 24. Criterios de cierre de fases

Cada fase deberá finalizar con:

1. Revisión del alcance implementado.
2. Ejecución de pruebas específicas.
3. Ejecución de pruebas de regresión.
4. Validación funcional.
5. Revisión de documentación.
6. Registro de resultados.
7. Verificación del estado Git.
8. Commit correspondiente.
9. Aprobación de la fase.

No se considerará aprobada una fase únicamente
por haber completado su implementación.

## 25. Clasificación de defectos

| Código | Severidad | Descripción |
|---|---|---|
| DEF-P0 | Crítica | Pérdida de datos, seguridad o bloqueo esencial. |
| DEF-P1 | Alta | Funcionalidad principal incorrecta. |
| DEF-P2 | Media | Funcionamiento parcial o degradado. |
| DEF-P3 | Baja | Defecto menor o visual. |

Los defectos P0 deberán bloquear la distribución.

Los defectos P1 deberán resolverse antes del cierre
del módulo, salvo excepción documentada y aprobada.

## 26. Decisiones arquitectónicas

| Código | Decisión propuesta |
|---|---|
| ADR-044 | pytest como framework de pruebas backend. |
| ADR-045 | Vitest como framework de pruebas frontend. |
| ADR-046 | Utilización de repositorios Git temporales reales. |
| ADR-047 | Aislamiento de bases de datos de prueba. |
| ADR-048 | Pruebas remotas mediante repositorios bare locales. |
| ADR-049 | Trazabilidad entre requisitos y casos de prueba. |
| ADR-050 | Pruebas de regresión obligatorias por fase. |
| ADR-051 | Validación manual de la aplicación desktop. |
| ADR-052 | Cobertura mínima propuesta del 80 % en lógica crítica. |
| ADR-053 | Bloqueo de distribución ante defectos críticos. |

## 27. Control de cambios

La estrategia de pruebas constituye una propuesta
inicial pendiente de aprobación.

Los casos de prueba específicos se desarrollarán
progresivamente junto con cada módulo.

Toda modificación deberá mantener coherencia
con los requisitos funcionales, no funcionales
y las políticas de seguridad del proyecto.
