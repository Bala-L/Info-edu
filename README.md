# Python Backend (FastAPI)

This is a Python port of the Node.js backend, with the same API paths and XML/JSON response behavior.

## Run

```bat
cd /d C:\Users\punni\Documents\Python\info-edu-backend\python-backend
start-python-backend.bat
```

By default it runs on `http://localhost:8001`.

## Notes

- Reads DB/JWT config from:
  - `python-backend/.env` (if present)
  - otherwise `backend/.env`
- Supports:
  - `?format=xml` OR `Accept: application/xml` for XML response
  - JSON and XML request bodies for POST APIs
- Static assets are served from `backend/public` at `/assets`.
