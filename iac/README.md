# IaC — CloudFormation (Equipo Peregal, caso 01)

`main.yaml` crea **todo** el entorno:

| Recurso | Para qué |
|---|---|
| `BucketSitio` (S3, privado, versionado, cifrado) | Guarda los archivos del sitio |
| `BucketLogs` (S3, expira a los 30 días) | Logs de acceso de CloudFront → visitas por proyecto (HU-04) |
| `ControlAccesoOrigen` (OAC) | Solo CloudFront puede leer el bucket |
| `Distribucion` (CloudFront) | CDN global + HTTPS + redirección http→https |
| `PoliticaBucketSitio` | Permite `s3:GetObject` solo a esta distribución |

**Parámetros:** `NombreEquipo` (peregal), `Ambiente` (lab / staging / prod), `DominioPropio` y `CertificadoAcmArn` (opcionales: si se dejan vacíos se usa el dominio `*.cloudfront.net`, que ya trae HTTPS con certificado de AWS), `DiasRetencionLogs`.

**Outputs:** `BucketSitio`, `BucketLogs`, `DistribucionId`, `URLSitio`.

**Tags obligatorios** en todos los recursos que los admiten: `Curso: GTN-2026-2`, `Equipo`, `Proyecto: 01`, `Ambiente`. (El OAC y la política del bucket no admiten tags en CloudFormation.)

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
aws s3api delete-objects --bucket <BucketSitio> --delete "$(aws s3api list-object-versions --bucket <BucketSitio> --query '{Objects: Versions[].{Key:Key,VersionId:VersionId}}')"
aws s3 rm s3://<BucketLogs> --recursive
aws cloudformation delete-stack --stack-name gtn-peregal
```

## Costo estimado del stack
≈ **USD 0,05/mes** con el escenario de `docs/costos.md` (objetivo ≤ USD 3).
