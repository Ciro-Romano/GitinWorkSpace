
# Estructura del repositorio

## Identificación

- Proyecto: Gitin WorkSpace.
- Documento: F00.10.
- Versión documental: 1.0.
- Versión objetivo: V0.1.0-alpha.
- Fecha: 26/11/2026.
- Estado: En revisión.

## 1. Objetivo

Establecer una estructura de directorios consistente,
modular y escalable que facilite el desarrollo,
mantenimiento y evolución de Gitin WorkSpace.

## 2. Estructura general

GitinWorkSpace/
├── .github/
│   └── workflows/
├── assets/
│   ├── branding/
│   └── icons/
├── backend/
│   ├── application/
│   ├── domain/
│   ├── infrastructure/
│   ├── services/
│   ├── bridge/
│   └── core/
├── frontend/
│   ├── public/
│   ├── src/
│   └── tests/
├── docs/
│   ├── 00_proyecto/
│   ├── 01_requisitos/
│   ├── 02_arquitectura/
│   ├── 03_diseno/
│   ├── 04_decisiones/
│   ├── 05_desarrollo/
│   ├── 06_pruebas/
│   └── 07_versiones/
├── scripts/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── security/
│   └── fixtures/
├── packaging/
├── .gitignore
├── .gitattributes
├── .editorconfig
├── CHANGELOG.md
├── README.md
├── pyproject.toml
└── main.py

## 3. Backend

backend/
├── __init__.py
├── application/
│   ├── dashboard/
│   ├── workspaces/
│   ├── repositories/
│   ├── changes/
│   ├── commits/
│   ├── branches/
│   ├── tags/
│   ├── stash/
│   ├── synchronization/
│   ├── operations/
│   └── settings/
├── domain/
│   ├── entities/
│   ├── enums/
│   ├── exceptions/
│   └── contracts/
├── infrastructure/
│   ├── git/
│   ├── persistence/
│   │   ├── sqlite/
│   │   ├── migrations/
│   │   └── repositories/
│   └── system/
├── services/
│   ├── git/
│   ├── security/
│   ├── tasks/
│   ├── errors/
│   └── notifications/
├── bridge/
│   ├── api.py
│   ├── contracts.py
│   └── responses.py
└── core/
    ├── config.py
    ├── constants.py
    ├── paths.py
    ├── bootstrap.py
    └── version.py

### 3.1. application

Contiene los casos de uso correspondientes a cada
módulo funcional.

Responsabilidades:

- Coordinación de operaciones.
- Aplicación de reglas funcionales.
- Validación de condiciones previas.
- Comunicación con servicios transversales.
- Normalización de resultados.

### 3.2. domain

Contiene las entidades, contratos y reglas de dominio.

No deberá depender directamente de:

- SQLite.
- pywebview.
- Componentes visuales.
- Implementaciones concretas de Git CLI.

### 3.3. infrastructure

Contiene las implementaciones relacionadas con
recursos externos.

- Ejecución de Git.
- Persistencia SQLite.
- Migraciones.
- Sistema de archivos.
- Procesos del sistema operativo.
- Integraciones con herramientas externas.

### 3.4. services

Contiene los servicios transversales compartidos
entre los módulos.

Los servicios de Git definirán las operaciones
autorizadas y su coordinación.

La infraestructura Git implementará la ejecución
de procesos y el procesamiento de resultados.

No deberá duplicarse la lógica entre ambas capas.

### 3.5. bridge

Contiene la interfaz pública entre Python y
el frontend.

Responsabilidades:

- Métodos públicos autorizados.
- Validación de solicitudes.
- Contratos de comunicación.
- Respuestas normalizadas.

### 3.6. core

Contiene la configuración central de la aplicación.

- Constantes.
- Rutas.
- Información de versión.
- Configuración general.
- Inicialización de componentes.
- Composición de dependencias.

## 4. Frontend

frontend/
├── public/
├── src/
│   ├── app/
│   │   ├── App.tsx
│   │   ├── navigation.ts
│   │   └── moduleRegistry.ts
│   ├── assets/
│   ├── components/
│   │   ├── ui/
│   │   ├── layout/
│   │   └── shared/
│   ├── modules/
│   │   ├── dashboard/
│   │   ├── workspaces/
│   │   ├── repositories/
│   │   ├── changes/
│   │   ├── commits/
│   │   ├── branches/
│   │   ├── tags/
│   │   ├── stash/
│   │   ├── synchronization/
│   │   ├── operations/
│   │   └── settings/
│   ├── hooks/
│   ├── services/
│   │   └── bridge/
│   ├── state/
│   ├── styles/
│   │   ├── tokens.css
│   │   ├── themes.css
│   │   ├── global.css
│   │   ├── layout.css
│   │   ├── components.css
│   │   └── density.css
│   ├── types/
│   ├── utils/
│   └── main.tsx
├── tests/
├── index.html
├── package.json
├── package-lock.json
├── tsconfig.json
└── vite.config.ts

### 4.1. app

Responsable de la inicialización, navegación
y registro de módulos.

### 4.2. components

Contiene componentes reutilizables.

- ui: componentes visuales básicos.
- layout: componentes estructurales.
- shared: componentes funcionales compartidos.

### 4.3. modules

Cada módulo podrá contener:

- components/
- hooks/
- services/
- styles/
- types/
- pages/

Las subcarpetas se crearán según las necesidades
reales de cada módulo.

No se generarán estructuras vacías innecesarias.

### 4.4. hooks

Contiene hooks reutilizables entre módulos.

### 4.5. services

Contiene los clientes responsables de la
comunicación con el backend.

No ejecutará comandos Git directamente.

### 4.6. state

Contiene los mecanismos de gestión de estado
compartido de la aplicación.

### 4.7. styles

Contiene el sistema de diseño centralizado.

### 4.8. types

Contiene tipos e interfaces compartidos.

### 4.9. utils

Contiene funciones auxiliares reutilizables
sin responsabilidades de negocio.

## 5. Correspondencia entre módulos

| Código | Directorio |
|---|---|
| MOD-001 | dashboard |
| MOD-002 | workspaces |
| MOD-003 | repositories |
| MOD-004 | changes |
| MOD-005 | commits |
| MOD-006 | branches |
| MOD-007 | tags |
| MOD-008 | stash |
| MOD-009 | synchronization |
| MOD-010 | operations |
| MOD-011 | settings |
| MOD-012 | integrations (futuro) |

Se mantendrá correspondencia entre los nombres
funcionales del frontend y del backend.

## 6. Pruebas

tests/
├── unit/
│   ├── application/
│   ├── domain/
│   ├── infrastructure/
│   ├── services/
│   └── bridge/
├── integration/
│   ├── git/
│   ├── persistence/
│   └── workflows/
├── security/
├── fixtures/
└── conftest.py

Las pruebas frontend se encontrarán en:

frontend/tests/

Las pruebas no deberán operar sobre repositorios
reales del usuario.

Se utilizarán directorios temporales y repositorios
Git creados específicamente para cada escenario.

## 7. Scripts

scripts/
├── development/
├── testing/
├── maintenance/
└── build/

Responsabilidades:

- Inicialización del entorno.
- Instalación de dependencias.
- Ejecución de pruebas.
- Verificación de calidad.
- Compilación.
- Generación de distribuciones.

Se priorizarán scripts compatibles con PowerShell
para la plataforma inicial.

## 8. Recursos gráficos

assets/
├── branding/
│   ├── logos/
│   └── identity/
└── icons/

Contendrá los recursos originales de identidad
visual y marca del proyecto.

Los recursos utilizados directamente por la interfaz
se integrarán en frontend/src/assets/ o frontend/public/
según corresponda.

Se evitará mantener copias manuales inconsistentes.

## 9. Distribución

packaging/
├── windows/
└── README.md

Contendrá la configuración necesaria para generar
las distribuciones de Gitin WorkSpace.

Los ejecutables y archivos compilados no deberán
registrarse en Git.

## 10. Integración continua

.github/
└── workflows/
    ├── backend-ci.yml
    └── frontend-ci.yml

La integración continua deberá contemplar:

- Pruebas backend.
- Pruebas frontend.
- Validación de tipos.
- Compilación frontend.
- Verificación de calidad.
- Pruebas de integración con Git.

La configuración se implementará progresivamente.

## 11. Archivos principales

| Archivo | Responsabilidad |
|---|---|
| main.py | Punto de entrada de la aplicación. |
| pyproject.toml | Configuración y dependencias Python. |
| README.md | Presentación general del proyecto. |
| CHANGELOG.md | Historial de cambios por versión. |
| .gitignore | Exclusiones del repositorio. |
| .gitattributes | Normalización de archivos Git. |
| .editorconfig | Convenciones básicas de edición. |

## 12. Convenciones de nomenclatura

### Python

- Archivos y módulos: snake_case.
- Funciones y variables: snake_case.
- Clases: PascalCase.
- Constantes: UPPER_CASE.
- Aplicación de PEP 8.
- Anotaciones de tipos en interfaces públicas.

### TypeScript y React

- Componentes: PascalCase.
- Funciones y variables: camelCase.
- Hooks: useNombre.
- Tipos e interfaces: PascalCase.
- Configuración de TypeScript en modo estricto.

### Documentación

- Idioma español.
- Formato Markdown.
- Nombres de archivos en snake_case.
- Codificación UTF-8.
- Identificadores documentales trazables.

### Git

- Commits en inglés.
- Rama principal: main.
- Cambios agrupados por responsabilidad.
- Commits pequeños y verificables.
- Tags de versiones mediante versionado semántico.

## 13. Dependencias entre capas

Las dependencias deberán respetar las siguientes reglas:

- El dominio no dependerá de infraestructura.
- La aplicación dependerá de contratos y reglas de dominio.
- La infraestructura implementará los contratos necesarios.
- Los servicios podrán utilizar interfaces de infraestructura.
- El Bridge accederá a casos de uso autorizados.
- El frontend accederá al backend mediante el Bridge.
- Los módulos no accederán directamente a SQLite.

Se evitarán dependencias circulares.

## 14. Archivos excluidos de Git

No deberán registrarse:

- Entornos virtuales Python.
- Dependencias node_modules.
- Archivos compilados.
- Cachés.
- Bases de datos operativas.
- Respaldos locales.
- Credenciales.
- Variables de entorno sensibles.
- Registros operativos.
- Archivos temporales.
- Ejecutables generados.

Las excepciones necesarias para pruebas deberán
documentarse expresamente.

## 15. Datos operativos

Los datos del usuario se almacenarán fuera
del repositorio de código fuente.

Ubicación propuesta:

%LOCALAPPDATA%\GitinWorkSpace\

El repositorio deberá poder clonarse e inicializarse
sin acceder a los datos operativos del desarrollador.

## 16. Creación progresiva de directorios

La estructura definida representa la organización
objetivo del proyecto.

Durante F01 se crearán únicamente los componentes
necesarios para la inicialización de la aplicación.

Las carpetas documentales vacías podrán conservarse
mediante archivos .gitkeep.

Las carpetas de código se incorporarán cuando
exista una responsabilidad concreta que implementar.

No se crearán módulos ficticios para simular
avance de desarrollo.

## 17. Decisiones arquitectónicas

| Código | Decisión propuesta |
|---|---|
| ADR-036 | Separación física entre frontend y backend. |
| ADR-037 | Organización de backend mediante capas. |
| ADR-038 | Organización funcional del frontend por módulos. |
| ADR-039 | Centralización de contratos y tipos compartidos. |
| ADR-040 | Separación de pruebas por categoría. |
| ADR-041 | Gestión de dependencias Python mediante pyproject.toml. |
| ADR-042 | Integración continua mediante GitHub Actions. |
| ADR-043 | Creación progresiva de la estructura de código. |

## 18. Control de cambios

La estructura constituye una propuesta inicial
pendiente de aprobación.

Toda modificación relevante deberá mantener
coherencia con la arquitectura tecnológica,
los módulos y los requisitos del proyecto.
