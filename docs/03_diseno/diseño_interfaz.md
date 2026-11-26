
# Diseño de interfaz y navegación

## Identificación

- Proyecto: Gitin WorkSpace.
- Documento: F00.08.
- Versión documental: 1.0.
- Versión objetivo: V0.1.0-alpha.
- Fecha: 26/11/2026.
- Estado: En revisión.

## 1. Objetivo

Definir la organización visual, los patrones de navegación,
los componentes y los principios de interacción de
Gitin WorkSpace.

La interfaz deberá facilitar la administración de múltiples
repositorios sin perder claridad sobre el contexto activo.

## 2. Principios de diseño

- Claridad visual.
- Productividad.
- Consistencia.
- Personalización.
- Accesibilidad.
- Navegación contextual.
- Densidad de información configurable.
- Transparencia de las operaciones Git.
- Prevención de errores operativos.

## 3. Referencias visuales

| Producto | Elemento de referencia |
|---|---|
| GitHub Desktop | Gestión de cambios y commits. |
| GitKraken | Visualización del historial y ramas. |
| Fork | Organización de operaciones Git. |
| Visual Studio Code | Distribución y paneles ajustables. |
| Sourcetree | Administración de repositorios. |

Las referencias servirán como inspiración.

Gitin WorkSpace deberá mantener una identidad visual propia.

## 4. Estructura general

| Código | Componente | Responsabilidad |
|---|---|---|
| UI-001 | AppShell | Contenedor principal. |
| UI-002 | TitleBar | Encabezado de aplicación. |
| UI-003 | Sidebar | Navegación lateral. |
| UI-004 | WorkspaceSelector | Selección de espacio de trabajo. |
| UI-005 | RepositoryHeader | Contexto del repositorio activo. |
| UI-006 | RepositoryToolbar | Acciones Git frecuentes. |
| UI-007 | ModuleNavigation | Navegación contextual. |
| UI-008 | ContentArea | Área principal de contenido. |
| UI-009 | OperationsPanel | Registro de operaciones. |
| UI-010 | StatusBar | Estado general de la aplicación. |
| UI-011 | NotificationCenter | Notificaciones y errores. |
| UI-012 | DialogManager | Diálogos y confirmaciones. |
| UI-013 | GlobalSearch | Búsqueda de repositorios y navegación. |

## 5. Navegación principal

La navegación lateral contendrá:

- Dashboard.
- Repositorios.
- Favoritos.
- Repositorios del espacio activo.
- Registro de operaciones.
- Configuración.

Los espacios de trabajo podrán seleccionarse
desde un selector global.

La barra lateral podrá compactarse y ajustar su ancho.

## 6. Navegación contextual

Al seleccionar un repositorio se habilitarán
las siguientes secciones:

| Código | Vista | Módulo |
|---|---|---|
| VIEW-001 | Resumen | MOD-003 |
| VIEW-002 | Cambios | MOD-004 |
| VIEW-003 | Historial | MOD-005 |
| VIEW-004 | Ramas | MOD-006 |
| VIEW-005 | Tags | MOD-007 |
| VIEW-006 | Stash | MOD-008 |
| VIEW-007 | Remotos | MOD-009 |

Las vistas deberán mantener el contexto
del repositorio seleccionado.

## 7. Dashboard

El Dashboard proporcionará una visión general
del espacio de trabajo activo.

### Indicadores

- Repositorios registrados.
- Repositorios sin cambios pendientes.
- Repositorios con cambios pendientes.
- Commits pendientes de publicación.
- Repositorios detrás de su upstream conocido.
- Repositorios con conflictos.
- Repositorios inaccesibles.

### Secciones

- Resumen general.
- Repositorios recientes.
- Repositorios favoritos.
- Proyectos que requieren atención.
- Actividad reciente.

Cada indicador deberá permitir acceder a los
repositorios relacionados.

El estado remoto deberá identificarse como
información conocida hasta el último fetch.

## 8. Espacios de trabajo

La interfaz permitirá:

- Crear espacios.
- Editar nombres y descripciones.
- Seleccionar colores e iconos.
- Organizar repositorios.
- Administrar favoritos.
- Cambiar el orden de visualización.
- Seleccionar el espacio activo.

Eliminar un espacio de trabajo requerirá una
confirmación cuando corresponda.

La eliminación no afectará los archivos físicos.

## 9. Vista de repositorios

La información podrá visualizarse mediante:

- Vista de tarjetas.
- Vista de tabla.
- Vista de lista compacta.

Cada repositorio podrá mostrar:

- Nombre.
- Ubicación.
- Rama activa.
- Estado del directorio de trabajo.
- Cambios pendientes.
- Estado ahead y behind.
- Última actualización del estado.
- Indicador de favorito.

Acciones disponibles:

- Abrir repositorio.
- Registrar repositorio.
- Clonar repositorio.
- Inicializar repositorio.
- Abrir ubicación.
- Abrir editor externo.
- Abrir terminal.
- Quitar del catálogo.

## 10. Vista de cambios

Distribución propuesta mediante tres paneles:

### Panel izquierdo

- Archivos modificados.
- Archivos nuevos.
- Archivos eliminados.
- Archivos staged.
- Archivos unstaged.
- Archivos con conflictos.

### Panel central

- Visualización de diferencias.
- Líneas agregadas.
- Líneas eliminadas.
- Numeración de líneas.
- Información sobre archivos binarios.
- Desplazamiento independiente.

### Panel de commit

- Resumen del commit.
- Descripción opcional.
- Cantidad de archivos preparados.
- Botón de confirmación.
- Resultado de la operación.

Se deberá permitir ajustar el tamaño de los paneles.

## 11. Vista de historial

La vista de historial contendrá:

- Grafo de commits.
- Identificador abreviado.
- Mensaje.
- Autor.
- Fecha.
- Referencias de ramas.
- Tags.
- Buscador.
- Filtros.
- Paginación o carga progresiva.

Al seleccionar un commit se mostrará:

- Identificador completo.
- Autoría.
- Mensaje completo.
- Commits padres.
- Archivos afectados.
- Diferencias de contenido.

La representación gráfica deberá mantenerse
consistente con la topología real de Git.

## 12. Vista de ramas

La interfaz organizará las ramas mediante:

- Ramas locales.
- Referencias remotas conocidas.
- Rama activa.
- Ramas integradas.
- Ramas no integradas.

Acciones principales:

- Crear.
- Cambiar.
- Renombrar.
- Eliminar.
- Merge.
- Cancelar merge.

Se deberán visualizar las advertencias y
condiciones previas de cada operación.

## 13. Vista de tags

La interfaz deberá mostrar:

- Nombre de la etiqueta.
- Commit asociado.
- Tipo de etiqueta.
- Mensaje, cuando corresponda.
- Información de autoría, cuando corresponda.

Acciones:

- Crear etiqueta.
- Consultar etiqueta.
- Eliminar etiqueta local.
- Publicar etiqueta seleccionada.

## 14. Vista de stash

La interfaz deberá mostrar:

- Identificador.
- Mensaje.
- Fecha.
- Referencia de origen.
- Cambios almacenados.

Acciones:

- Crear stash.
- Aplicar.
- Pop.
- Drop.
- Consultar diferencias.

## 15. Vista de remotos

La interfaz permitirá consultar:

- Nombre del remoto.
- URL de fetch.
- URL de push.
- Rama upstream.
- Estado de sincronización conocido.
- Última operación de sincronización.

Acciones:

- Agregar remoto.
- Editar remoto.
- Eliminar remoto.
- Fetch.
- Pull.
- Push.
- Configurar upstream.

Las URL deberán visualizarse sin exponer credenciales.

## 16. Barra de acciones Git

El encabezado del repositorio incluirá:

- Selector de ramas.
- Fetch.
- Pull.
- Push.
- Actualizar estado.
- Abrir editor.
- Abrir terminal.

La disponibilidad de cada acción dependerá
del estado real del repositorio.

Las acciones incompatibles deberán permanecer
deshabilitadas durante operaciones en curso.

## 17. Registro de operaciones

Se propone un panel inferior desplegable.

El panel mostrará:

- Fecha y hora.
- Repositorio.
- Operación.
- Comando sanitizado.
- Estado.
- Duración.
- Código de salida.
- Mensaje de resultado.

El usuario podrá:

- Expandir y contraer el panel.
- Ajustar su altura.
- Filtrar operaciones.
- Consultar detalles.
- Copiar información no sensible.

Este panel no constituirá una terminal interactiva.

## 18. Barra de estado

La barra inferior mostrará:

- Disponibilidad de Git.
- Rama activa.
- Estado del repositorio.
- Estado de sincronización conocido.
- Operaciones en ejecución.
- Versión de Gitin WorkSpace.

## 19. Configuración

Se organizará mediante las siguientes categorías:

### Apariencia

- Tema claro.
- Tema oscuro.
- Tema del sistema.
- Densidad visual.
- Tamaño de interfaz.
- Barra lateral compacta.

### Espacios de trabajo

- Espacio predeterminado.
- Restauración del último espacio activo.
- Preferencias de visualización.

### Git

- Ejecutable.
- Versión instalada.
- Identidad Git local del repositorio.
- Configuración operativa admitida.

### Integraciones

- Editor de código externo.
- Terminal externa.
- Rutas predeterminadas.

### Datos

- Ubicación de datos.
- Retención del historial.
- Respaldo.
- Restauración.

### Acerca de

- Versión.
- Información técnica.
- Dependencias.
- Licencias aplicables.

## 20. Sistema de diseño

Los estilos deberán centralizarse mediante Design Tokens.

Categorías:

- Colores.
- Tipografía.
- Espaciado.
- Bordes.
- Sombras.
- Elevación.
- Dimensiones.
- Estados interactivos.
- Transiciones.
- Densidad.

Los componentes no deberán definir valores visuales
arbitrarios cuando exista un token equivalente.

## 21. Estados visuales

| Estado | Identificación propuesta |
|---|---|
| Sin cambios pendientes | Verde |
| Cambios pendientes | Ámbar |
| Sincronización en curso | Azul |
| Error | Rojo |
| Conflicto | Rojo |
| Información | Azul |
| Inactivo o desconocido | Gris |
| Favorito | Estrella |

Los estados deberán acompañarse de iconos
o etiquetas textuales.

No se dependerá exclusivamente del color.

## 22. Componentes reutilizables

| Código | Componente |
|---|---|
| CMP-001 | Button |
| CMP-002 | IconButton |
| CMP-003 | Input |
| CMP-004 | Select |
| CMP-005 | Checkbox |
| CMP-006 | Switch |
| CMP-007 | Badge |
| CMP-008 | Tooltip |
| CMP-009 | Modal |
| CMP-010 | ConfirmDialog |
| CMP-011 | Tabs |
| CMP-012 | DataTable |
| CMP-013 | Card |
| CMP-014 | EmptyState |
| CMP-015 | LoadingState |
| CMP-016 | ErrorState |
| CMP-017 | ProgressBar |
| CMP-018 | ContextMenu |
| CMP-019 | SplitPanel |
| CMP-020 | DiffViewer |
| CMP-021 | CommitGraph |
| CMP-022 | RepositoryCard |
| CMP-023 | FileTree |
| CMP-024 | Toast |
| CMP-025 | SearchInput |

## 23. Dimensiones de referencia

Valores iniciales propuestos:

- Ventana inicial: 1440 x 900.
- Ventana mínima: 1024 x 640.
- Sidebar expandida: 260 px.
- Sidebar compacta: 56 px.
- Barra de estado: 24 px.
- Encabezado principal: 48 px.

Las dimensiones deberán adaptarse al escalado
de pantalla y a las preferencias del usuario.

## 24. Accesibilidad

- Navegación mediante teclado.
- Indicadores de foco visibles.
- Contraste adecuado.
- Etiquetas accesibles.
- Textos alternativos cuando corresponda.
- Información complementaria mediante tooltips.
- Confirmaciones comprensibles.
- Compatibilidad con escalado de pantalla.

## 25. Seguridad de interacción

Las operaciones destructivas deberán incluir:

- Repositorio afectado.
- Operación solicitada.
- Elementos afectados.
- Advertencia sobre consecuencias.
- Confirmación explícita.
- Posibilidad de cancelar.

La interfaz no deberá presentar como exitosa
una operación hasta verificar su resultado.

## 26. Persistencia visual

La aplicación conservará:

- Tema seleccionado.
- Densidad.
- Tamaño de paneles.
- Estado de la barra lateral.
- Último espacio activo.
- Último repositorio seleccionado.
- Preferencias de visualización.

La persistencia deberá respetar el modelo
de datos definido en F00.07.

## 27. Decisiones de diseño

| Código | Decisión propuesta |
|---|---|
| MC-001 | Organización mediante espacios de trabajo. |
| MC-002 | Navegación lateral global. |
| MC-003 | Navegación contextual por repositorio. |
| MC-004 | Panel inferior de operaciones desplegable. |
| MC-005 | Paneles ajustables. |
| MC-006 | Temas claro, oscuro y del sistema. |
| MC-007 | Densidad visual configurable. |
| MC-008 | Estados mediante iconos, colores y textos. |
| MC-009 | Confirmaciones destructivas contextualizadas. |
| MC-010 | Persistencia de preferencias visuales. |
| MC-011 | Visualización de repositorios configurable. |
| MC-012 | Grafo de commits en el historial. |

## 28. Control de cambios

El diseño constituye una propuesta inicial.

Los prototipos visuales y las validaciones de interfaz
se realizarán antes de consolidar los componentes.

Toda modificación relevante deberá quedar registrada
en la documentación de decisiones del proyecto.

