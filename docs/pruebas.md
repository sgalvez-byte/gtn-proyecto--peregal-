# Pruebas y resultados — Equipo Peregal, caso 01

## 1. Rendimiento (HU-02)
PageSpeed Insights (Lighthouse 13), móvil emulado con 4G lenta, URL del ambiente lab.

| Métrica | Resultado | Meta |
|---|---|---|
| Puntaje de rendimiento | **100/100** | — |
| First Contentful Paint | 0,8 s | < 2 s |
| Largest Contentful Paint | 0,8 s | < 2 s |
| Total Blocking Time | 0 ms | < 200 ms |
| Cumulative Layout Shift | 0 | < 0,1 |

Evidencia: `evidencias/hu02-01-pagespeed-100.jpg`, `evidencias/hu02-02-pagespeed-metricas.jpg`.

## 2. Pruebas de carga (HU-02a)
Herramienta: [`scripts/carga.py`](../scripts/carga.py) (solo librería estándar de Python). Para cada ruta lanza N peticiones con C hilos en paralelo y mide disponibilidad, latencia promedio, p95, máxima y peticiones por segundo.

Ejecución: 8 de diciembre de 2026, desde el contenedor de Jenkins (PC en Manizales) contra el bucket del ambiente lab en us-east-1.

```bash
python3 scripts/carga.py http://gtn-2026-2-peregal-sitio-lab-841680724575.s3-website-us-east-1.amazonaws.com 300 30
python3 scripts/carga.py http://gtn-2026-2-peregal-sitio-lab-841680724575.s3-website-us-east-1.amazonaws.com 1000 100
```

### Escenario normal: 300 peticiones por ruta, 30 usuarios concurrentes
| Ruta | OK 200 | Prom (ms) | p95 (ms) | Máx (ms) | req/s |
|---|---|---|---|---|---|
| `/` | 100,0 % | 320,3 | 458,5 | 503,2 | 88,8 |
| `/proyectos/portafolio-academico-nube.html` | 100,0 % | 355,8 | 496,6 | 555,8 | 81,0 |
| `/styles.css` | 99,7 % | 1003,2 | 4951,6 | 19701,1 | 13,0 |
| `/img/portafolio-nube.png` | 100,0 % | 603,7 | 825,9 | 1156,0 | 46,9 |
| `/no-existe.html` (404 esperado) | — | 1451,3 | 5661,1 | 15298,1 | 13,6 |

**Disponibilidad en páginas válidas: 99,92 % (1.199/1.200).**

### Escenario pico: 1.000 peticiones por ruta, 100 usuarios concurrentes
| Ruta | OK 200 | Prom (ms) | p95 (ms) | Máx (ms) | req/s |
|---|---|---|---|---|---|
| `/` | 100,0 % | 1639,2 | 10980,7 | 22908,4 | 42,1 |
| `/proyectos/portafolio-academico-nube.html` | 100,0 % | 1280,7 | 5519,8 | 15334,6 | 44,9 |
| `/styles.css` | 100,0 % | 1092,9 | 4974,7 | 11718,4 | 68,2 |
| `/img/portafolio-nube.png` | 100,0 % | 2242,6 | 8143,0 | 18169,2 | 32,4 |
| `/no-existe.html` (404 esperado) | — | 1416,1 | 4870,8 | 15575,2 | 44,0 |

**Disponibilidad en páginas válidas: 100,00 % (4.000/4.000).**

### Interpretación
- No hubo caídas: con 100 usuarios simultáneos todas las páginas válidas respondieron 200, y la página inexistente respondió el 404 esperado.
- Con 30 usuarios el inicio respondió en ~0,3 s (p95 < 0,5 s).
- Con 100 usuarios la latencia subió porque el cuello de botella fue el ancho de banda del PC que generaba la carga (la imagen de 110 KB se pidió 1.300 veces), no S3, que admite miles de peticiones por segundo por prefijo.
- La única petición fallida (de 1.200) fue un tiempo de espera del cliente en `styles.css`.
- Con CloudFront (`UsarCloudFront=true`) la caché en el borde reduciría la latencia y la carga sobre S3.

Evidencia: `evidencias/carga-01-resultados.jpg`.

## 3. Publicación automática (HU-01, HU-03)
- PR #14 cambió solo `app/site/proyectos.json` y su imagen. Al hacer merge, Jenkins arrancó solo (build #11, "Ejecutado porque se detectaron cambios en el repositorio") y publicó en 32 s.
- Evidencia: `evidencias/hu01-01-jenkins-build-automatico.jpg`, `hu01-02-sitio-inicio.jpg`, `hu01-03-sitio-detalle.jpg`.

## 4. Seguridad y costos
Ver [`docs/seguridad.md`](seguridad.md) (10 de 12 controles cumplidos; los 2 restantes dependen de CloudFront/OAC, bloqueados en AWS Academy) y [`docs/costos.md`](costos.md) (real ≈ USD 0,00 frente a un objetivo de USD 3/mes).
