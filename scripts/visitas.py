"""Cuenta las visitas por proyecto del portafolio a partir de los access logs de S3 (HU-04).

Uso (en CloudShell o donde haya AWS CLI con credenciales):
    python3 scripts/visitas.py                 # stack gtn-peregal
    python3 scripts/visitas.py gtn-peregal-prod

Descarga los logs del bucket de logs del stack (prefijo s3-access/) y cuenta las
peticiones GET exitosas (HTTP 200/304) a cada página de proyecto (proyectos/<id>.html).
S3 entrega estos logs con algunos minutos u horas de retraso (best effort).
Solo usa la librería estándar de Python + AWS CLI.
"""
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

STACK = sys.argv[1] if len(sys.argv) > 1 else "gtn-peregal"
# Formato de access log de S3: ... "GET /proyectos/x.html HTTP/1.1" 200 ...
LINEA = re.compile(r'"GET /([^ ?"]*)[^"]*" (\d{3}) ')
DATOS = Path(__file__).resolve().parent.parent / "app" / "site" / "proyectos.json"


def aws(*args):
    return subprocess.run(["aws", *args], check=True, capture_output=True, text=True).stdout.strip()


def salida(clave):
    return aws("cloudformation", "describe-stacks", "--stack-name", STACK, "--query",
               f"Stacks[0].Outputs[?OutputKey=='{clave}'].OutputValue", "--output", "text")


def main():
    bucket_logs = salida("BucketLogs")
    if not bucket_logs or bucket_logs == "None":
        sys.exit(f"El stack {STACK} no tiene bucket de logs (con CloudFront se necesita HabilitarLogs=true).")

    titulos = {}
    if DATOS.exists():
        titulos = {p["id"]: p["titulo"] for p in json.loads(DATOS.read_text(encoding="utf-8"))["proyectos"]}

    visitas, inicio, total = Counter(), 0, 0
    with tempfile.TemporaryDirectory() as tmp:
        aws("s3", "cp", f"s3://{bucket_logs}/s3-access/", tmp, "--recursive", "--quiet")
        for archivo in Path(tmp).rglob("*"):
            if not archivo.is_file():
                continue
            for linea in archivo.read_text(errors="ignore").splitlines():
                m = LINEA.search(linea)
                if not m or m.group(2) not in ("200", "304"):
                    continue
                ruta = m.group(1)
                total += 1
                if ruta in ("", "index.html"):
                    inicio += 1
                elif ruta.startswith("proyectos/") and ruta.endswith(".html"):
                    visitas[ruta[len("proyectos/"):-len(".html")]] += 1

    print(f"Visitas por proyecto — stack {STACK} (bucket de logs: {bucket_logs})\n")
    print(f"{'Proyecto':<55} Visitas")
    print("-" * 64)
    for pid in sorted(set(titulos) | set(visitas), key=lambda k: -visitas[k]):
        print(f"{titulos.get(pid, pid)[:54]:<55} {visitas[pid]:>7}")
    print("-" * 64)
    print(f"{'Página de inicio':<55} {inicio:>7}")
    print(f"{'Total de peticiones GET exitosas (todos los archivos)':<55} {total:>7}")
    if total == 0:
        print("\nAún no hay logs: S3 los entrega con retraso. Vuelve a intentarlo más tarde.")


if __name__ == "__main__":
    main()
