# Office management API (Django)

The backend for an office management system built for a company that runs three
divisions (**Agriculture**, **Construction** and **Transport**) from one head office.

It's a Django REST Framework API with token sign-in, and it covers:

| Area | What it stores |
|---|---|
| People | Departments (grouped by division), employees, leave requests with approve/reject |
| Work | Tasks with priority, status and due date (drives the Kanban board) |
| Agriculture | Chicken batches (layers and broilers), fish ponds, pig pens |
| Construction | Projects with client, budget, money spent, progress and handover date |
| Transport | Vehicles (taxis, lorries, vans, pickups) and a trip log with fares and fuel |
| Finance | An income and expense ledger tagged by division and department |
| Dashboard | One endpoint that rolls everything up for the home screen |

The React frontend lives in the separate `Office-Frontend` repository.

## Run it locally

```bash
python -m venv env
source env/bin/activate            # Windows: env\Scripts\activate
pip install -r requirements.txt

python manage.py makemigrations office_app
python manage.py migrate
python manage.py seed_demo         # realistic sample data + a demo login
python manage.py createsuperuser   # optional, for /admin/
python manage.py runserver
```

- API: http://127.0.0.1:8000/api/
- Admin: http://127.0.0.1:8000/admin/
- Demo login: **demo** / **demo1234**

`seed_demo --reset` wipes the office data and loads it again, which is handy before
showing the system to a client.

Run the tests with `python manage.py test office_app`.

## API

All endpoints except sign-in need the header `Authorization: Token <token>`.

| Method and path | Purpose |
|---|---|
| `POST /api/auth/login/` | `{username, password}` → `{token, user}` |
| `POST /api/auth/logout/` | Revoke the token |
| `GET /api/auth/me/` | The signed-in user |
| `GET /api/dashboard/` | Headline figures for every division, six months of finance, upcoming tasks |
| `/api/departments/`, `/api/employees/`, `/api/tasks/`, `/api/leave-requests/` | List, create, read, update, delete |
| `POST /api/leave-requests/<id>/approve/` and `/reject/` | Decide a leave request |
| `/api/chickens/`, `/api/fish-ponds/`, `/api/pig-pens/` | Agriculture records |
| `/api/projects/` | Construction projects |
| `/api/vehicles/`, `/api/trips/` | Fleet and trip log |
| `/api/transactions/` | Income and expenses |

Every list supports `?search=`, `?ordering=` and exact-match filters, for example
`/api/tasks/?status=todo&priority=high` or `/api/employees/?department__division=transport`.
Related names come back alongside IDs (`department_name`, `driver_name`, `vehicle_plate` and so on),
so the frontend never needs a second request to show a label.

## Configuration

Settings are read from environment variables; see `.env.example`.

| Variable | Default | Notes |
|---|---|---|
| `DJANGO_SECRET_KEY` | a dev-only key | **Set this in production** |
| `DJANGO_DEBUG` | `True` | `False` in production |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated |
| `POSTGRES_DB` (+ `POSTGRES_USER`, `_PASSWORD`, `_HOST`, `_PORT`) | unset | Set to use PostgreSQL instead of SQLite |
| `CORS_ALLOWED_ORIGINS` | the Vite dev server | Only used if `django-cors-headers` is installed |

In development the frontend calls the API through Vite's proxy, so CORS isn't needed.

## Project layout

```
office_app/
  models.py          data model, grouped by area
  serializers.py     JSON shapes, including readable related names
  views.py           viewsets, sign-in and the dashboard roll-up
  demo_data.py       the sample company (plain Python, also exported for the frontend demo)
  management/commands/seed_demo.py
  tests.py
office_project/settings.py
```
