# IaC — CloudFormation (Equipo Peregal, caso 01)

`main.yaml` crea **todo** el entorno:

| Recurso | Para qué |
|---|---|
| `BucketSitio` (S3 website, versionado, cifrado) | Guarda y sirve los archivos del sitio |
| `BucketLogs` (expira a los 30 días) | Con CloudFront: sus logs (`HabilitarLogs=true`). Sin CloudFront: **access logs de S3** del sitio (prefijo `s3-access/`) para contar visitas por proyecto (HU-04) |
| `PoliticaBucketLogs` (solo sin CloudFront) | Permite a `logging.s3.amazonaws.com` escribir los access logs, solo desde el bucket del sitio |
| `Distribucion` (CloudFront) | CDN global + HTTPS + redirección http→https |
| `PoliticaBucketSitio` | Lectura pública solo de objetos (`s3:GetObject`) |

> **Nota AWS Academy:** el Learner Lab bloquea `cloudfront:CreateOriginAccessControl` y también `cloudfront:CreateDistribution` (403). Por eso el origen es el endpoint de website de S3 (no OAC) y allí se despliega con `UsarCloudFront=false`:
> ```bash
> aws cloudformation deploy --template-file iac/main.yaml --stack-name gtn-peregal --parameter-overrides NombreEquipo=peregal UsarCloudFront=false
> ```
> En ese modo la URL es la de S3 website (HTTP). Las visitas por proyecto (HU-04) se cuentan con `python3 scripts/visitas.py`.

**Parámetros:** `NombreEquipo` (peregal), `Ambiente` (lab / staging / prod), `DominioPropio` y `CertificadoAcmArn` (opcionales: si se dejan vacíos se usa el dominio `*.cloudfront.net`, que ya trae HTTPS con certificado de AWS), `HabilitarLogs` (false por defecto), `DiasRetencionLogs`.

**Outputs:** `BucketSitio`, `BucketLogs`, `DistribucionId`, `URLSitio`.

**Tags obligatorios** en todos los recursos que los admiten: `Curso: GTN-2026-2`, `Equipo`, `Proyecto: 01`, `Ambiente`. (La política del bucket no admite tags en CloudFormation.)

## Validar
```bash
cfn-lint iac/main.yaml
```

## Desplegar (región us-east-1)
```bash
aws cloudformation deploy --template-file iac/main.yaml --stack-name gtn-peregal \
  --capabilities CAPABILITY_NAMED_IAM --parameter-overrides NombreEquipo=peregal
```
Staging y producción (reto extra), mismo template:
```bash
aws cloudformation deploy --template-file iac/main.yaml --stack-name gtn-peregal-staging --parameter-overrides NombreEquipo=peregal Ambiente=staging
aws cloudformation deploy --template-file iac/main.yaml --stack-name gtn-peregal-prod    --parameter-overrides NombreEquipo=peregal Ambiente=prod
```
La distribución tarda ~5–10 minutos en quedar lista.

## Subir el sitio
```bash
python3 app/build.py
BUCKET=$(aws cloudformation describe-stacks --stack-name gtn-peregal --query "Stacks[0].Outputs[?OutputKey=='BucketSitio'].OutputValue" --output text)
aws s3 sync app/dist s3://$BUCKET --delete
aws cloudformation describe-stacks --stack-name gtn-peregal --query "Stacks[0].Outputs[?OutputKey=='URLSitio'].OutputValue" --output text
```

## Detener / destruir
No hay nada que "apagar" (no hay servidores); si no hay visitas el costo es casi cero.
Para destruir, primero hay que vaciar los buckets (CloudFormation no borra buckets con objetos):
```bash
aws s3 rm s3://<BucketSitio> --recursive
# versiones y marcadores de borrado
for tipo in Versions DeleteMarkers; do
  aws s3api delete-objects --bucket <BucketSitio> --delete "$(aws s3api list-object-versions --bucket <BucketSitio> --max-items 1000 --query "{Objects: $tipo[].{Key:Key,VersionId:VersionId}}" --output json)"
done
aws s3 rm s3://<BucketLogs> --recursive   # si el stack tiene bucket de logs
aws cloudformation delete-stack --stack-name gtn-peregal
```

## Costo estimado del stack
≈ **USD 0,05/mes** con el escenario de `docs/costos.md` (objetivo ≤ USD 3).
