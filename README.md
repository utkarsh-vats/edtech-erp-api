# EdTech ERP API

A multi-tenant REST API for school administration — managing students, attendance, fee invoices, and payments with strict data isolation between schools.

Built with Django REST Framework, PostgreSQL, and Docker.

---

## Architecture

```
Request → Auth Middleware → Tenant Middleware (X-Tenant-ID) → ViewSet (scoped queryset) → PostgreSQL
```

Every API request requires an `X-Tenant-ID` header. The middleware verifies the requesting user belongs to that tenant, then all querysets are automatically scoped to return only that school's data.

---

## Tech Stack

- **Language:** Python 3.14
- **Framework:** Django 6 + Django REST Framework
- **Database:** PostgreSQL 18
- **Auth:** JWT (SimpleJWT)
- **Containerization:** Docker + Docker Compose

---

## Getting Started

### Prerequisites

- Docker & Docker Compose

### Setup

```bash
# 1. Clone the repo
git clone https://github.com/utkarsh-vats/edtech-erp-api.git
cd edtech-erp-api

# 2. Create env file from template
cp .env.example .env.local

# 3. Fill in your values in .env.local

# 4. Build and start services
docker compose build
docker compose up -d

# 5. Run migrations
docker compose run web python manage.py migrate

# 6. Create a superuser
docker compose run web python manage.py createsuperuser

# 7. (Optional) Seed demo data
docker compose run web python manage.py seed_data
```

The API will be available at `http://localhost:8000/api/`.

---

## API Endpoints

> All endpoints require `Authorization` and `X-Tenant-ID` headers.

| Method | Endpoint                | Description                        |
| ------ | ----------------------- | ---------------------------------- |
| POST   | `/api/auth/login/`      | Obtain auth token                  |
| GET    | `/api/students/`        | List students (filtered by tenant) |
| POST   | `/api/students/`        | Create a student                   |
| GET    | `/api/students/{id}/`   | Retrieve a student                 |
| PUT    | `/api/students/{id}/`   | Update a student                   |
| DELETE | `/api/students/{id}/`   | Delete a student                   |
| GET    | `/api/attendance/`      | List attendance records            |
| POST   | `/api/attendance/`      | Create single attendance record    |
| POST   | `/api/bulk-attendance/` | Bulk create attendance for a class |
| GET    | `/api/invoices/`        | List fee invoices                  |
| POST   | `/api/invoices/`        | Create a fee invoice               |
| GET    | `/api/payments/`        | List payments                      |
| POST   | `/api/payments/`        | Create a payment                   |
| GET    | `/api/analytics/`       | Tenant-level analytics summary     |

---

## Multi-Tenant Security

Data isolation is enforced at two levels:

1. **Middleware layer** — `TenantMiddleware` extracts `X-Tenant-ID` from the request header, verifies the authenticated user has a `TenantUser` mapping to that school, and attaches the `School` instance to `request.tenant`. Unauthorized access returns `403`.

2. **QuerySet layer** — Every ViewSet scopes its queryset using `request.tenant`, ensuring a user can never read or write data belonging to another school, even if they manually construct a request with a valid object UUID.

---

## Project Structure

```
edtech-erp-api/
├── docker-compose.yml
├── Dockerfile
├── .env.example
├── requirements.txt
├── manage.py
├── erp/                    # Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── api/                    # Main application
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── middleware.py
│   ├── signals.py
│   ├── permissions.py
│   ├── filters.py
│   ├── management/
│   │   └── commands/
│   │       └── seed_data.py
│   ├── tests/
│   └── admin.py
└── postman/
    └── EdTech_ERP.postman_collection.json
```

---

## Environment Variables

| Variable            | Description                               |
| ------------------- | ----------------------------------------- |
| `DEBUG`             | Django debug mode (`True`/`False`)        |
| `SECRET_KEY`        | Django secret key                         |
| `DB_NAME`           | PostgreSQL database name                  |
| `DB_USER`           | PostgreSQL user                           |
| `DB_PASSWORD`       | PostgreSQL password                       |
| `DB_HOST`           | Database host (`db` in Docker)            |
| `DB_PORT`           | Database port (`5432` internal)           |
| `POSTGRES_DB`       | PostgreSQL container init — database name |
| `POSTGRES_USER`     | PostgreSQL container init — user          |
| `POSTGRES_PASSWORD` | PostgreSQL container init — password      |

---

## Postman Collection

Import `postman/EdTech_ERP.postman_collection.json` into Postman. The collection includes pre-configured variables for tenant IDs and auth tokens. Run `seed_data` first to populate test data.

---

## License

MIT