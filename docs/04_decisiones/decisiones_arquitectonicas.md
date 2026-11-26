# Registro de decisiones arquitectónicas

- Fecha: 26/11/2026.
- Estado: Propuesta consolidada a partir de documentos F00.
- Las decisiones no han sido aprobadas. Las alternativas, consecuencias y evidencias de aceptación deberán completarse donde corresponda.

| ID | Decisión original | Documento fuente (relativo a docs/) | Estado |
|---|---|---|---|
| ADR-001 | Arquitectura de monolito modular. | 02_arquitectura/arquitectura.md | Propuesta |
| ADR-002 | Python como lenguaje backend. | 02_arquitectura/arquitectura.md | Propuesta |
| ADR-003 | React y TypeScript como frontend. | 02_arquitectura/arquitectura.md | Propuesta |
| ADR-004 | pywebview como integración de escritorio. | 02_arquitectura/arquitectura.md | Propuesta |
| ADR-005 | SQLite como persistencia local. | 02_arquitectura/arquitectura.md | Propuesta |
| ADR-006 | Git CLI como motor de operaciones. | 02_arquitectura/arquitectura.md | Propuesta |
| ADR-007 | Bridge con contratos explícitos. | 02_arquitectura/arquitectura.md | Propuesta |
| ADR-008 | Ejecución controlada de procesos. | 02_arquitectura/arquitectura.md | Propuesta |
| ADR-009 | Git como fuente de verdad. | 02_arquitectura/arquitectura.md | Propuesta |
| ADR-010 | Arquitectura local-first. | 02_arquitectura/arquitectura.md | Propuesta |
| ADR-011 | Estilos centralizados mediante Design Tokens. | 02_arquitectura/arquitectura.md | Propuesta |
| ADR-012 | Estrategia de pruebas automatizadas. | 02_arquitectura/arquitectura.md | Propuesta |
| ADR-013 | Distribución mediante PyInstaller. | 02_arquitectura/arquitectura.md | Propuesta |
| ADR-014 | Gestión centralizada de errores. | 02_arquitectura/arquitectura.md | Propuesta |
| ADR-015 | Persistencia con migraciones versionadas. | 02_arquitectura/arquitectura.md | Propuesta |
| ADR-016 | Almacenar únicamente datos propios de la aplicación. | 02_arquitectura/modelo_datos.md | Propuesta |
| ADR-017 | Relación muchos a muchos entre espacios y repositorios. | 02_arquitectura/modelo_datos.md | Propuesta |
| ADR-018 | Utilizar LOCALAPPDATA para la persistencia. | 02_arquitectura/modelo_datos.md | Propuesta |
| ADR-019 | Utilizar fechas ISO 8601 en UTC. | 02_arquitectura/modelo_datos.md | Propuesta |
| ADR-020 | Preservar el historial al quitar repositorios. | 02_arquitectura/modelo_datos.md | Propuesta |
| ADR-021 | Utilizar SQLite en modo WAL. | 02_arquitectura/modelo_datos.md | Propuesta |
| ADR-022 | Almacenar preferencias mediante claves y valores JSON. | 02_arquitectura/modelo_datos.md | Propuesta |
| ADR-023 | Respaldar la base antes de migraciones estructurales. | 02_arquitectura/modelo_datos.md | Propuesta |
| ADR-024 | Catálogo cerrado de operaciones Git. | 02_arquitectura/seguridad.md | Propuesta |
| ADR-025 | Clasificación de operaciones por riesgo. | 02_arquitectura/seguridad.md | Propuesta |
| ADR-026 | Validación obligatoria en el backend. | 02_arquitectura/seguridad.md | Propuesta |
| ADR-027 | Confirmaciones destructivas específicas. | 02_arquitectura/seguridad.md | Propuesta |
| ADR-028 | Autenticación delegada en mecanismos Git. | 02_arquitectura/seguridad.md | Propuesta |
| ADR-029 | Bloqueo de operaciones Git incompatibles. | 02_arquitectura/seguridad.md | Propuesta |
| ADR-030 | Política de confianza de repositorios. | 02_arquitectura/seguridad.md | Propuesta |
| ADR-031 | Restricción del Bridge y WebView. | 02_arquitectura/seguridad.md | Propuesta |
| ADR-032 | Pull mediante fast-forward only por defecto. | 02_arquitectura/seguridad.md | Propuesta |
| ADR-033 | Verificación posterior a cada operación. | 02_arquitectura/seguridad.md | Propuesta |
| ADR-034 | Registro de operaciones sanitizado. | 02_arquitectura/seguridad.md | Propuesta |
| ADR-035 | Exclusión de operaciones forzadas en V0.1. | 02_arquitectura/seguridad.md | Propuesta |
| ADR-036 | Separación física entre frontend y backend. | 02_arquitectura/estructura_repositorio.md | Propuesta |
| ADR-037 | Organización de backend mediante capas. | 02_arquitectura/estructura_repositorio.md | Propuesta |
| ADR-038 | Organización funcional del frontend por módulos. | 02_arquitectura/estructura_repositorio.md | Propuesta |
| ADR-039 | Centralización de contratos y tipos compartidos. | 02_arquitectura/estructura_repositorio.md | Propuesta |
| ADR-040 | Separación de pruebas por categoría. | 02_arquitectura/estructura_repositorio.md | Propuesta |
| ADR-041 | Gestión de dependencias Python mediante pyproject.toml. | 02_arquitectura/estructura_repositorio.md | Propuesta |
| ADR-042 | Integración continua mediante GitHub Actions. | 02_arquitectura/estructura_repositorio.md | Propuesta |
| ADR-043 | Creación progresiva de la estructura de código. | 02_arquitectura/estructura_repositorio.md | Propuesta |
| ADR-044 | pytest como framework de pruebas backend. | 06_pruebas/estrategia_pruebas.md | Propuesta |
| ADR-045 | Vitest como framework de pruebas frontend. | 06_pruebas/estrategia_pruebas.md | Propuesta |
| ADR-046 | Utilización de repositorios Git temporales reales. | 06_pruebas/estrategia_pruebas.md | Propuesta |
| ADR-047 | Aislamiento de bases de datos de prueba. | 06_pruebas/estrategia_pruebas.md | Propuesta |
| ADR-048 | Pruebas remotas mediante repositorios bare locales. | 06_pruebas/estrategia_pruebas.md | Propuesta |
| ADR-049 | Trazabilidad entre requisitos y casos de prueba. | 06_pruebas/estrategia_pruebas.md | Propuesta |
| ADR-050 | Pruebas de regresión obligatorias por fase. | 06_pruebas/estrategia_pruebas.md | Propuesta |
| ADR-051 | Validación manual de la aplicación desktop. | 06_pruebas/estrategia_pruebas.md | Propuesta |
| ADR-052 | Cobertura mínima propuesta del 80 % en lógica crítica. | 06_pruebas/estrategia_pruebas.md | Propuesta |
| ADR-053 | Bloqueo de distribución ante defectos críticos. | 06_pruebas/estrategia_pruebas.md | Propuesta |
