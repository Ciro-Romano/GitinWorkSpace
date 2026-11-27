# F10 — Perfeccionamiento inicial de interfaz y usabilidad

## Alcance

- Encabezado contextual: workspace, sección, repositorio seleccionado y estado de autorización.
- Acciones Git y herramientas externas visibles únicamente en Repositorios, con un repositorio seleccionado. Se mantienen las validaciones de confianza, conexión y tareas activas.
- Búsqueda local de secciones y repositorios del workspace activo por nombre o ruta. No consulta Git ni accede al sistema de archivos. Ordena coincidencia exacta, prefijo, nombre parcial y ruta; máximo diez resultados.
- Ctrl+K para acceder al buscador; flechas para recorrer los resultados, Enter para abrir el resultado seleccionado, Escape para cerrar. Si hay una única coincidencia, Enter desde el campo la abre directamente.
- Barra lateral desplazable, foco de teclado visible, enlace para saltar al contenido, ajustes de tamaños y desbordamiento en ventanas pequeñas. Se conservan temas, densidad y barra compacta.

## Validación realizada

- 27 pruebas Node aprobadas (22 existentes, 5 nuevas del buscador).
- Comprobación de tipos estricta del nuevo módulo de búsqueda.
- Transpilación sintáctica del AppShell y lectura de CSS mediante PostCSS.
- No se modifican backend, esquema SQLite ni dependencias.

## Validación manual pendiente (Windows / pywebview)

1. Abrir Dashboard y Configuración: no deben aparecer acciones Git del repositorio anterior.
2. Entrar a Repositorios y seleccionar dos proyectos distintos: el nombre y la autorización deben coincidir con el seleccionado; comprobar que las acciones se deshabiliten cuando corresponda.
3. Buscar una sección sin tilde y un repositorio por nombre y ruta; recorrer con flechas, Enter, Escape y Ctrl+K. Cambiar de workspace y repetir.
4. Probar con varios repositorios, nombres largos y una ventana de 1024 × 640. La barra lateral debe permitir desplazamiento, las pestañas deben mantenerse accesibles y el contenido no debe quedar cubierto.
5. Repetir en tema claro/oscuro, densidad normal/compacta y barra lateral compacta.
6. Ejecutar ESLint, build y pruebas backend/frontend. Revisar todas las pantallas antes de la distribución comercial.

Esta entrega no constituye una auditoría integral de accesibilidad ni una validación visual completa. No cambia la semántica de las operaciones Git.
