# Cadre Todo

Cadre Todo is a web app for organizing personal to-do lists. Create an account, make a list, and track open and completed tasks from a phone or desktop browser.

[Open Cadre Todo](https://cadre-todo.onrender.com/)

## Features

- Sign up with email, log in, and log out. Sessions persist across refreshes and expire after seven days.
- Create, rename, and delete lists. List deletion requires confirmation.
- Add, edit, complete, reopen, and delete tasks. Completed tasks are visually distinct, and every list shows its open-task count.
- Unfinished tasks with a due date before today are highlighted and labeled **Overdue**.
- Share a list with another Cadre Todo account from **List settings** by selecting **Share list**. Enter their account email. The list appears under **Shared with you** on their dashboard with view-only access. The owner can remove access from the sharing page.
- Lists and tasks are saved on the server and available from another browser or device. Lists are private by default.

## Stack and hosting

The app uses Python, Django 5.2 LTS, SQLite, and server-rendered Django templates. It runs on Render over HTTPS with Gunicorn, WhiteNoise for static files, and a persistent disk for SQLite. Django hashes passwords and uses secure session cookies in production.

## Run locally

Install Python 3.10 or newer and run these commands from the repository root in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DJANGO_DEBUG = "1"
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) and select **Create an account**. Signup requires a password of at least eight characters. The local database is created at `data/django.sqlite3`.

## Deployment

The [Render Blueprint](render.yaml) installs dependencies, collects static files, and runs migrations before starting Gunicorn. The app exposes `/healthz/` for health checks. The SQLite deployment uses one service instance and stores its database on the attached disk.

For another host, set `DJANGO_SECRET_KEY`, `APP_ORIGIN` to the public HTTPS origin, and `DATA_DIR` to a writable persistent directory. Leave `DJANGO_DEBUG` unset in production. Set `TRUST_PROXY_HTTPS=1` only if your TLS proxy strips incoming `X-Forwarded-Proto` headers and sets its own value.

See the [integration handover](DOCS/integration-handover.md) for production smoke checks and ownership rules.

## Database persistence and PostgreSQL

Local development uses SQLite by default. Set `DATABASE_URL` to a PostgreSQL connection URL to store accounts, sessions, lists, and items together in PostgreSQL. On Render, use the managed database's internal URL and store it in the service environment. The startup script applies migrations and requires a mounted disk when using SQLite.

If the live app has accounts or tasks, follow the [storage cutover steps](DOCS/storage-cutover.md) before switching databases.

## Judge test account

[Sign in to Cadre Todo](https://cadre-todo.onrender.com/login/)

- **Email: lunen@gmail.com 
- **Password: demopassword

- DEMO video link https://drive.google.com/file/d/1GUJr60s9mfVSQyWQDf307zkBTMR8B1-S/view?usp=sharing

After signing in, open **ATF Warm-up Demo** to try completing or reopening a task.
