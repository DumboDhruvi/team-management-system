# Team Management System

[![CI](https://github.com/DumboDhruvi/team-management-system/actions/workflows/ci.yml/badge.svg)](https://github.com/DumboDhruvi/team-management-system/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![Django 5.1+](https://img.shields.io/badge/Django-5.1%2B-092E20.svg)](https://www.djangoproject.com/)
[![Release](https://img.shields.io/github/v/release/DumboDhruvi/team-management-system)](https://github.com/DumboDhruvi/team-management-system/releases)

A clean, role-aware **Django** web application for managing employees, creating teams, searching directories, and controlling team membership. Configured for **zero-setup SQLite** out of the box with optional MySQL support via environment variables.

---

## Features

- **User Authentication & Profiles:** Sign up (with duplicate-username & empty-field validation), sign in, sign out, and automatic `Employee` profile linking.
- **Team CRUD & Membership Control:** Create teams, inspect member rosters, and search/add/remove employees. Team viewing and membership edits enforce HTTP 403 permission checks for non-members.
- **Organization Directory:** Browse all employees (`/employees/`) and all teams (`/all_teams/`).
- **Zero-Setup SQLite + Optional MySQL:** Runs immediately with SQLite for local dev and CI; switch to MySQL cleanly using `DB_*` environment variables.
- **Modern Responsive UI:** Unified `base.html` layout and clean CSS stylesheet (`management/static/styles.css`).
- **Admin Console:** Registered `Employee` and `Team` models with search fields and list columns.

---

## Project Structure

```text
.github/workflows/ci.yml        # GitHub Actions CI (ruff + Django check + tests)
management/
  manage.py                     # Django CLI entry point
  requirements.txt              # Python dependencies
  management/
    settings.py                 # Env-driven Django settings (SQLite default / optional MySQL)
    urls.py                     # Root URL configuration
  core/
    models.py                   # Employee & Team models (M2M relationship)
    views.py                    # Auth, team CRUD, permission checks, member management
    urls.py                     # Application routes
    admin.py                    # Django admin registrations
    tests.py                    # Offline Django TestCase suite
  templates/                    # Responsive HTML templates extending base.html
  static/styles.css             # Modern stylesheet
.env.example                    # Example environment variable configuration
CHANGELOG.md                    # Version history
LICENSE                         # MIT License
```

---

## Quickstart

```bash
git clone https://github.com/DumboDhruvi/team-management-system.git
cd team-management-system

python3 -m venv .venv
source .venv/bin/activate
pip install -r management/requirements.txt

cd management
python manage.py migrate
python manage.py runserver
```

Visit `http://127.0.0.1:8000/`.

---

## Configuration

Copy `.env.example` to `.env` (or export variables in your environment) for production deployments:

| Variable | Default | Description |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | *(dev fallback)* | Cryptographic secret key (always override in production) |
| `DJANGO_DEBUG` | `true` | Enable/disable Django debug mode |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,testserver` | Comma-separated allowed hosts |
| `DJANGO_DB_PATH` | `management/db.sqlite3` | Custom SQLite database path |
| `DB_ENGINE` | `django.db.backends.sqlite3` | Set to `django.db.backends.mysql` for MySQL |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` | `employee` / *(empty)* | MySQL credentials (install `mysqlclient` if enabled) |
| `DB_HOST` / `DB_PORT` | `localhost` / `3306` | MySQL server host and port |

---

## Running Tests & Quality Checks

```bash
pip install ruff
ruff check --select E,F,W --ignore E501 management/core management/management management/manage.py
cd management
python manage.py check
python manage.py test --verbosity=2
```

---

## License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.
