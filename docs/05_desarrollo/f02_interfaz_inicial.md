# F02 — Interfaz inicial

Estado: implementación propuesta, pendiente de validación en Windows.

## Alcance de esta entrega

- F02.01: identidad visual inicial basada en el boceto aprobado; marca provisional con icono Lucide.
- F02.02: tokens y estilos centralizados.
- F02.03: temas oscuro, claro y sistema, en memoria.
- F02.04: controles básicos y componente de estado vacío.
- F02.05–F02.10: estructura de aplicación, encabezado, navegación lateral, barra de estado, catálogo de páginas y navegación global. Navegación contextual reservada hasta seleccionar repositorios reales.
- Panel inferior desplegable. Tamaños fijos, de acuerdo con el alcance alpha revisado.

No se modifica el backend ni la base de datos. Se utiliza exclusivamente el método existente `get_app_info`. Los datos Git se presentan como desconocidos; no se simulan valores ni operaciones. La búsqueda solo navega entre secciones, no consulta repositorios. Los controles de operaciones Git y catálogo permanecen deshabilitados. La persistencia de preferencias, los diálogos, las notificaciones, la accesibilidad integral y las pruebas de componentes quedan pendientes.

## Validación local

1. Guardar una copia o commit de la implementación anterior.
2. Extraer el ZIP en la raíz del repositorio, reemplazando App.tsx e index.css.
3. En frontend: npm run lint y npm run build.
4. Desde la raíz: python main.py.
5. Comprobar las cinco vistas, la búsqueda, la barra compacta, los tres temas y el panel desplegable; comprobar conexión con el backend y ausencia de datos ficticios.

La entrega no constituye el cierre de F02.
