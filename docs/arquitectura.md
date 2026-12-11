# Arquitectura — Portafolio académico (caso 01)

![Diagrama de arquitectura](arquitectura.png)

Versión en Mermaid (editable):

```mermaid
flowchart LR
    D[Directora] -- edita proyectos.json / fotos --> GH[GitHub<br/>PR + aprobación]
    GH -- merge a main --> J[Jenkins<br/>Docker en PC del equipo]
    J -- cfn-lint + cloudformation deploy --> CFN[CloudFormation<br/>iac/main.yaml]
    J -- build.py + s3 sync --> S3[(S3 website<br/>sitio estático)]
    J -- invalidación --> CF
    CFN -. crea .-> S3
    CFN -. crea .-> CF
    CFN -. crea .-> LOG
    V[Visitantes / egresados] -- HTTPS --> CF[CloudFront<br/>CDN + certificado]
    CF -- HTTP al origen --> S3
    CF -- reporte Popular objects --> D
    CF -. logs opcionales .-> LOG[(S3 logs)]
```

## Flujo
1. **Publicar:** la directora agrega un proyecto editando `proyectos.json` en GitHub (sin instalar nada) y abre un PR.
2. **Aprobar:** el equipo revisa y hace *merge*; en producción Jenkins además pide aprobación manual.
3. **Desplegar:** Jenkins valida la IaC, actualiza el stack, genera las páginas HTML, las sube a S3 e invalida la caché de CloudFront.
4. **Servir:** los visitantes entran por HTTPS a CloudFront, que responde desde caché; solo lo nuevo se pide al endpoint de website de S3 (lectura pública solo de objetos; AWS Academy no permite OAC).
5. **Medir:** CloudFront muestra el reporte *Popular objects* con las visitas por página de proyecto (logs en S3 opcionales). En AWS Academy, sin CloudFront, se usan los access logs de S3 con `scripts/visitas.py`.

## Servicios
| Servicio | Rol | Requisito del caso |
|---|---|---|
| Amazon S3 | Hosting de archivos (y logs) | ✅ S3 (hosting) |
| Amazon CloudFront | CDN, caché, HTTPS | ✅ CloudFront |
| ACM / certificado de CloudFront | HTTPS | ✅ ACM |
| Jenkins | Pipeline de despliegue | ✅ Jenkins |
| AWS CloudFormation | Todo el entorno como código | ✅ CloudFormation |
| EC2 | — | ✅ 0 servidores |
