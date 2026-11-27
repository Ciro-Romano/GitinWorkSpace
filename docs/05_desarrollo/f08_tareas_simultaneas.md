# F08 — Tareas simultáneas (primera implementación)

- Las consultas y mutaciones de repositorios autorizados comparten una reserva
  exclusiva por ruta normalizada e identidad física del directorio `.git`.
- Hasta tres reservas Git simultáneas por proceso. Un recurso ocupado o un
  límite alcanzado devuelve un error recuperable, sin encolar ni reintentar.
- La autorización y su revocación utilizan la misma reserva; las comprobaciones
  de identidad, configuración y tokens de confirmación se conservan.
- El frontend identifica las tareas por ID de repositorio, no por nombre. Una
  vista abierta durante una tarea espera su finalización antes de montarse.
  La vista que inició la tarea permanece montada mientras se siga en ella.
- La barra lateral y el estado global indican repositorios ocupados; las
  notificaciones mantienen resultados separados.
- Clonación, creación y catálogo mantienen su bloqueo anterior. El límite
  del backend incluye las consultas; no hay cancelación ni cola automática.
- El bloqueo es local al proceso. No coordina otras instancias ni Git externo;
  las operaciones conservan las protecciones de Git y la revisión previa.
- Validación: 124 pruebas Python en copia de compatibilidad 3.13, 13 pruebas
  Node, análisis sintáctico TypeScript. Pendientes Ruff, ESLint, compilación
  completa y prueba interactiva de pywebview en Windows con dos repositorios.
