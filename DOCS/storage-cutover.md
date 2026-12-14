# Storage verification and PostgreSQL cutover

Session expiry and logout remove session access. They do not delete users or their lists. If an email can be registered again, check the active database. In the Render service shell, run:

```sh
python manage.py shell -c 'from django.db import connection; print(connection.vendor); print(connection.settings_dict["NAME"])'
```

For SQLite the expected path is `/var/data/django.sqlite3`. Check the service disk mount and deploy timeline. If data is currently on an ephemeral filesystem, export it before restarting or changing the service. The new startup command refuses to start with unmounted SQLite storage. For a service configured manually, set the Start Command to `sh deploy/render-start.sh` after preserving the existing data. Blueprint-managed services receive this command through Blueprint sync.

## Move existing data

1. Provision a persistent PostgreSQL instance in the same Render region. Keep the web service disk attached until the migration is verified. Pause writes during the export and cutover so changes cannot be missed.
2. From the current service shell, while the existing SQLite database is still active, export the data into a private file. The export contains user emails, password hashes, and task data. Keep it out of Git and public storage. Retain a backup of SQLite as well.

   ```sh
   umask 077
   python manage.py dumpdata --natural-foreign --exclude contenttypes --exclude auth.permission --exclude sessions.session --output /private/path/cadre-data.json
   ```

3. On a trusted machine or shell with the updated code, connect to a fresh PostgreSQL database. Set `DATABASE_URL` privately and provide the usual Django environment settings. Apply migrations before importing.

   ```sh
   python manage.py migrate --noinput
   python manage.py loaddata /private/path/cadre-data.json
   ```

4. Compare account, list, and item counts with the old database. Confirm an existing account can sign in with its original password and see its existing tasks. Session rows are excluded, so users will sign in again.
5. Set the Render web service `DATABASE_URL` to the verified target database's internal URL. Deploy, confirm login and duplicate email rejection, and verify persisted data again after a restart. Keep the SQLite backup for recovery. If rolling back after accepting writes to PostgreSQL, preserve and reconcile those writes before pointing the app back to SQLite.
