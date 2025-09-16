# Task Management Django App

1. Create virtualenv, install requirements: `pip install -r requirements.txt`
2. Run migrations: `python manage.py makemigrations && python manage.py migrate`
3. Create a superuser: `python manage.py createsuperuser` and set `role` to 'superadmin' in admin.
4. Run server: `python manage.py runserver`

API endpoints:
- POST /api/token/ -> obtain JWT (username & password)
- POST /api/token/refresh/ -> refresh token
- GET /api/tasks/ -> list tasks (for current user/admin/superadmin)
- PUT /api/tasks/<id>/ -> update task (to mark completed include completion_report & worked_hours)
- GET /api/tasks/<id>/report/ -> view task report (admin & superadmin only)

Panel pages:
- /login/
- /panel/tasks/
- /panel/admin/
- /panel/superadmin/

Note: The frontend forms do simple POST to API URLs; adapt as needed.
