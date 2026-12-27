# Django backend

From the project root in PowerShell

```powershell
Set-Location backend
..\.venv\Scripts\Activate.ps1
python manage.py runserver
```

The API listens on `http://127.0.0.1:8000`. Install dependencies and run migrations first using the root [setup instructions](../README.md).

If activation is blocked, run `../.venv/Scripts/python.exe manage.py runserver` from this directory.
