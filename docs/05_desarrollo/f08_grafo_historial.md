# F08 — Grafo de historial inicial

- Historial de solo lectura con orden topológico y relaciones padre-hijo de Git.
- Alcance: rama activa (ancestros de HEAD) o todas las ramas locales/remotas y tags; no se incluye refs/stash por defecto. Las referencias remotas son las almacenadas localmente.
- Límites de 50, 100 y 200 commits; detección de más resultados, repositorios superficiales y HEAD sin commit.
- Trazado SVG por carriles, indicador HEAD, distinción de merges, referencias y padres fuera de vista. El buscador resalta coincidencias sin eliminar filas ni romper conexiones. Se puede seleccionar un commit y navegar a sus padres disponibles.
- El grafo no modifica refs, índice, archivos ni configuración. Reutiliza el perfil de lectura autorizado y la exclusión de reemplazos de objetos para el log. No requiere nuevas dependencias ni migraciones.
- Para evitar consumo excesivo de pantalla, se usa la lista sin conexiones si se exceden 64 carriles. Etiquetas anotadas directas y ligeras aparecen en el commit; etiquetas anidadas pueden no mostrar su decoración.

## Validación

- Backend: 85 pruebas aprobadas en Linux (copia de pruebas con paréntesis de excepciones para Python 3.13; código distribuido conserva Python 3.14).
- Algoritmo de carriles: cinco pruebas Node, incluidas bifurcaciones, merges, padres fuera de vista y límite de anchura.
- Sintaxis TS/TSX y tipos del algoritmo de carriles comprobados con TypeScript 5.8.3. Pendientes Ruff, ESLint, build con dependencias reales y revisión visual en Windows.

Ejecutar `node --experimental-strip-types --test frontend/tests/commitGraph.test.mjs` desde la raíz (Node 22.16 o posterior compatible).
