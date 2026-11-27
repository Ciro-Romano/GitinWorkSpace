# F06 — Administración inicial de ramas

## Base

Archivo entregado por el usuario: `git archive HEAD` del commit `06b3809f842ad16e5971b56a9ec43ce1009f2e8e`. Se reconstruye el estado posterior aplicando en orden los paquetes F07 (sincronización) y F09 (identidad local) disponibles en la conversación. La entrega es acumulativa y no contiene datos de usuario, `.git`, `.venv`, `node_modules` ni `dist`.

## Alcance

- Listado de ramas locales, rama activa, commit y upstream; referencias remotas conocidas por Fetch.
- Crear una rama local a partir del HEAD actual, cambiar a una rama local, renombrar sin forzar, eliminar una rama local integrada e integrar una rama local mediante fast-forward.
- Publicar la rama activa desde la pantalla de sincronización F07, con su propia confirmación.
- Previsualización y confirmación obligatorias, con token ligado al estado del repositorio y validación repetida en el backend. Los comandos se registran en la tabla `operations` existente.

## Restricciones de seguridad

- Repositorio autorizado, HEAD simbólico con commit y directorio de trabajo limpio; no se descartan cambios ni archivos ignorados automáticamente.
- Sin hooks activos, operaciones en curso, submódulos ni opciones de merge personalizadas. La integración es exclusivamente fast-forward; si las ramas divergieron se rechaza sin iniciar un merge.
- Sin eliminación de la rama activa, `main` o `master`; se verifica que los commits de la rama eliminada estén contenidos en la rama activa, además de la validación no forzada de Git.
- Los nombres para escrituras se limitan a ASCII seguro y se validan con Git. Las colisiones de mayúsculas/minúsculas se rechazan de forma conservadora.
- Las ramas remotas se muestran en solo lectura, no se crean ramas locales de seguimiento desde esta pantalla ni se eliminan referencias en el servidor. No se admiten resolución de conflictos, rebase ni force.
- El bloqueo serializa las operaciones de esta aplicación, no otros clientes Git externos. Evitar modificaciones concurrentes externas.

## Validación

Pruebas de integración con Git real: ciclo de vida, merge fast-forward, protección de cambios, confirmación obsoleta, divergencia, nombres, confianza, referencias remotas y archivos ignorados. En Linux, 68 pruebas totales aprobadas en una copia de pruebas que adapta las cláusulas `except` de Python 3.14 a la gramática 3.13. No se modifica la versión de Python del proyecto. Sintaxis TypeScript verificada mediante transpileModule; dependencias npm no disponibles en caché, por lo que faltan lint, compilación y validación visual en el entorno Windows.
