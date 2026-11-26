# F05 — Rediseño de Cambios

- Proyecto: GitinWorkSpace.
- Estado: implementado, pendiente de compilación y validación visual en Windows.
- Base: F05 Stage, Unstage y Commit.

## Cambios

- Listas compactas de archivos preparados y sin preparar, con filtro, casillas y acciones por archivo o selección visible.
- Acciones masivas secuenciales a través del Bridge existente: se detienen ante el primer fallo e informan las operaciones confirmadas. No son transacciones atómicas.
- Visor diff con columnas de líneas anteriores y actuales, colores de adición/eliminación y desplazamiento independiente. Se conserva el límite de 5000 líneas.
- Formulario de commit visible debajo de la lista, con mensaje y descripción opcional; conserva la revisión explícita y el token del índice. En ventanas pequeñas puede requerirse desplazamiento del área general.
- Registro de operaciones contraído inicialmente; sigue disponible para expandir.
- Sin modificaciones en el backend, base de datos, contratos del Bridge ni políticas de autorización.

## Límites y verificación

Las diferencias de archivos nuevos y conflictos siguen sin estar disponibles; los archivos nuevos pueden prepararse. No se incorpora resaltado sintáctico por lenguaje ni paneles redimensionables manualmente en esta entrega.
Se verificó la sintaxis de los tres archivos TS/TSX, la sintaxis CSS, el tipado estricto del analizador diff aislado y tres casos de numeración (cambios, archivo nuevo, múltiples hunks). No se ejecutó una compilación completa de React/Vite ni una prueba visual en Windows.

Validar localmente: `npm run lint`, `npm run build` en frontend; luego iniciar `python main.py` en la raíz y comprobar selección, filtro, diferencias, stage/unstage, revisión y cancelación de commit.
