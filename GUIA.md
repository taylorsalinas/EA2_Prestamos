# Guía P01 a P05

Requisitos: Docker Desktop abierto, Terraform 1.5 o superior, Python 3 y Git.
Todos los comandos van desde la carpeta del proyecto. En Linux/Mac usa `python3` si `python` no existe.

## 0. Subir a GitHub (hazlo primero: P01 pide el SHA)

1. En github.com: **New repository**, nombre `ea2-prestamos`, sin README ni .gitignore.
2. En la carpeta del proyecto:

```
git init
git add .
git commit -m "EA2: P01 a P05"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/ea2-prestamos.git
git push -u origin main
```

Si pide acceso, inicia sesión en la ventana del navegador o usa un Personal Access Token como contraseña.
Si Git pide identidad: `git config --global user.name "Tu Nombre"` y `git config --global user.email "tu@correo"`.
Para cambios posteriores: `git add .`, `git commit -m "mensaje"`, `git push`.

## P01. Arquitectura y configuración

Diagrama en `docs/arquitectura.md` (GitHub lo dibuja solo).

```
git ls-files
git rev-parse HEAD
docker compose config
```

**E01:** captura del diagrama y de las tres salidas.

## P02. Dockerfile del frontend

Archivos: `frontend/Dockerfile` y `frontend/.dockerignore` (solo deja entrar `server.py` e `index.html`).

```
docker build -t sise-frontend:p02 ./frontend
docker images sise-frontend
```

**E02:** los dos archivos, el comando, la etiqueta y la imagen.

## P03. Terraform: validar y planificar

```
docker compose up -d floci
python scripts/package.py
terraform -chdir=infra init
terraform -chdir=infra fmt -check
terraform -chdir=infra validate
terraform -chdir=infra plan -out=tfplan
```

El ZIP se crea antes porque Terraform calcula su hash.
**E03:** archivos `.tf`, salida de `validate` y la línea `Plan: 18 to add`.

## P04. Desplegar

```
terraform -chdir=infra apply tfplan
terraform -chdir=infra output
terraform -chdir=infra state list
```

Comprobación de recursos (cada comando en una sola línea):

```
docker run --rm --network ea2-net -e AWS_ACCESS_KEY_ID=test -e AWS_SECRET_ACCESS_KEY=test -e AWS_DEFAULT_REGION=us-east-1 amazon/aws-cli --endpoint-url http://floci:4566 dynamodb list-tables
docker run --rm --network ea2-net -e AWS_ACCESS_KEY_ID=test -e AWS_SECRET_ACCESS_KEY=test -e AWS_DEFAULT_REGION=us-east-1 amazon/aws-cli --endpoint-url http://floci:4566 lambda get-function-configuration --function-name ea2-prestamos-api
docker run --rm --network ea2-net -e AWS_ACCESS_KEY_ID=test -e AWS_SECRET_ACCESS_KEY=test -e AWS_DEFAULT_REGION=us-east-1 amazon/aws-cli --endpoint-url http://floci:4566 apigateway get-rest-apis
```

El stage `dev` se ve en `terraform output`.
**E04:** apply, outputs y los tres comandos.

## P05. Integración

Crea el `.env` con la URL de tu API.

PowerShell:

```
$url = terraform -chdir=infra output -raw api_url_interna
$sha = git rev-parse --short HEAD
Set-Content -Encoding ascii .env "API_BASE_URL=$url", "GIT_SHA=$sha"
```

Bash:

```
printf 'API_BASE_URL=%s\nGIT_SHA=%s\n' "$(terraform -chdir=infra output -raw api_url_interna)" "$(git rev-parse --short HEAD)" > .env
```

Luego:

```
docker compose up -d --build
docker compose ps
```

Abre http://localhost:8080, pulsa **Estado API**, registra `PRE-001` y búscalo por el mismo ID.
La primera llamada puede tardar o fallar mientras Floci descarga la imagen de Lambda: repítela.

**E05:** `docker compose ps`, la URL, y capturas del alta (HTTP 201) y la consulta (HTTP 200).

## Si algo falla

| Síntoma | Qué revisar |
|---|---|
| `filebase64sha256` no encuentra el ZIP | Ejecuta `python scripts/package.py` |
| Error 502 en la web | `docker compose logs floci` |
| Error 503 en la web | Falta `API_BASE_URL` en `.env`; repite `docker compose up -d` |
| Puerto 4566 u 8080 ocupado | Cierra el contenedor que lo usa (`docker ps`) |

Si tu docente ya entrega un emulador en marcha, no levantes el servicio `floci`: ajusta las URLs a ese emulador.

## Conectar Jenkins con GitHub (para P08)

1. Jenkins: **New Item** > **Pipeline**.
2. En **Pipeline**, elige **Pipeline script from SCM** > **Git**.
3. Pega la URL del repositorio. Si es privado, añade una credencial (usuario y token de solo lectura); nunca escribas el token en archivos.
4. Branch `*/main`, Script Path `Jenkinsfile`.

El `Jenkinsfile` todavía no está incluido: es parte de P08.
