# Arquitectura — Portafolio académico (caso 01)

```mermaid
flowchart LR
    D[Directora] -- edita proyectos.json / fotos --> GH[GitHub<br/>PR + aprobación]
    GH -- merge a main --> J[Jenkins<br/>Docker en PC del equipo]
    J -- cfn-lint + cloudformation deploy --> CFN[CloudFormation<br/>iac/main.yaml]
    J -- build.py + s3 sync --> S3[(S3 privado<br/>sitio estático)]
    J -- invalidación --> CF
    CFN -. crea .-> S3
    CFN -. crea .-> CF
    CFN -. crea .-> LOG
    V[Visitantes / egresados] -- HTTPS --> CF[CloudFront<br/>CDN + certificado]
    CF -- OAC firmado --> S3
    CF -- logs de acceso --> LOG[(S3 logs)]
    LOG -- visitas por proyecto --> D
```

## Flujo
1. **Publicar:** la directora agrega un proyecto editando `proyectos.json` en GitHub (sin instalar nada) y abre un PR.
2. **Aprobar:** el equipo revisa y hace *merge*; en producción Jenkins además pide aprobación manual.
3. **Desplegar:** Jenkins valida la IaC, actualiza el stack, genera las páginas HTML, las sube a S3 e invalida la caché de CloudFront.
4. **Servir:** los visitantes entran por HTTPS a CloudFront, que responde desde caché; solo lo nuevo se pide a S3 (privado, accesible únicamente vía OAC).
5. **Medir:** CloudFront guarda logs y muestra el reporte *Popular objects* con las visitas por página de proyecto.

## Servicios
| Servicio | Rol | Requisito del caso |
|---|---|---|
| Amazon S3 | Hosting de archivos (y logs) | ✅ S3 (hosting) |
| Amazon CloudFront | CDN, caché, HTTPS | ✅ CloudFront |
| ACM / certificado de CloudFront | HTTPS | ✅ ACM |
| Jenkins | Pipeline de despliegue | ✅ Jenkins |
| AWS CloudFormation | Todo el entorno como código | ✅ CloudFormation |
| EC2 | — | ✅ 0 servidores |
