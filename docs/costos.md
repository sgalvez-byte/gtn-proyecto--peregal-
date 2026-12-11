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
| S3 almacenamiento (sitio) | 0,5 GB × 0,023 | 0,012 | 0,00* | El sitio pesa ~20 KB, no 0,5 GB |
| S3 peticiones PUT/LIST (despliegues) | ~2.000 × 0,005/1.000 | 0,010 | 0,00* | Solo 3 despliegues de prueba |
| S3 peticiones GET (CloudFront → S3, solo fallos de caché) | ~5.000 × 0,0004/1.000 | 0,002 | 0,00* | Sin tráfico real todavía; en AWS Academy los GET llegan directo a S3 |
| S3 almacenamiento (logs) | ~0,1 GB × 0,023 | 0,002 | 0,00 | Access logs de S3 (HU-04): pocos archivos pequeños, expiran a los 30 días |
| CloudFront transferencia | 20 GB (capa gratuita permanente: 1 TB/mes) | 0,00 | 0,00 | No se creó: AWS Academy bloquea CloudFront |
| CloudFront peticiones | 30.000 (capa gratuita: 10 M/mes) | 0,00 | 0,00 | Ídem |
| CloudFront invalidaciones | 20 (primeras 1.000 rutas gratis) | 0,00 | 0,00 | Ídem |
| Certificado HTTPS (ACM / certificado de CloudFront) | Certificados públicos sin costo | 0,00 | 0,00 | — |
| Jenkins | Corre en el PC del equipo (0 EC2) | 0,00 | 0,00 | — |
| **Total** | | **≈ 0,03 – 0,05** | **≈ 0,00** | Muy por debajo del objetivo de USD 3 |

> Opcional: un dominio propio en Route 53 sumaría USD 0,50/mes (zona hospedada) + el registro del dominio. Aún así queda bajo el objetivo.

### Medición real (7 de diciembre de 2026)
Consulta en Cost Explorer desde CloudShell (evidencia: `evidencias/auditoria-01-controles-y-costo.jpg`):
```bash
aws ce get-cost-and-usage --time-period Start=2026-12-01,End=2026-12-08 \
  --granularity MONTHLY --metrics UnblendedCost --group-by Type=DIMENSION,Key=SERVICE
```
Resultado del mes (1–7 dic): **USD 0,00** (EC2-Other −0,00000002 y CloudWatch 0, restos de otros laboratorios).

\* El stack se creó el 7 de diciembre y AWS tarda ~24 h en reflejar el uso en Cost Explorer, así que el S3 aún no aparece. Con ~20 KB guardados y pocas peticiones, su costo es de fracciones de centavo. El panel de facturación de la cuenta mostraba USD 0,13 en el mes, pero corresponde a EC2/VPC de otros laboratorios del curso, no a este stack (por eso los recursos llevan el tag `Equipo=peregal`, para separarlos).

**Conclusión FinOps:** costo real ≈ USD 0,00/mes frente a un estimado de ≈ USD 0,05 y un objetivo de USD 3. El escenario supuso 0,5 GB y 10.000 visitas; el uso real es mucho menor.

### Con tres ambientes (lab, staging, prod)
Cada ambiente es un bucket S3 con ~20 KB; triplicar los ambientes sigue costando fracciones de centavo al mes (≈ USD 0,00), muy por debajo de USD 3. Staging y prod se pueden borrar con `aws cloudformation delete-stack` cuando no se usen.

## Optimizaciones aplicadas
- **0 servidores:** sitio estático en S3 + CloudFront en vez de WordPress en EC2 (una t3.micro sola ya costaría ~USD 7–8/mes).
- **Caché en CloudFront** (política *CachingOptimized* + `Cache-Control` largo en imágenes/CSS): casi todas las visitas se atienden desde la CDN y no llegan a S3.
- **PriceClass_100:** solo los puntos de presencia más baratos (Colombia se atiende desde Miami, con buena latencia).
- **Compresión** gzip/brotli activada en CloudFront: menos GB transferidos.
- **Ciclo de vida en S3:** las versiones viejas del sitio se borran a los 30 días y los logs a los 30 días.
- **Tags** `Curso / Equipo / Proyecto / Ambiente` en todos los recursos para filtrar el costo real en Cost Explorer.

## Cómo medir el costo real
Billing → Cost Explorer → filtrar por tag `Equipo = peregal` (o por servicio S3 y CloudFront) → agrupar por mes. Copiar el valor en la columna "Real".
