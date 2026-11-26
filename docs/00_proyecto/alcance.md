
# Alcance funcional

## Identificación

- Proyecto: Gitin WorkSpace.
- Documento: F00.02.
- Versión documental: 1.0.
- Versión objetivo: V0.1.0-alpha.
- Fecha: 26/11/2026.
- Estado: En revisión.

## 1. Alcance general

La primera versión de Gitin WorkSpace estará orientada
a la administración centralizada de repositorios Git
locales y remotos mediante una aplicación de escritorio.

## 2. Funcionalidades incluidas

### 2.1. Dashboard

- Resumen general de repositorios.
- Estado de los proyectos.
- Cambios pendientes.
- Commits pendientes de sincronización.
- Accesos rápidos a operaciones frecuentes.

### 2.2. Espacios de trabajo

- Crear, editar y eliminar espacios de trabajo.
- Agrupar repositorios por espacio de trabajo.
- Personalizar nombres y descripciones.
- Cambiar entre espacios de trabajo.
- Organizar repositorios favoritos.

### 2.3. Repositorios

- Registrar repositorios locales existentes.
- Inicializar nuevos repositorios.
- Clonar repositorios remotos.
- Detectar repositorios en directorios seleccionados.
- Consultar información y estado de cada repositorio.
- Quitar repositorios del espacio de trabajo sin eliminar
  sus archivos físicos.
- Abrir repositorios en el explorador de archivos.
- Abrir repositorios en un editor de código externo.

### 2.4. Cambios

- Visualizar archivos modificados.
- Visualizar archivos nuevos y eliminados.
- Diferenciar archivos staged y unstaged.
- Visualizar diferencias de código.
- Incorporar y retirar archivos del staging area.
- Descartar cambios mediante confirmación explícita.

### 2.5. Commits

- Crear commits.
- Consultar el historial de commits.
- Visualizar información de cada commit.
- Consultar archivos afectados.
- Visualizar diferencias entre commits.
- Buscar y filtrar commits.

### 2.6. Ramas

- Consultar ramas locales y remotas conocidas.
- Crear ramas.
- Cambiar de rama.
- Renombrar ramas locales.
- Eliminar ramas mediante validación.
- Realizar merge.
- Detectar conflictos de integración.

### 2.7. Tags

- Consultar etiquetas existentes.
- Crear etiquetas.
- Eliminar etiquetas locales.
- Identificar versiones del proyecto.

### 2.8. Stash

- Crear stash.
- Consultar stash existentes.
- Aplicar stash.
- Recuperar y eliminar stash mediante pop.
- Eliminar stash mediante confirmación.

### 2.9. Sincronización

- Ejecutar fetch.
- Ejecutar pull.
- Ejecutar push.
- Consultar repositorios remotos.
- Configurar repositorios remotos.
- Visualizar estados ahead y behind.
- Detectar errores de sincronización.

### 2.10. Terminal y registro de operaciones

- Consultar los comandos Git ejecutados.
- Visualizar resultados y errores.
- Consultar el historial de operaciones.
- Abrir una terminal en el repositorio seleccionado.

### 2.11. Configuración

- Tema claro y oscuro.
- Preferencias de interfaz.
- Configuración de rutas.
- Configuración del ejecutable Git.
- Configuración del editor de código externo.
- Persistencia de preferencias locales.

## 3. Funcionalidades reservadas

Las siguientes funcionalidades serán evaluadas para
versiones posteriores:

- Integración directa con la API de GitHub.
- Integración con GitLab y Bitbucket.
- Administración de pull requests.
- Administración de issues.
- Resolución gráfica avanzada de conflictos.
- Rebase interactivo.
- Cherry-pick.
- Bisect.
- Administración de submódulos.
- Administración de Git worktrees.
- Terminal completamente integrada.
- Integración con inteligencia artificial.
- Sistema de extensiones.
- Sincronización de preferencias entre dispositivos.
- Compatibilidad con Linux y macOS.

## 4. Restricciones iniciales

- Plataforma inicial: Windows.
- Funcionamiento prioritariamente local.
- Git instalado como requisito del sistema.
- Independencia de proveedores remotos específicos.
- Confirmación obligatoria de operaciones destructivas.
- No almacenar credenciales en texto plano.
- No modificar repositorios sin una acción autorizada.
- No eliminar archivos físicos al quitar un repositorio
  del espacio de trabajo.

## 5. Criterios generales de aceptación

La primera versión deberá permitir:

- Administrar múltiples repositorios.
- Organizar proyectos mediante espacios de trabajo.
- Consultar estados y cambios.
- Realizar las operaciones Git fundamentales.
- Sincronizar repositorios remotos.
- Conservar las preferencias locales.
- Informar errores de manera comprensible.
- Proteger la integridad de los repositorios.
- Superar las pruebas funcionales correspondientes.

## 6. Control del alcance

Toda incorporación o modificación del alcance deberá
ser evaluada y documentada mediante el registro de
decisiones del proyecto.

Las funcionalidades incluidas en este documento
constituyen una propuesta pendiente de aprobación.
