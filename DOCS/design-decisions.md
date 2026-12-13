# Design decisions

## Stack

Cadre Todo uses Python, Django 5.2 LTS, SQLite, and server-rendered Django templates. Django provides password hashing, login and logout views, session middleware, form validation, and CSRF protection. SQLite keeps local setup simple. Hosting needs persistent storage for the database.

## Account identity and credentials

The custom Django user model uses email as its unique sign-in identifier. Sign-up normalizes the address, enforces a minimum password length of eight characters, and applies Django's password validators. Login gives the same error for unknown accounts and incorrect passwords.

The Django database starts with a fresh schema. The earlier Node.js prototype used a separate database and its accounts are not imported.

## Sessions and request checks

Django stores sessions in SQLite and sends the browser an HttpOnly, SameSite=Lax session cookie. Sessions expire after seven days. Login rotates the session key and logout invalidates the session. Django checks CSRF tokens on authentication form submissions and uses Secure session and CSRF cookies in production.

## Lists and items integration

Use Django's login-required guard on private views. Scope list queries to request.user and verify item ownership through the parent list on every read and write. The current signed-in page displays the account email and logout form.
