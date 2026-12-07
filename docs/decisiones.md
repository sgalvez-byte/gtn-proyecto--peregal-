# Decisiones de arquitectura (Nota 2) — Equipo Peregal, caso 01

| # | Decisión | Alternativas | Elegida | Por qué | Pilar asociado |
|---|---|---|---|---|---|
| 1 | Dónde alojar el sitio | WordPress en EC2 · Amplify Hosting · S3 + CloudFront | **S3 + CloudFront** | El enunciado exige 0 servidores y ≤ USD 3/mes; S3 escala solo y CloudFront absorbe los picos | Costos, Fiabilidad |
| 2 | Acceso al bucket | Bucket público con *website hosting* · OAI (antiguo) · **OAC** | **Bucket privado + OAC** | Nadie puede leer S3 sin pasar por CloudFront; OAC es lo que AWS recomienda hoy | Seguridad |
| 3 | HTTPS | Sin HTTPS · Certificado propio · **ACM / certificado de CloudFront** | **Certificado de CloudFront; ACM si hay dominio propio** | Gratis y renovado automáticamente; el template acepta un ARN de ACM como parámetro | Seguridad |
| 4 | Cómo publica la directora | CMS con base de datos · Panel propio · **Editar `proyectos.json` en GitHub** | **JSON en GitHub + PR** | Se edita desde el navegador sin saber programar, queda versionado y se aprueba antes de publicar (HU-01, HU-03) | Excelencia operativa |
| 5 | Generación de páginas | SPA que lee el JSON en el navegador · **Páginas HTML generadas por `build.py`** | **HTML generado** | Carga más rápida (HU-02) y una URL por proyecto para contar visitas (HU-04) | Rendimiento |
| 6 | Despliegue | Subir a mano por la consola · GitHub Actions · **Jenkins** | **Jenkins** (exigido) en Docker local | Requisito del caso; no se monta en EC2 para respetar "0 servidores" | Excelencia operativa |
| 7 | Infraestructura | Consola · Terraform · **CloudFormation** | **CloudFormation** | Exigido; permite recrear todo desde cero y crear staging/prod con parámetros | Excelencia operativa |
| 8 | Medición de visitas | Google Analytics · CloudWatch RUM · **Logs y reportes de CloudFront** | **Logs + reporte "Popular objects"** | Sin costo extra, sin cookies de terceros, ya viene con CloudFront | Costos |
| 9 | Clase de precio CloudFront | PriceClass_All · **PriceClass_100** | **PriceClass_100** | Más barato; los visitantes están en Colombia y se atienden desde Miami | Costos, Sostenibilidad |

## Revisión de los 6 pilares Well-Architected
| Pilar | ¿Cómo lo cumple nuestro diseño? | Riesgo detectado |
|---|---|---|
| Excelencia operativa | Todo en CloudFormation, despliegue automático con Jenkins, cambios por PR | Jenkins depende del PC de un integrante; si está apagado no se publica (mitigación: despliegue manual documentado en `iac/README.md`) |
| Seguridad | Bucket privado, OAC, HTTPS obligatorio (redirect), TLS 1.2+, cifrado en reposo, credenciales en Jenkins como secreto | Las credenciales de AWS Academy expiran cada sesión y hay que actualizarlas en Jenkins |
| Fiabilidad | S3 (99,999999999 % de durabilidad) + CloudFront multi-ubicación; versionado para volver atrás | Una invalidación mal hecha puede servir contenido viejo unos minutos |
| Eficiencia de rendimiento | CDN con caché, HTTP/2 y HTTP/3, compresión, imágenes con *lazy loading* → carga < 2 s (HU-02) | Fotos muy pesadas subidas por la directora (mitigación: recomendar < 500 KB) |
| Optimización de costos | ≈ USD 0,05/mes, capa gratuita de CloudFront, ciclo de vida en S3, tags para Cost Explorer | Ninguno relevante con el tráfico esperado |
| Sostenibilidad | Sin servidores encendidos 24/7; solo se consume recurso cuando alguien visita | — |
