# Haven PG Management

A responsive PG management application built with Django, Django REST Framework, React, JavaScript and MySQL. The application includes property-scoped accounts, room allocations, rent ledgers, complaints, announcements and weekly meal schedules.

## Application preview

The screenshots show the property overview using sample data.

### Desktop

![Haven PG Management desktop overview](docs/previews/soft-system-desktop.png)

### Mobile

<img src="docs/previews/soft-system-mobile.png" alt="Haven PG Management mobile overview with bottom navigation" width="340">

## Run locally

Requirements are Python 3.12, Node.js 22 or newer, and a running MySQL server. The application reads database settings from the root `.env` file or environment variables. MySQL is the default database engine.

Set `DB_ENGINE=mysql`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` and `DB_PORT` in `.env`. For a local Windows MySQL server, use `DB_HOST=127.0.0.1`. Docker Compose overrides the host to `db` inside its containers. Keep `.env` private.

## test data

owner : owner@haven.test
password : HavenDemo2026!

manager : manager@haven.test
password : HavenDemo2026!

cook : cook@haven.test
password : HavenDemo2026!

resident2 : resident2@haven.test
password : HavenDemo2026!

### One-time setup

From the project directory in PowerShell, run the following commands.

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
# Set the MySQL values in .env before continuing.
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
Set-Location backend
../.venv/Scripts/python.exe manage.py create_mysql_database
../.venv/Scripts/python.exe manage.py migrate
../.venv/Scripts/python.exe manage.py seed_demo
```

### Terminal 1 — Django backend

From the project directory, run

```powershell
Set-Location backend
..\.venv\Scripts\Activate.ps1
python manage.py runserver
```

The API runs at `http://127.0.0.1:8000`. If PowerShell blocks virtual environment activation, use `../.venv/Scripts/python.exe manage.py runserver`.

### Terminal 2 — React frontend

Open a second terminal in the project directory and run

```powershell
Set-Location frontend
npm install
npm run dev
```

The frontend runs at `http://127.0.0.1:5173` and proxies API requests to Django. If PowerShell blocks `npm.ps1`, use `npm.cmd install` and `npm.cmd run dev`.

Open [http://127.0.0.1:5173](http://127.0.0.1:5173). Sign in with an account stored in MySQL. Demo accounts created by `seed_demo` use `HavenDemo2026!` as their password. Demo seeding requires `DJANGO_DEBUG=1` and is intended for local evaluation only.

| Role     | Email                  |
| -------- | ---------------------- |
| Owner    | `owner@haven.test`     |
| Manager  | `manager@haven.test`   |
| Cook     | `cook@haven.test`      |
| Resident | `resident1@haven.test` |

Demo seeding is restricted to debug mode. It does not overwrite existing demo accounts. Passwords are stored as Django password hashes. The login form verifies them against the database.

Residents can view the weekly food menu on their overview and Food menu page. Announcements appear on every role’s overview. Owners can change the PG name or upload, replace or remove the logo under **PG settings** in the sidebar. Names and logos are saved in MySQL and refresh in other sessions automatically.

### Test on a phone

Connect the phone and computer to the same trusted Wi-Fi network. Find the computer’s IPv4 address with `ipconfig`, then add it to `DJANGO_ALLOWED_HOSTS` and add `http://<IPv4-address>:5173` to `DJANGO_CSRF_TRUSTED_ORIGINS` in `.env`. Restart Django after editing `.env`.

Start Django as described above and run `npm run dev` from `frontend`. Vite listens on the network at port 5173. Open `http://<IPv4-address>:5173` on the phone. If Windows Firewall blocks the connection, allow Node.js on the trusted Private network.

## Password reset

The sign-in page includes a **Forgot password?** link. Reset links expire after one hour and can be used once. The response does not reveal whether an email address belongs to an account.

For local development, reset emails are printed in the Django server terminal by default. For real email delivery, configure `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` and `DEFAULT_FROM_EMAIL` in the private `.env`. Set `PASSWORD_RESET_FRONTEND_URL` to the deployed HTTPS URL ending in `/reset-password`. Keep the Django secret key private.

## Run with MySQL and Docker

Copy `.env.example` to `.env` and replace the example passwords and secret with strong, unique values. Docker Compose reads this file automatically.

```powershell
Copy-Item .env.example .env
docker compose up --build -d
docker compose exec backend python manage.py seed_demo
```

Open [http://localhost:8080](http://localhost:8080). The Compose setup starts MySQL, the Django API, the web frontend and the rent scheduler. The demo command requires `DJANGO_DEBUG=1`. For a real property, initialize the owner interactively instead.

```powershell
docker compose exec backend python manage.py create_property
```

For an existing MySQL server, configure the same variables and run `create_mysql_database` followed by `migrate`. The creation command requires `CREATE` permission and leaves an existing database intact. If your database administrator creates it for you, skip the creation command. The application uses `utf8mb4`.

## Roles and workflows

- **Owner** manages rooms, residents, cooks, rent, complaints, announcements and meals. Only the owner can create or deactivate managers.
- **Manager** has the same operational controls and can manage cooks and residents.
- **Cook** can exchange two meal names, submit complaints and read announcements.
- **Resident** can see their room and roommates, read announcements and submit and track complaints.

Add a resident from the overview or resident directory, then select a room on the map and assign a bed. Select an occupied room to release or transfer residents. Deactivating a resident releases their bed. Accounts are deactivated so historical records remain intact.

Rent is charged per resident using the room’s monthly rent when the charge is created. Management can record partial payments and adjustments with a reason. Charges are not prorated automatically. Select a month in the rent ledger to see charges, collections, outstanding balances and payment and adjustment history. **All months** groups the records by month. Residents receive an in-app reminder for outstanding current-month rent during days 1–7. Reminders are deduplicated per charge. Complaint status refreshes every 15 seconds while the workspace is open.

For local automatic reminders, run `python manage.py run_rent_scheduler` from the backend directory in a separate terminal with the same environment as the API. The Compose scheduler runs this command automatically. The one-off command `python manage.py send_rent_reminders` is also available. The default timezone is `Asia/Kolkata`, configurable with `PG_TIME_ZONE`.

## Project structure

The interface redesign used [Unslop](https://github.com/heydamir/unslop) by [Damir Sokolovsky](https://x.com/heydamir), licensed under CC BY 4.0. The warm palette and editorial typography take inspiration from [Website For Private Golf Club by Conceptzilla](https://dribbble.com/shots/27168502-Website-For-Private-Golf-Club). Desktop and mobile previews use sample data.

```text
backend/
  config/                    Django settings and root URLs
  management/
    api_views/               API endpoints grouped by feature
    management/commands/     Property setup, demo data and rent scheduling
    migrations/             Database migrations
    models.py               Database models
    serializers.py          API validation and response fields
    services.py             Allocation and rent business rules
    tests.py                API and permission tests
frontend/
  src/
    api/                    Session-aware API client
    components/             Navigation, forms and shared UI
    pages/management/       Owner and manager screens
    pages/shared/           Complaint, announcement and meal screens
    styles/                 Responsive design system
```

## Verification

### Soft system interface

The React interface uses warm cream and olive tones with iOS-inspired translucent navigation, rounded controls and a mobile tab bar. Reduced-motion and reduced-transparency preferences are respected. The desktop and mobile previews in `docs/previews/` use sample data.

The design pass used [Unslop by Damir Sokolovsky](https://github.com/heydamir/unslop), licensed under CC BY 4.0. The material treatment takes inspiration from [Apple's Liquid Glass guidance](https://developer.apple.com/design/human-interface-guidelines/materials).

For isolated tests, set `DB_ENGINE=sqlite` and `DJANGO_DEBUG=1` in the terminal, then run from `backend`.

```powershell
../.venv/Scripts/python.exe manage.py check
../.venv/Scripts/python.exe manage.py test management
```

From `frontend`, run `npm.cmd run build` to verify the production bundle. Django tests cover authentication, CSRF, property isolation, role permissions, allocations, complaint updates, meal exchange and rent reminders.

## Deployment notes

The provided Compose configuration is for local evaluation. For public deployment, set `DJANGO_DEBUG=0`, supply a strong `DJANGO_SECRET_KEY`, configure `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS`, and terminate HTTPS at a trusted reverse proxy. Configure proxy headers for your deployment before enabling `DJANGO_TRUST_PROXY=1`. Secure cookies and HTTPS redirects are enabled in production mode. Use a managed MySQL backup strategy and monitor the scheduler. The included development server and demo credentials are unsuitable for public access.

The API uses session authentication and CSRF protection. Property and role restrictions are enforced server-side. Rent reminders are in-app notifications. Email, SMS and online payment processing are outside this release.

For a non-Compose production deployment, run `python manage.py createcachetable` after migrations. Production login throttling uses this shared database cache.
# Haven-PG-Management
# Haven-PG-Management
