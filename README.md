# Task & Project Management System — Django Overdue Service

Dedicated **Django + Django REST Framework** microservice that shares the MySQL database with the Laravel backend to handle **overdue task detection and state-transition enforcement**.

## Business Rules Enforced
1. **Automatic Overdue Detection**: Any task past its `due_date` and not marked `DONE` or `CLOSED` automatically becomes `OVERDUE`.
2. **No Return to WIP**: Tasks in `OVERDUE` status cannot transition back to `IN_PROGRESS` (returns HTTP `422`).
3. **Admin-Only Closure**: Only `admin` users can close (`CLOSED`) an `OVERDUE` task (non-admins receive HTTP `403`).

## Setup Instructions
1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Configure environment:
   ```bash
   cp .env.example .env
   ```
   Update `.env` with the shared MySQL database credentials (`DB_NAME=task_management_system`).
3. Run the overdue sync management command (can be scheduled via cron):
   ```bash
   python manage.py mark_overdue_tasks
   ```
4. Start the Django service:
   ```bash
   python manage.py runserver 8001
   ```

## Endpoints
- `GET /api/health/` — Health check
- `POST /api/overdue/sync/` — Trigger automatic overdue scan
- `GET /api/overdue/tasks/` — List all `OVERDUE` tasks
- `POST /api/overdue/tasks/{id}/transition/` — Validate & transition task status
- `POST /api/overdue/tasks/{id}/close/` — Close an overdue task (Admin only)

## Running Tests
```bash
python manage.py test
```

