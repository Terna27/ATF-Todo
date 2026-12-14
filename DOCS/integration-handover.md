# Cadre Todo integration handover

The Django app provides email signup, login, logout, and seven-day SQLite-backed sessions. The current lists page shows the signed-in identity and a logout form. The lists and items team owns CRUD, per-user access checks, and judge sample data.

## Authentication contract

| Route | Behavior |
| --- | --- |
| `GET /` | Redirects to the lists page. |
| `GET /signup/`, `POST /signup/` | Renders signup and creates an account. Successful signup signs the user in and redirects to `/lists/`. |
| `GET /login/`, `POST /login/` | Renders login and starts a session on valid credentials. Django validates `next` before redirecting. |
| `POST /logout/` | Invalidates the session and redirects to `/login/`. |
| `GET /lists/` | Requires authentication. Signed-out visitors are redirected to `/login/?next=/lists/`. |
| `GET /healthz/` | Returns `200` and `ok` over HTTPS. |

Use `settings.AUTH_USER_MODEL` for the list owner foreign key and `request.user` as the current owner. Keep the `lists` URL name when moving the placeholder view into the lists app, since Django uses it after login and signup. Templates can extend `base.html` and use `{% csrf_token %}` in every POST form.

## Lists and items integration

- Protect every list and item view with `@login_required`. Use POST for changes and apply `@require_POST` to mutation-only views. Keep a confirmation step before deleting a list.
- Set the owner from `request.user` when creating a list. Use `get_object_or_404(TodoList, pk=list_id, owner=request.user)` for list detail, rename, or delete. Use `get_object_or_404(Item, pk=item_id, todo_list_id=list_id, todo_list__owner=request.user)` for item operations. Adapt these example model and field names to the integrated app.
- Apply ownership filters to collection queries and open-item counts. Only include open items from the relevant list in its count.
- Test with two accounts. Create lists and items as each user and verify independent visibility across browsers. Verify that a user receives `404` when requesting or submitting changes to another user's list or item, including when a URL pairs their own list ID with someone else's item ID. Check the original data after rejected writes.

## Render deployment

1. In Render, create a Blueprint for `Terna27/Cadre-todo` and select the `deploy/django-auth` branch. The Blueprint uses a paid Starter service and mounts a 1 GB disk at `/var/data`. Review the plan and apply the Blueprint in the intended workspace.
2. Check the first deploy log for successful Django migrations and Gunicorn startup. Render supplies `PORT` and `RENDER_EXTERNAL_URL`, and the Blueprint generates the Django secret. The database lives at `/var/data/django.sqlite3`. Keep one service instance with this disk.
3. Open the assigned HTTPS URL and check that `/healthz/` returns `200`. Verify HTTP redirects to HTTPS, signed-out `/lists/` redirects to login, signup and login forms work, duplicate and wrong-credential errors appear, a refresh preserves the session, and logout blocks access again. Check that the session cookie is Secure and HttpOnly.
4. Restart or redeploy and verify the smoke-test account can still log in. Before schema changes, take a SQLite backup with the SQLite backup API and retain a copy outside the service disk.
5. After list and item integration, repeat the ownership checks against the public URL. Create a judge account with at least one list containing both open and completed items, then share those credentials privately with the judges. Add the verified public URL to the README.

[Render Blueprints](https://render.com/docs/infrastructure-as-code) · [Render persistent disks](https://render.com/docs/disks)

## Overdue tasks and list sharing

Unfinished tasks whose due date is before the app's current date get an Overdue label and a highlighted card in both themes. Completed tasks and tasks due today keep their regular styling.

Lists start private. The owner can open **Share list** from **List settings**, enter an existing account email, and remove access from the same page. Recipients see granted lists in **Shared with you** on the dashboard and can view and filter the tasks. Ownership is required for task changes, list changes, and access management. Sharing takes effect in the recipient's account without sending email or creating a public link.

Deployment applies the list sharing migration during startup. Existing lists remain private until their owner shares them.
