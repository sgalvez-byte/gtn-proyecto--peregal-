# Evidencias

Aquí van las evidencias de laboratorios (lab01–lab06) e hitos: capturas (PNG/JPG con nombre claro, p. ej. `lab05-stack-create.png`) y notas. El video de respaldo de la sustentación (2 min) también vive aquí.

## Hito 0 — Ficha del caso (semana 5) · 7 dic 2026

| Captura | Qué demuestra |
|---|---|
| [`hito0-01-stack-create-complete.jpg`](hito0-01-stack-create-complete.jpg) | Stack `gtn-peregal` creado con CloudFormation en us-east-1 (`CREATE_COMPLETE`) |
| [`hito0-02-stack-recursos.jpg`](hito0-02-stack-recursos.jpg) | Recursos creados por el template: bucket S3 del sitio y su política |
| [`hito0-03-stack-salidas-url.jpg`](hito0-03-stack-salidas-url.jpg) | Outputs del stack: bucket y `URLSitio` |
| [`hito0-04-sitio-responde-200.jpg`](hito0-04-sitio-responde-200.jpg) | El sitio responde `HTTP 200` desde S3 y muestra el portafolio (consulta con `curl` desde CloudShell) |

**Nota:** desplegado con `UsarCloudFront=false` porque el Learner Lab de AWS Academy bloquea `cloudfront:CreateDistribution` y `cloudfront:CreateOriginAccessControl` (403). Ver `docs/decisiones.md` #10.

## Auditoría de seguridad y costos · 7 dic 2026

| Captura | Qué demuestra |
|---|---|
| [`auditoria-01-controles-y-costo.jpg`](auditoria-01-controles-y-costo.jpg) | Controles C1–C7 de `docs/seguridad.md` verificados en CloudShell y costo real del mes en Cost Explorer (USD 0,00) |

## Pipeline Jenkins · 7 dic 2026

Jenkins corriendo en Docker en el PC del equipo (`jenkins/`), job `gtn-proyecto-peregal` conectado a este repo.

| Captura | Qué demuestra |
|---|---|
| [`jenkins-01-stage-view.jpg`](jenkins-01-stage-view.jpg) | Vista de etapas: build #2 en verde (Checkout → Validar IaC → Construir sitio → Desplegar infraestructura → Publicar en S3). El build #1 falló en el despliegue por un parámetro vacío y se corrigió en el `Jenkinsfile` |
| [`jenkins-02-build2-success.jpg`](jenkins-02-build2-success.jpg) | Final del log del build #2: `Despliegue OK en lab` · `Finished: SUCCESS` |

El log completo del build #2 muestra `cfn-lint` sin errores, `No changes to deploy. Stack gtn-peregal is up to date` y la subida del sitio con `aws s3 sync` al bucket `gtn-2026-2-peregal-sitio-lab-…`.

## Reto extra: staging y producción · 7 dic 2026

Mismo template (`iac/main.yaml`), distinto parámetro `Ambiente`, desplegados por Jenkins.

| Captura | Qué demuestra |
|---|---|
| [`ambientes-01-tres-stacks.jpg`](ambientes-01-tres-stacks.jpg) | Tres stacks `CREATE_COMPLETE` creados desde el mismo template: `gtn-peregal` (lab), `gtn-peregal-staging` y `gtn-peregal-prod` |
| [`ambientes-02-jenkins-staging-prod.jpg`](ambientes-02-jenkins-staging-prod.jpg) | Builds #6 (staging) y #7 (prod) en verde; en #7 la etapa *Aprobación a producción* quedó pausada hasta aprobar |
| [`ambientes-03-aprobacion-prod.jpg`](ambientes-03-aprobacion-prod.jpg) | El pipeline se detiene en "¿Publicar en PRODUCCIÓN?" (Publicar / Abort): nada llega a prod sin aprobación (HU-03) |
| [`ambientes-04-staging-prod-200.jpg`](ambientes-04-staging-prod-200.jpg) | Los sitios de staging y prod responden `HTTP 200` con el portafolio |

## HU-02 · Carga en menos de 2 segundos · 7 dic 2026

Medición con PageSpeed Insights (Lighthouse 13, Moto G Power emulado, **4G lenta**) sobre la URL del ambiente lab.

| Captura | Qué demuestra |
|---|---|
| [`hu02-01-pagespeed-100.jpg`](hu02-01-pagespeed-100.jpg) | Puntaje de rendimiento **100/100** en móvil |
| [`hu02-02-pagespeed-metricas.jpg`](hu02-02-pagespeed-metricas.jpg) | First Contentful Paint **0,8 s** · Largest Contentful Paint **0,8 s** · Total Blocking Time **0 ms** · CLS **0** · Speed Index 2,3 s |

El contenido principal aparece en 0,8 s (meta: < 2 s), aun con red móvil lenta y sin CDN. El Speed Index de 2,3 s corresponde a la simulación de 4G lenta; con CloudFront (caché cerca del usuario) bajaría más.

## HU-01 · Publicar un proyecto con un cambio en GitHub · 8 dic 2026

Se cambió solo `app/site/proyectos.json` (más su imagen) por Pull Request #14. Nadie tocó Jenkins ni AWS a mano.

| Captura | Qué demuestra |
|---|---|
| [`hu01-01-jenkins-build-automatico.jpg`](hu01-01-jenkins-build-automatico.jpg) | El build #11 arrancó solo: *"Ejecutado porque se detectaron cambios en el repositorio"*, con los commits del PR #14. Terminó en verde en 32 s |
| [`hu01-02-sitio-inicio.jpg`](hu01-02-sitio-inicio.jpg) | La página de inicio ya muestra el proyecto real del equipo |
| [`hu01-03-sitio-detalle.jpg`](hu01-03-sitio-detalle.jpg) | La ficha del proyecto con autores, curso y descripción, generada desde el JSON |

## HU-02a · El sitio no se cae en picos (prueba de carga) · 8 dic 2026

| Captura | Qué demuestra |
|---|---|
| [`carga-01-resultados.jpg`](carga-01-resultados.jpg) | Salida de `scripts/carga.py` ejecutado desde el contenedor de Jenkins: 1.500 peticiones con 30 usuarios (99,92 % OK) y 5.000 peticiones con 100 usuarios (100 % OK en páginas válidas; el 404 de la página inexistente es el esperado) |

Detalle e interpretación en [`docs/pruebas.md`](../docs/pruebas.md).

## HU-04 · Visitas por proyecto · 8 dic 2026

`python3 scripts/visitas.py` en CloudShell: descarga los *server access logs* del bucket de logs y cuenta las respuestas 200/304 por página.

| Captura | Qué demuestra |
|---|---|
| [`hu04-01-visitas-por-proyecto.png`](hu04-01-visitas-por-proyecto.png) | Conteo por proyecto leído de 2.393 archivos de log |

Cómo leer los números (son pruebas, no visitas reales):
- **ERP 7, asistencia QR 4, red empresarial 2:** coinciden exactamente con las visitas de prueba hechas con `curl` el 7 de dic a las páginas de ejemplo (antes de reemplazarlas por el proyecto real).
- **Portafolio académico 2.611 e inicio 2.668:** casi todo viene de la prueba de carga (`scripts/carga.py`) del 8 de dic.
