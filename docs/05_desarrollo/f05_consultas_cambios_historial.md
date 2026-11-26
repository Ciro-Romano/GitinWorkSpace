# F05 — Consultas iniciales de cambios e historial

Estado: implementación parcial, pendiente de validación Windows.

- Se habilitan Cambios e Historial para el repositorio seleccionado.
- Las consultas comparten la validación de identidad, autorización y perfil de lectura de F03.
- Cambios distingue índice y directorio de trabajo; las diferencias se consultan por ruta exacta presente en status, con pathspec literal.
- No se muestran diferencias de archivos no registrados ni conflictos; los binarios se muestran según la salida textual de Git.
- Historial: hasta 50 commits alcanzables desde HEAD; hash, autor, fecha y asunto. No hay paginación todavía.
- Git conserva el control de los datos. Sin cambios de esquema ni operaciones de escritura sobre Git.
- Límites existentes de ejecución y salida; visor de hasta 5000 líneas por diferencia.
- Se mantienen las limitaciones del perfil de confianza inicial, sin garantía de aislamiento completo. No se habilitan submódulos, worktrees vinculados ni configuraciones avanzadas no admitidas.
- Pruebas de integración: consulta de historial, varios commits, diferencias staged/unstaged, rechazo de rutas fuera del estado, área inválida, falta de confianza y archivos no registrados.
- Pendiente: validación Windows, ESLint y build completo, paginación y detalles de commits, stage/unstage, commits y registro operativo.
