# Auditoría de seguridad y permisos — Equipo Peregal, caso 01

**Fecha:** 7 de diciembre de 2026 · **Alcance:** stack `gtn-peregal` (`iac/main.yaml`), pipeline (`Jenkinsfile`) y repositorio de GitHub.
**Ambiente auditado:** AWS Academy Learner Lab, us-east-1, desplegado con `UsarCloudFront=false`.

## 1. Inventario de recursos y quién puede hacer qué

| Recurso | Expuesto a Internet | Quién puede leer | Quién puede escribir/borrar | Cifrado |
|---|---|---|---|---|
| `BucketSitio` (S3) | Sí (endpoint de website, HTTP) | Cualquiera, **solo objetos** (`s3:GetObject`) | Solo identidades IAM de la cuenta (rol `voclabs` / credenciales de Jenkins) | SSE-S3 (AES-256) |
| `PoliticaBucketSitio` | — | — | Solo la cuenta vía CloudFormation | — |
| `Distribucion` (CloudFront) | Sí, HTTPS (no creada en AWS Academy) | Cualquiera | Solo la cuenta | TLS 1.2+ |
| `BucketLogs` (S3) | No (Block Public Access completo) | Solo la cuenta | Servicio de logs de CloudFront, o `logging.s3.amazonaws.com` solo desde el bucket del sitio (`aws:SourceArn`) | SSE-S3 |
| Repositorio GitHub | Sí (público) | Cualquiera | Solo el dueño del repo / colaboradores | — |

**El template no crea roles, usuarios ni políticas IAM.** No hay credenciales guardadas en el código.

## 2. Controles verificados

| # | Control | Estado | Cómo se verificó |
|---|---|---|---|
| C1 | La política del bucket solo permite `s3:GetObject` (no listar, subir ni borrar) | ✅ Cumple | `iac/main.yaml` → `PoliticaBucketSitio`; `aws s3api get-bucket-policy --bucket <BucketSitio>` |
| C2 | Listar el bucket sin credenciales está bloqueado | ✅ Cumple | `curl http://<bucket>.s3.amazonaws.com/` responde `AccessDenied` |
| C3 | ACL públicas bloqueadas (`BlockPublicAcls`, `IgnorePublicAcls`) | ✅ Cumple | `aws s3api get-public-access-block --bucket <BucketSitio>` |
| C4 | Cifrado en reposo activado | ✅ Cumple | `BucketEncryption` con `AES256` |
| C5 | Versionado activado (permite recuperar un archivo borrado o dañado) | ✅ Cumple | `VersioningConfiguration: Enabled` |
| C6 | Versiones viejas y logs se borran solos (no se acumulan datos) | ✅ Cumple | Reglas de ciclo de vida a 30 días |
| C7 | Tags obligatorios en todos los recursos que los admiten | ✅ Cumple | `Curso`, `Equipo`, `Proyecto`, `Ambiente` en buckets y distribución |
| C8 | HTTPS obligatorio para el visitante | ⚠️ Solo con CloudFront | Con `UsarCloudFront=true`: `redirect-to-https` + TLS 1.2. En AWS Academy no está disponible |
| C9 | El bucket no se puede leer sin pasar por la CDN | ❌ No cumple en AWS Academy | Requiere OAC, bloqueado en el Learner Lab (403) |
| C10 | Sin secretos en el repositorio | ✅ Cumple | Revisión de todos los archivos; Jenkins lee las credenciales de un secreto (`aws-credentials`) |
| C11 | Cambios a infraestructura revisados antes de aplicarse | ✅ Cumple (proceso) | PR + `cfn-lint` en Jenkins; aprobación manual para `prod` |
| C12 | 0 servidores administrados (sin puertos SSH/RDP abiertos) | ✅ Cumple | No hay EC2, VPC ni grupos de seguridad en el template |

## 3. Hallazgos y riesgos

| ID | Hallazgo | Severidad | Impacto | Mitigación |
|---|---|---|---|---|
| H1 | El sitio se sirve por **HTTP** en AWS Academy | Media | Un tercero en la misma red podría alterar la página en tránsito. No hay datos personales ni formularios, por eso no es alta | Desplegar con `UsarCloudFront=true` en una cuenta que permita CloudFront (el template ya lo soporta) |
| H2 | El bucket es legible **directamente**, no solo vía CloudFront | Baja | Se puede saltar la caché, pero el contenido es público por diseño | En cuenta propia: bucket privado + OAC (decisión #2 en `docs/decisiones.md`) |
| H3 | Las credenciales de AWS Academy son **temporales** y de un rol amplio (`voclabs`) | Media | Si se filtran, dan acceso a todo el laboratorio mientras estén vigentes | Guardarlas solo como secreto en Jenkins, nunca en el repo; se renuevan en cada sesión del lab |
| H4 | Jenkins corre en el PC de un integrante | Baja | Si el equipo se compromete, se comprometen las credenciales | Jenkins solo local, actualizado y con usuario/contraseña; borrar la credencial al terminar la sesión |
| H5 | El repositorio es público | Baja | Se ve el código, pero no hay secretos | Mantener `.gitignore` y revisar antes de cada commit |
| H6 | La rama `main` no tiene protección | Media | Alguien con acceso podría publicar sin PR | Activar *Branch protection*: requerir PR y 1 aprobación (HU-03) |

## 4. Permisos mínimos recomendados para Jenkins (cuenta propia)

En AWS Academy no se pueden crear usuarios IAM, así que Jenkins usa las credenciales del laboratorio. En una cuenta propia, Jenkins debería usar un usuario o rol con **solo** estos permisos (principio de mínimo privilegio):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicarSitio",
      "Effect": "Allow",
      "Action": ["s3:PutObject", "s3:DeleteObject", "s3:ListBucket"],
      "Resource": [
        "arn:aws:s3:::gtn-2026-2-peregal-sitio-*",
        "arn:aws:s3:::gtn-2026-2-peregal-sitio-*/*"
      ]
    },
    {
      "Sid": "DesplegarStack",
      "Effect": "Allow",
      "Action": [
        "cloudformation:CreateChangeSet", "cloudformation:ExecuteChangeSet",
        "cloudformation:DescribeChangeSet", "cloudformation:DescribeStacks",
        "cloudformation:DescribeStackEvents", "cloudformation:GetTemplateSummary"
      ],
      "Resource": "arn:aws:cloudformation:us-east-1:*:stack/gtn-peregal*/*"
    },
    {
      "Sid": "InvalidarCache",
      "Effect": "Allow",
      "Action": "cloudfront:CreateInvalidation",
      "Resource": "*"
    }
  ]
}
```

Con esta política Jenkins puede publicar el sitio y actualizar su stack, pero **no** puede borrar buckets de otros, tocar IAM ni crear servidores.

## 5. Resultado de la verificación (7 dic 2026)
Evidencia: `evidencias/auditoria-01-controles-y-costo.jpg`.
- C1: política con un solo permiso, `s3:GetObject` sobre `arn:aws:s3:::gtn-2026-2-peregal-sitio-lab-…/*`.
- C2: listar el bucket sin credenciales devuelve `AccessDenied`.
- C3: `BlockPublicAcls=True`, `BlockPublicPolicy=False`, `IgnorePublicAcls=True`, `RestrictPublicBuckets=False` (lo mínimo para servir un sitio público).
- C4: `AES256`. C5: `Enabled`. C7: tags `Curso=GTN-2026-2`, `Equipo=peregal`, `Proyecto=01`, `Ambiente=lab`.

## 6. Comandos para repetir la auditoría

```bash
B=$(aws cloudformation describe-stacks --stack-name gtn-peregal --query "Stacks[0].Outputs[?OutputKey=='BucketSitio'].OutputValue" --output text)
aws s3api get-bucket-policy --bucket $B --query Policy --output text   # C1
curl -s http://$B.s3.amazonaws.com/ | head -3                          # C2: debe decir AccessDenied
aws s3api get-public-access-block --bucket $B                          # C3
aws s3api get-bucket-encryption --bucket $B                            # C4
aws s3api get-bucket-versioning --bucket $B                            # C5
aws s3api get-bucket-tagging --bucket $B                               # C7
```
