# Costos (FinOps) — Equipo Peregal, caso 01

**Presupuesto objetivo del enunciado:** ≤ **USD 3/mes**
**Región:** us-east-1 · **Precios de referencia:** lista pública de AWS (verificar en la [AWS Pricing Calculator](https://calculator.aws/))

## Escenario supuesto
| Variable | Valor |
|---|---|
| Visitas al mes | 10.000 (con picos en época de entregas) |
| Páginas por visita | 3 |
| Peso promedio por visita | 2 MB (HTML + CSS + fotos optimizadas) |
| Tamaño total del sitio en S3 | 0,5 GB (con versiones) |
| Publicaciones al mes | ~20 despliegues de Jenkins |
| Logs guardados | 30 días |

## Estimado vs. real
| Concepto | Cálculo | Estimado (USD/mes) | Real (USD/mes) | Diferencia y causa |
|---|---|---|---|---|
| S3 almacenamiento (sitio) | 0,5 GB × 0,023 | 0,012 | _pendiente_ | |
| S3 peticiones PUT/LIST (despliegues) | ~2.000 × 0,005/1.000 | 0,010 | _pendiente_ | |
| S3 peticiones GET (CloudFront → S3, solo fallos de caché) | ~5.000 × 0,0004/1.000 | 0,002 | _pendiente_ | |
| S3 almacenamiento (logs) | ~0,1 GB × 0,023 | 0,002 | _pendiente_ | |
| CloudFront transferencia | 20 GB (capa gratuita permanente: 1 TB/mes) | 0,00 | _pendiente_ | |
| CloudFront peticiones | 30.000 (capa gratuita: 10 M/mes) | 0,00 | _pendiente_ | |
| CloudFront invalidaciones | 20 (primeras 1.000 rutas gratis) | 0,00 | _pendiente_ | |
| Certificado HTTPS (ACM / certificado de CloudFront) | Certificados públicos sin costo | 0,00 | _pendiente_ | |
| Jenkins | Corre en el PC del equipo (0 EC2) | 0,00 | _pendiente_ | |
| **Total** | | **≈ 0,03 – 0,05** | _pendiente_ | |

> Opcional: un dominio propio en Route 53 sumaría USD 0,50/mes (zona hospedada) + el registro del dominio. Aún así queda bajo el objetivo.

## Optimizaciones aplicadas
- **0 servidores:** sitio estático en S3 + CloudFront en vez de WordPress en EC2 (una t3.micro sola ya costaría ~USD 7–8/mes).
- **Caché en CloudFront** (política *CachingOptimized* + `Cache-Control` largo en imágenes/CSS): casi todas las visitas se atienden desde la CDN y no llegan a S3.
- **PriceClass_100:** solo los puntos de presencia más baratos (Colombia se atiende desde Miami, con buena latencia).
- **Compresión** gzip/brotli activada en CloudFront: menos GB transferidos.
- **Ciclo de vida en S3:** las versiones viejas del sitio se borran a los 30 días y los logs a los 30 días.
- **Tags** `Curso / Equipo / Proyecto / Ambiente` en todos los recursos para filtrar el costo real en Cost Explorer.

## Cómo medir el costo real
Billing → Cost Explorer → filtrar por tag `Equipo = peregal` (o por servicio S3 y CloudFront) → agrupar por mes. Copiar el valor en la columna "Real".
