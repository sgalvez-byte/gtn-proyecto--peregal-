# Jenkins local — Equipo Peregal

Jenkins corre en **Docker en el PC del equipo** (no en AWS, porque el caso exige 0 servidores). La imagen ya trae `python3`, `cfn-lint` y AWS CLI v2, y al arrancar crea sola el usuario `admin` y el job `gtn-proyecto-peregal` conectado a este repositorio.

## 1. Levantar Jenkins (una sola vez)
Requisito: Docker Desktop abierto.
```powershell
cd <carpeta-del-repo>\jenkins
docker compose up -d --build
```
La primera vez tarda 3–5 minutos (descarga la imagen e instala plugins). Luego abrir **http://localhost:8080**
- Usuario: `admin`
- Contraseña: `peregal-2026` (para cambiarla: `$env:JENKINS_ADMIN_PASSWORD="otra"` antes del `docker compose up`)

## 2. Cargar las credenciales de AWS Academy (cada vez que se inicia el lab)
1. En AWS Academy → Learner Lab → **AWS Details** → **AWS CLI: Show** → copiar todo el bloque `[default] ... aws_session_token=...`.
2. Pegarlo en un archivo de texto, p. ej. `credentials.txt` (fuera del repo, **nunca** subirlo a GitHub).
3. En Jenkins: **Administrar Jenkins → Credentials → System → Global credentials → Add Credentials**
   - Kind: **Secret file** · File: `credentials.txt` · ID: **`aws-credentials`**
4. Las credenciales del lab vencen al cerrar la sesión: la próxima vez, editar esa credencial y subir el archivo nuevo.

## 3. Ejecutar el pipeline
Job `gtn-proyecto-peregal` → **Build with Parameters** (la primera vez dice *Build Now*; corre con los valores por defecto):
- `AMBIENTE = lab` → actualiza el stack `gtn-peregal` (el de la demo).
- `USAR_CLOUDFRONT = false` en AWS Academy.

Etapas: Validar IaC → Construir sitio → (Aprobación si es prod) → Desplegar infraestructura → Publicar en S3.
Después de la primera ejecución, Jenkins revisa el repo cada 5 minutos y publica solo cada cambio en `main`.

## Detener / borrar
```powershell
docker compose stop        # detener
docker compose down -v     # borrar Jenkins y sus datos
```
