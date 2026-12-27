"""Matriz HTTP de seis casos. Uso: python scripts/smoke.py [URL_BASE]"""
import json
import sys
import time
import uuid
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080/api").rstrip("/")


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = Request(BASE + path, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=30) as r:
            return r.status, r.read().decode()
    except HTTPError as e:
        return e.code, e.read().decode()
    except (URLError, OSError) as e:
        return 0, str(e)


def check(name, expected, result):
    code, text = result
    print(f"{name:12} esperado={expected} obtenido={code} {text[:150]}")
    if code != expected:
        sys.exit(f"FALLO: {name}")


# La primera invocación de Lambda puede tardar
for _ in range(30):
    if call("GET", "/health")[0] == 200:
        break
    time.sleep(5)

loan = {"id": "PRE-" + uuid.uuid4().hex[:8], "equipo": "Tablet", "responsable": "Alumno demo", "dias": 2}
path = "/prestamos/" + loan["id"]

check("health", 200, call("GET", "/health"))
check("alta", 201, call("POST", "/prestamos", loan))
check("consulta", 200, call("GET", path))
check("duplicado", 409, call("POST", "/prestamos", {**loan, "equipo": "Otro"}))
check("dias", 400, call("POST", "/prestamos", {**loan, "id": loan["id"] + "-X", "dias": 8}))
check("inexistente", 404, call("GET", "/prestamos/NO-EXISTE"))

code, text = call("GET", path)
if code != 200 or json.loads(text)["equipo"] != "Tablet":
    sys.exit("FALLO: el duplicado sobrescribió el dato")
print("OK: el duplicado no sobrescribió el registro")