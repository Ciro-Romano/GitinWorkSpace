# F10 — Optimización inicial de rendimiento

Base: entrega F09 Herramientas externas. Cambios exclusivamente frontend.

- El callback de actualización del catálogo mantiene identidad estable, evitando que el efecto de Historial se vuelva a ejecutar por renderizados no relacionados (notificaciones, preferencias, etc.). Cambiar repositorio, alcance, límite o actualizar manualmente conserva su comportamiento.
- La barra lateral memoriza el orden por favoritos y los identificadores con tareas activas.
- El visor de diferencias procesa únicamente las primeras 5.000 líneas; mantiene la numeración y avisa de truncamiento. La tabla memorizada no se reconstruye al editar el mensaje del commit si la diferencia no cambia. Se conserva el límite anterior de visualización y los límites del backend.
- Historial de operaciones: espera 300 ms antes de consultar (incluye cambios de filtros, paginación y actualización manual). Cancela temporizadores de consultas sustituidas y descarta respuestas antiguas; las solicitudes ya enviadas no se cancelan. El panel inferior consulta cada 5 segundos después de finalizar la solicitud anterior, solo si el documento está visible. Se reactiva al recuperar visibilidad; si WebView no informa ocultación, no se garantiza la pausa al minimizar. No reemplaza las protecciones de concurrencia del backend.
- Se conserva el resultado si el contenido no cambia, evitando renderizados de la tabla por sondeos idénticos.

## Validación

Node 22: 22 pruebas aprobadas (16 anteriores y 6 nuevas). Las nuevas verifican prefijo de diff, numeración, límites, búsqueda diferida, sondeo sin solapamiento y visibilidad. Sintaxis de los cinco archivos modificados y comprobación estricta de tipos de los dos módulos puros: correctas. Backend sin cambios. No se ha ejecutado el build completo ni ESLint por falta de dependencias locales del frontend; tampoco se ha medido el rendimiento interactivo en Windows. No se declara una mejora porcentual de velocidad ni una optimización integral de Git.

Validación local: ejecutar Ruff y pytest, pruebas Node, ESLint y build; abrir varios repositorios, navegar Historial mientras aparecen notificaciones, escribir en el buscador Operaciones, abrir diffs largos y alternar visibilidad del panel inferior. Próximo: auditoría de seguridad y estabilidad.
