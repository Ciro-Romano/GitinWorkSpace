# GitinWorkSpace — Confianza y consulta local inicial

- Estado: implementación parcial, pendiente de validación Windows.
- Alcance: F03 (seguridad y lectura inicial) y F04 (catálogo).
- Sin cambios de esquema SQLite.

Se incorpora autorización y revocación explícita por repositorio; la identidad
se comprueba mediante identificadores de directorio del sistema operativo.
La consulta usa Git status porcelain, sin comandos de escritura, con argumentos
fijos, timeout, entorno restringido y validación conservadora de configuración
local. Rechaza configuraciones no admitidas, no consulta submódulos ni realiza
sincronizaciones. El límite de salida leída es de 2 MB (el archivo temporal
puede crecer durante la ejecución). No se admite gitfile ni worktrees enlazados.

La confianza no constituye un sandbox. No se garantiza aislamiento frente a
modificaciones externas simultáneas, sustitución de ejecutables o configuraciones
maliciosas; solamente autorizar repositorios propios/conocidos. El control de
concurrencia inicial es un bloqueo global dentro del proceso y no protege frente
a otras herramientas. Quedan pendientes el motor completo, el registro de
operaciones, la validación avanzada de identidad, el historial y la revisión
integral de seguridad. No se habilita stage, commit, fetch, pull ni push.

Pruebas nuevas: seis casos en repositorios temporales y parser. Suite disponible
reconstruida a partir de los paquetes previos: 33 pruebas aprobadas en Linux.
La sintaxis TypeScript se verificó por transpilación; no se ejecutó el build ni
Ruff en este entorno. Validar localmente antes de realizar el commit.
