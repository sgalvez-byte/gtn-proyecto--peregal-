"""Prueba de carga sencilla para el portafolio (HU-02a: el sitio no se cae en los picos).

Uso (CloudShell o cualquier equipo con Python 3):
    python3 scripts/carga.py <URL_BASE> [peticiones_por_endpoint] [concurrencia]
    python3 scripts/carga.py http://gtn-2026-2-peregal-sitio-lab-841680724575.s3-website-us-east-1.amazonaws.com 300 30

Para cada página lanza N peticiones con C hilos en paralelo y reporta:
% de respuestas 200, latencia promedio, p95, máxima y peticiones por segundo.
Solo usa la librería estándar.
"""
import statistics
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else sys.exit(__doc__)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 300
C = int(sys.argv[3]) if len(sys.argv) > 3 else 30
ENDPOINTS = ["/", "/proyectos/portafolio-academico-nube.html", "/styles.css",
             "/img/portafolio-nube.png", "/no-existe.html"]


def pedir(url):
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            r.read()
            codigo = r.status
    except urllib.error.HTTPError as e:
        codigo = e.code
    except Exception:
        codigo = 0
    return codigo, (time.perf_counter() - t0) * 1000


def main():
    print(f"Prueba de carga · {BASE}\n{N} peticiones por endpoint · {C} usuarios concurrentes\n")
    print(f"{'Endpoint':<42}{'OK 200 (%)':>11}{'Prom (ms)':>11}{'p95 (ms)':>10}{'Máx (ms)':>10}{'req/s':>8}")
    print("-" * 92)
    total_ok = total = 0
    for ep in ENDPOINTS:
        t0 = time.perf_counter()
        with ThreadPoolExecutor(max_workers=C) as ex:
            res = list(ex.map(pedir, [BASE + ep] * N))
        dur = time.perf_counter() - t0
        lat = sorted(ms for _, ms in res)
        ok = sum(1 for c, _ in res if c == 200)
        total_ok += ok if ep != "/no-existe.html" else 0
        total += N if ep != "/no-existe.html" else 0
        p95 = lat[int(len(lat) * 0.95) - 1]
        extra = "  (404 esperado)" if ep == "/no-existe.html" else ""
        print(f"{ep[:41]:<42}{100 * ok / N:>10.1f}%{statistics.mean(lat):>11.1f}{p95:>10.1f}{lat[-1]:>10.1f}{N / dur:>8.1f}{extra}")
    print("-" * 92)
    print(f"Disponibilidad en páginas válidas: {100 * total_ok / total:.2f}% ({total_ok}/{total})")


if __name__ == "__main__":
    main()
