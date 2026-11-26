# Registro inicial de repositorios (F04.01–F04.06 parcial)

Estado: implementación parcial, pendiente de validación de escritorio en Windows.

- Se adelanta una parte de F04 mientras se completa F03.
- Se utiliza el espacio General existente y el esquema SQLite V1 sin migraciones.
- El diálogo nativo selecciona una carpeta; solo se admiten candidatos a repositorios convencionales con directorio `.git`, HEAD y objects. Esta inspección pasiva no valida la integridad ni la identidad del repositorio.
- No se ejecuta Git durante el registro. Los registros nuevos conservan `pending`; no se concede confianza ni se modifican archivos físicos.
- La ruta absoluta normalizada evita duplicados textuales. La identificación robusta de recursos, junctions, alias y worktrees sigue pendiente.
- El catálogo, la lista lateral, la selección y el contador del dashboard consultan SQLite. Los restantes indicadores continúan sin datos. La selección no se persiste todavía.
- Quedan pendientes el CRUD de espacios, favoritos, repositorios con gitfile, bare, validación con Git, autorización, rama, status, historial, operaciones y sus pruebas de seguridad.
- Pruebas: seis casos automatizados del catálogo; verificación adicional con repositorio temporal real. La compilación frontend y el diálogo nativo deberán verificarse localmente.
