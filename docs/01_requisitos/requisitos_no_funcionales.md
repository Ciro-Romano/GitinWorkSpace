# Requisitos no funcionales

## Identificación

- Proyecto: Gitin WorkSpace.
- Documento: F00.05.
- Versión documental: 1.0.
- Versión objetivo: V0.1.0-alpha.
- Fecha: 26/11/2026.
- Estado: En revisión.

## 1. Convenciones

Cada requisito no funcional tendrá un identificador
único con el formato RNF-XXX.

Prioridades:

- P0: Imprescindible.
- P1: Importante.
- P2: Complementario.

## 2. Rendimiento

| Código | Requisito | Prioridad |
|---|---|---|
| RNF-001 | Iniciar la aplicación en un máximo de 5 segundos en condiciones de referencia. | P1 |
| RNF-002 | Mantener la interfaz operativa durante procesos prolongados. | P0 |
| RNF-003 | Ejecutar operaciones Git sin bloquear el hilo de interfaz. | P0 |
| RNF-004 | Cargar historiales extensos mediante paginación. | P0 |
| RNF-005 | Limitar el consumo innecesario de memoria. | P1 |
| RNF-006 | Actualizar únicamente los componentes afectados por una operación. | P1 |
| RNF-007 | Evitar consultas Git repetitivas e innecesarias. | P1 |
| RNF-008 | Administrar al menos 100 repositorios registrados. | P1 |

## 3. Seguridad

| Código | Requisito | Prioridad |
|---|---|---|
| RNF-009 | No almacenar credenciales en texto plano. | P0 |
| RNF-010 | Validar las rutas utilizadas en operaciones Git. | P0 |
| RNF-011 | Prevenir la inyección de comandos. | P0 |
| RNF-012 | Ejecutar comandos mediante argumentos estructurados. | P0 |
| RNF-013 | Solicitar confirmación informada para operaciones destructivas. | P0 |
| RNF-014 | Evitar modificaciones no autorizadas sobre repositorios. | P0 |
| RNF-015 | Excluir credenciales y secretos de los registros. | P0 |
| RNF-016 | Utilizar los mecanismos de autenticación compatibles con Git. | P0 |
| RNF-017 | No requerir privilegios de administrador para operaciones habituales. | P0 |
| RNF-018 | Validar los datos recibidos desde la interfaz. | P0 |
| RNF-019 | Impedir operaciones destructivas forzadas por defecto. | P0 |
| RNF-020 | Restringir las operaciones del backend a interfaces autorizadas. | P0 |

## 4. Usabilidad y accesibilidad

| Código | Requisito | Prioridad |
|---|---|---|
| RNF-021 | Mantener una navegación consistente entre módulos. | P0 |
| RNF-022 | Presentar mensajes de error comprensibles. | P0 |
| RNF-023 | Identificar visualmente el repositorio activo. | P0 |
| RNF-024 | Mantener una jerarquía visual uniforme. | P1 |
| RNF-025 | Adaptar la interfaz a diferentes tamaños de ventana. | P1 |
| RNF-026 | Proporcionar temas claro y oscuro. | P1 |
| RNF-027 | Mantener indicadores visibles de operaciones en curso. | P0 |
| RNF-028 | Diferenciar visualmente acciones destructivas. | P0 |
| RNF-029 | Mantener contraste adecuado entre textos y fondos. | P1 |
| RNF-030 | Permitir navegación mediante teclado. | P1 |
| RNF-031 | No depender exclusivamente del color para comunicar estados. | P1 |
| RNF-032 | Mantener una interfaz en español con terminología Git reconocible. | P1 |

## 5. Fiabilidad e integridad

| Código | Requisito | Prioridad |
|---|---|---|
| RNF-033 | Preservar la integridad de los repositorios administrados. | P0 |
| RNF-034 | No modificar archivos sin una operación autorizada. | P0 |
| RNF-035 | Gestionar errores sin provocar cierres inesperados. | P0 |
| RNF-036 | Detectar operaciones Git incompletas. | P0 |
| RNF-037 | Evitar operaciones concurrentes incompatibles. | P0 |
| RNF-038 | Mantener la consistencia de la persistencia local. | P0 |
| RNF-039 | Recuperar las preferencias después de reiniciar la aplicación. | P0 |
| RNF-040 | Detectar cambios externos realizados sobre repositorios. | P1 |
| RNF-041 | Verificar el estado real del repositorio después de cada operación. | P0 |
| RNF-042 | Informar resultados parciales o estados indeterminados. | P0 |

## 6. Compatibilidad

| Código | Requisito | Prioridad |
|---|---|---|
| RNF-043 | Garantizar compatibilidad con Windows 11. | P0 |
| RNF-044 | Mantener compatibilidad con repositorios Git estándar. | P0 |
| RNF-045 | Admitir repositorios alojados en diferentes proveedores. | P0 |
| RNF-046 | Admitir rutas con espacios y caracteres Unicode. | P0 |
| RNF-047 | Admitir repositorios ubicados en diferentes unidades de almacenamiento. | P0 |
| RNF-048 | Mantener independencia de proveedores remotos específicos. | P0 |
| RNF-049 | Facilitar futuras adaptaciones a Linux y macOS. | P2 |
| RNF-050 | Detectar versiones de Git incompatibles. | P0 |

## 7. Mantenibilidad

| Código | Requisito | Prioridad |
|---|---|---|
| RNF-051 | Mantener una arquitectura modular. | P0 |
| RNF-052 | Separar la interfaz de la lógica operativa. | P0 |
| RNF-053 | Centralizar la ejecución de operaciones Git. | P0 |
| RNF-054 | Mantener convenciones uniformes de programación. | P0 |
| RNF-055 | Documentar las decisiones arquitectónicas. | P0 |
| RNF-056 | Evitar duplicaciones innecesarias de lógica. | P1 |
| RNF-057 | Mantener dependencias explícitas y versionadas. | P0 |
| RNF-058 | Documentar interfaces entre componentes. | P1 |
| RNF-059 | Centralizar los estilos y tokens visuales. | P1 |
| RNF-060 | Mantener trazabilidad entre requisitos, código y pruebas. | P0 |

## 8. Capacidad de prueba

| Código | Requisito | Prioridad |
|---|---|---|
| RNF-061 | Implementar pruebas unitarias para la lógica operativa. | P0 |
| RNF-062 | Implementar pruebas de integración con Git real. | P0 |
| RNF-063 | Utilizar repositorios temporales para las pruebas. | P0 |
| RNF-064 | No ejecutar pruebas sobre repositorios productivos. | P0 |
| RNF-065 | Validar escenarios de error y recuperación. | P0 |
| RNF-066 | Automatizar las pruebas repetitivas. | P1 |
| RNF-067 | Validar la interfaz gráfica. | P1 |
| RNF-068 | Registrar los resultados de las pruebas. | P0 |
| RNF-069 | Alcanzar una cobertura mínima del 80 % en la lógica crítica del backend. | P1 |

## 9. Privacidad y funcionamiento local

| Código | Requisito | Prioridad |
|---|---|---|
| RNF-070 | Permitir operaciones locales sin conexión a Internet. | P0 |
| RNF-071 | No transmitir información sin autorización. | P0 |
| RNF-072 | No recopilar telemetría por defecto. | P0 |
| RNF-073 | Mantener los datos de configuración bajo control del usuario. | P0 |
| RNF-074 | No almacenar copias innecesarias del código fuente administrado. | P0 |
| RNF-075 | Permitir eliminar el historial local de operaciones. | P1 |

## 10. Distribución y actualización

| Código | Requisito | Prioridad |
|---|---|---|
| RNF-076 | Documentar los requisitos de instalación. | P0 |
| RNF-077 | Mantener un procedimiento reproducible de compilación. | P0 |
| RNF-078 | Permitir la distribución como aplicación de escritorio. | P1 |
| RNF-079 | Conservar las preferencias durante las actualizaciones. | P1 |
| RNF-080 | Identificar claramente la versión instalada. | P0 |

## 11. Validación

Cada requisito deberá disponer de:

- Criterio de aceptación.
- Método de verificación.
- Evidencia de cumplimiento.
- Estado de implementación.
- Resultado de validación.

Los objetivos cuantitativos deberán validarse
sobre un entorno de referencia documentado.

## 12. Control de cambios

Los requisitos no funcionales constituyen una
propuesta inicial pendiente de aprobación.

Toda modificación deberá quedar documentada
mediante el registro de decisiones del proyecto.
