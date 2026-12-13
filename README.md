# Cadre Todo

Cadre Todo uses Python, Django 5.2 LTS, SQLite, and server-rendered Django templates. It supports email sign-up, login, persistent sessions, and logout. Signed-in users can create, rename, and delete their own lists and add, edit, complete, reopen, and delete tasks.

## Run locally

Install Python 3.10 or newer. In PowerShell, run these commands from the repository root.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DJANGO_DEBUG = "1"
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Open http://127.0.0.1:8000 and select **Create an account**. Django creates `data/django.sqlite3`. The earlier Node.js prototype used `data/cadre.sqlite`. Any accounts created in that prototype need to sign up again in Django.

## Hosting

Live app https://cadre-todo.onrender.com/.

The [Render Blueprint](render.yaml) provisions a Starter web service with a persistent SQLite disk. It generates `DJANGO_SECRET_KEY`, runs migrations on the disk at startup, and serves the app through Gunicorn. Django reads the public URL from `RENDER_EXTERNAL_URL` unless `APP_ORIGIN` is set. See the [integration handover](DOCS/integration-handover.md) for rollout and smoke checks.

For other hosts, set `DJANGO_SECRET_KEY`, `APP_ORIGIN` to the public HTTPS origin with no trailing slash, and `DATA_DIR` to a persistent, writable directory. Leave `DJANGO_DEBUG` unset. Set `TRUST_PROXY_HTTPS=1` only when the TLS proxy strips incoming `X-Forwarded-Proto` headers and sets its own value.
