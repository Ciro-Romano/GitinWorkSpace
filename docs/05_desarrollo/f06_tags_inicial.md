# F06 — Tags y versiones (implementación inicial)

- Lista local de tags, diferenciando ligeros y anotados existentes; búsqueda por nombre.
- Creación de tags ligeros en HEAD o mediante hash completo de un commit. No requiere un árbol de trabajo limpio, ya que no cambia archivos ni el índice.
- Eliminación local exclusivamente, con comprobación del objeto previo mediante update-ref --no-deref.
- Publicación individual sin force, con destino HTTPS explícito y sin publicar otras referencias.
- Fetch separado de tags, atómico, sin force ni prune; ante discrepancias se rechaza la actualización.
- Confirmaciones vinculadas al repositorio, estado y destino; serialización y controles de confianza heredados; registro en SQLite sin migración.
- No se incluye creación de tags anotados/firmados, borrado remoto, GitHub Releases ni listado remoto en vivo. No se modifica el Fetch habitual.

Validación: seis pruebas de integración nuevas, total 74, con Git local y remoto bare de prueba. En Linux se adaptó únicamente la sintaxis de excepciones Python 3.14 en una copia de prueba para Python 3.13. Validar Ruff, compilación, lint, interfaz y autenticación real en Windows antes del cierre.
