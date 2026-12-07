# 🏷️ Peregal — Portafolio académico del programa (GTN 2026-2)

> **Ficha del caso**

| Campo | Valor |
|---|---|
| Equipo | Peregal |
| Proyecto | **01 — Portafolio académico del programa** |
| Integrantes | Stefany Gálvez Aguilar · Juan Sebastián Peresse Solís |
| Caso | La dirección del programa quiere mostrar en un sitio público los mejores proyectos de los estudiantes. El WordPress actual se cae en los picos de visitas, el presupuesto es casi cero y no hay personal para administrar servidores. |
| Solución | Sitio estático en **S3** servido por **CloudFront** (CDN + HTTPS), publicado automáticamente por **Jenkins** y con toda la infraestructura en **CloudFormation**. 0 servidores EC2. |
| URL demo | http://gtn-2026-2-peregal-sitio-lab-841680724575.s3-website-us-east-1.amazonaws.com (AWS Academy, S3 website por HTTP; con CloudFront habilitado la URL es HTTPS) |
| Costo mensual estimado | **USD ≈ 0,05** (objetivo del enunciado: **≤ USD 3**) — detalle en [`docs/costos.md`](docs/costos.md) |
| Costo mensual real | **USD ≈ 0,00** (Cost Explorer, 1–7 dic 2026) — ver [`docs/costos.md`](docs/costos.md) |
| Despliegue | `aws cloudformation deploy --template-file iac/main.yaml --stack-name gtn-peregal --capabilities CAPABILITY_NAMED_IAM --parameter-overrides NombreEquipo=peregal` |
| Despliegue en AWS Academy | Igual, agregando `UsarCloudFront=false`: el Learner Lab bloquea `cloudfront:CreateDistribution` y `CreateOriginAccessControl` (error 403), así que allí se sirve desde S3 website (HTTP). Ver `docs/decisiones.md` #10 |

## 🏗️ Arquitectura
![Arquitectura](docs/arquitectura.png)

Explicación en [`docs/arquitectura.md`](docs/arquitectura.md).

```
Directora ──edita proyectos.json──► GitHub (PR + aprobación) ──► Jenkins ──► S3 (website, solo lectura)
                                                                              │
Visitantes ◄──────── HTTPS ◄──────── CloudFront (CDN, caché global) ◄─────────┘
                                         └──► Reporte "Popular objects" → visitas por proyecto
```

## 🔑 Decisiones (resumen; la tabla completa está en [`docs/decisiones.md`](docs/decisiones.md))
| Decisión | Elegimos | Alternativa descartada | Por qué |
|---|---|---|---|
| Hosting | S3 + CloudFront | WordPress en EC2 | 0 servidores, aguanta picos, cuesta centavos |
| Acceso al bucket | S3 website con lectura pública solo de objetos | Bucket privado + OAC | AWS Academy bloquea `CreateOriginAccessControl`; el contenido es público de todas formas y nadie puede listar, subir ni borrar |
| HTTPS | Certificado de CloudFront / ACM (opcional con dominio propio) | Sin HTTPS | HTTPS gratis y obligatorio por el enunciado |
| Publicar contenido | Editar `proyectos.json` en GitHub + PR | CMS con base de datos | Versionado y aprobación (HU-03) sin servidor |
| Medir visitas | Logs de CloudFront / informe "Popular objects" | Google Analytics | Sin cookies de terceros, sin costo extra |

## 📋 Backlog
Historias de usuario y criterios de aceptación en [`docs/historias.md`](docs/historias.md).

## 💰 Costos
Ver [`docs/costos.md`](docs/costos.md): estimado vs. real y optimizaciones.

## 🔒 Seguridad
Auditoría de permisos, controles verificados y riesgos en [`docs/seguridad.md`](docs/seguridad.md).

## 🚀 Cómo levantar
1. **Local:** `cd app && docker compose up --build` → abrir http://localhost:8080
2. **AWS:** `aws cloudformation deploy ...` (ver [`iac/README.md`](iac/README.md))
3. **Publicar contenido:** `python3 app/build.py` y luego `aws s3 sync app/dist s3://<BucketSitio> --delete` (Jenkins lo hace solo; ver `Jenkinsfile`)

## 📁 Estructura
| Carpeta | Contenido |
|---|---|
| `app/` | Sitio estático: `site/proyectos.json` (contenido), `build.py` (genera las páginas), Dockerfile para verlo localmente |
| `iac/` | CloudFormation: `main.yaml` (S3, CloudFront, logs opcionales) |
| `docs/` | Arquitectura (PNG + explicación), decisiones, historias de usuario, costos, seguridad |
| `evidencias/` | Capturas de despliegue y de los hitos |
| `Jenkinsfile` | Pipeline: validar IaC → construir sitio → desplegar stack → subir a S3 → invalidar caché |
