# Backlog — Historias de usuario (caso 01)

Actores: **Directora del programa** (publica contenido) · **Estudiante visitante** · **Egresado interesado**

| ID | Historia | Criterios de aceptación | Hito | Cómo se demuestra |
|---|---|---|---|---|
| HU-01 | Como directora, quiero publicar un proyecto con fotos y descripción sin ayuda técnica, para mantener el sitio vivo. | Dado que la directora edita `app/site/proyectos.json` en GitHub y sube una foto a `img/`, cuando su cambio se aprueba, entonces el proyecto aparece en el sitio sin que nadie toque AWS. | Sem 11–12 | Video/captura del cambio en GitHub y del sitio actualizado |
| HU-01a | Como directora, quiero una guía corta de cómo agregar un proyecto, para no depender del equipo. | Dado el README, cuando la directora lo sigue, entonces publica en menos de 10 minutos. | Sem 11–12 | Sección "Cómo publicar un proyecto" |
| HU-02 | Como visitante, quiero cargar cualquier página en menos de 2 segundos desde cualquier ciudad, para no abandonar el sitio. | Dado CloudFront con caché y compresión, cuando se mide con PageSpeed/DevTools, entonces la carga es < 2 s. | Sem 6–7 | Captura de PageSpeed Insights |
| HU-02a | Como directora, quiero que el sitio no se caiga en época de entregas, para no perder visitas. | Dado un pico de visitas, cuando el tráfico sube, entonces el sitio responde (CloudFront escala solo). | Sem 9–10 | Prueba de carga simple + justificación en decisiones |
| HU-03 | Como directora, quiero que cada cambio quede versionado y se publique solo al aprobarse, para evitar errores en producción. | Dado un cambio en una rama, cuando se abre un PR, entonces no se publica hasta que se aprueba y se hace merge a `main`; en `prod` Jenkins pide aprobación manual. | Sem 11–12 | Historial de PRs + etapa "Aprobación" en Jenkins |
| HU-04 | Como directora, quiero ver cuántas visitas recibe cada proyecto, para decidir qué promover. | Dado que cada proyecto tiene su página `proyectos/<id>.html`, cuando se consultan las visitas (CloudFront → Reports → Popular objects, o sin CloudFront `python3 scripts/visitas.py` sobre los access logs de S3), entonces se ve el número de visitas por proyecto. | Sem 13–14 | Captura del reporte |
| HU-05 (no funcional) | Como dirección, quiero que el sitio cueste ≤ USD 3/mes, para que sea sostenible sin presupuesto. | Dado el stack desplegado, cuando se revisa Cost Explorer por tag `Equipo=peregal`, entonces el costo mensual es ≤ USD 3. | Sem 13–14 | `docs/costos.md` con real vs. estimado |
| HU-06 (no funcional) | Como dirección, quiero que el sitio use HTTPS, para dar confianza a los visitantes. | Dado cualquier URL `http://`, cuando se abre, entonces redirige a `https://`. | Sem 6–7 | Captura del candado / curl -I |
| HU-07 (reto) | Como equipo, queremos staging y producción con el mismo template, para probar antes de publicar. | Dado `main.yaml`, cuando se despliega con `Ambiente=staging` y `Ambiente=prod`, entonces existen dos sitios independientes. | Sem 11–12 | Dos stacks en CloudFormation |

> Cada fila se crea como issue en el repo con la plantilla *Historia de usuario* (título `HU-XX`) y se cierra con el PR que la implementa.

## Cómo publicar un proyecto (guía para la directora)
1. En GitHub, abrir `app/site/img/` → **Add file → Upload files** → subir la foto (JPG/PNG, idealmente < 500 KB).
2. Abrir `app/site/proyectos.json` → ícono del lápiz ✏️.
3. Copiar un bloque `{ ... }` de un proyecto, pegarlo después de la última `},` y cambiar `id` (único, solo minúsculas, números y guiones), `titulo`, `autores`, `resumen`, `descripcion` e `imagen` (`img/nombre-de-la-foto.jpg`).
4. Abajo elegir **"Create a new branch and start a pull request"** → **Propose changes**.
5. Cuando el equipo aprueba y hace *merge*, Jenkins publica el sitio automáticamente.
