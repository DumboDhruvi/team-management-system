# Changelog

All notable changes to **Team Management System** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-21

### Security
- Replaced hardcoded Django `SECRET_KEY`, `DEBUG=True`, `ALLOWED_HOSTS`, and MySQL credentials in `management/management/settings.py` with environment variable configuration (`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DB_*`).
- Defaulted database engine to **SQLite** for safe zero-setup offline development and CI while retaining optional MySQL support via env vars.
- Added team-membership authorization checks on `add_members` and `remove_members` (returns HTTP 403 for non-members).

### Fixed
- Set `LOGIN_URL = "login"` so `@login_required` redirects properly to `/signin/` instead of 404 `/accounts/login/`.
- Added empty-field and duplicate-username validation to `signup` and empty-name validation to `create_team`.
- Added `_get_or_create_employee()` helper so admin/superusers without an `Employee` profile do not hit 404 on team views.
- Cleaned unused imports (`JsonResponse`, `csrf_exempt`) and duplicate `{% load static %}` tag in `base.html`.
- Removed mandatory C-extension `mysqlclient` from default `requirements.txt` so installs succeed without system MySQL headers.

### Added
- Modernized responsive `base.html` navigation (with My Teams, All Teams, Employees, Create Team, Sign Up, Logout links) and refreshed `static/styles.css`.
- Enhanced Django Admin registration for `Employee` and `Team`.
- Offline Django `TestCase` suite (`management/core/tests.py`) covering auth, validation, RBAC permissions, team CRUD, and member search/add/remove flows.
- GitHub Actions CI workflow (`.github/workflows/ci.yml`) running `ruff check`, `manage.py check`, and `manage.py test` on Python 3.11 & 3.12.
- Root `README.md`, full SPDX MIT `LICENSE`, `.env.example`, `.gitignore`, and `CHANGELOG.md`.
