# mysite — Dockerized Todo App

A small full-stack todo app used as a Docker / Docker Compose learning project. Three services wired together: a static HTML frontend served by nginx, a FastAPI backend, and a MongoDB database.

---

## Architecture

```
                          ┌──────────────────────────┐
  Browser  ──HTTP──▶      │  frontend (nginx :80)    │
                          │  serves static/index.html│
                          └─────────────┬────────────┘
                                        │ fetch http://localhost:8000
                                        ▼
                          ┌──────────────────────────┐
                          │  backend (FastAPI :8000) │
                          │  uvicorn + motor (async) │
                          └─────────────┬────────────┘
                                        │ MongoDB wire protocol
                                        ▼
                          ┌──────────────────────────┐
                          │  mongodb (mongo:7.0.12)  │
                          │  volume: mongodb_data    │
                          └──────────────────────────┘
```

| Service  | Image                                        | Port    | Built from        |
|----------|----------------------------------------------|---------|-------------------|
| frontend | `ahmedmostafadev12/dockertotrrial:frontend`  | `80`    | `./frontend`      |
| backend  | `ahmedmostafadev12/dockertotrrial:backend`   | `8000`  | `./backend`       |
| mongodb  | `mongo:7.0.12` (official)                    | `27017` | n/a — pulled      |

---

## Project layout

```
custom_image/
├── docker-compose.yml
├── README.md
├── backend/
│   ├── Dockerfile             # multi-stage: builder + runner
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── .env                   # MONGO_URL, MONGO_DB (NOT committed)
│   └── src/
│       └── mysite/
│           └── main.py        # FastAPI app
├── frontend/
│   ├── Dockerfile             # nginx:1.27.0 + static files
│   └── static/
│       └── index.html
└── mongodb/
    └── .env                   # root credentials (NOT committed)
```

---

## Prerequisites

- Docker Desktop (or Docker Engine + Compose v2)
- A Docker Hub account if you want to push images

---

## Configuration

Two `.env` files are required at runtime. They are **not** baked into the images.

### `mongodb/.env`

```env
MONGO_INITDB_ROOT_USERNAME=root
MONGO_INITDB_ROOT_PASSWORD=example
```

### `backend/.env`

```env
MONGO_URL=mongodb://root:example@mongodb:27017/?authSource=admin
MONGO_DB=mysite
```

The hostname `mongodb` resolves over the default Compose network. Username/password must match `mongodb/.env`.

> **Security note**: do not commit real credentials. Add a `.env.example` to the repo and keep the real `.env` files in `.gitignore`.

---

## Running locally

From the project root:

```powershell
docker compose up --build
```

Then open:

- Frontend: http://localhost
- Backend API: http://localhost:8000
- API docs (Swagger UI): http://localhost:8000/docs

Stop with `Ctrl+C`, or in another terminal:

```powershell
docker compose down            # stop containers, keep data
docker compose down -v         # also delete the mongodb_data volume
```

---

## API

Base URL: `http://localhost:8000`

| Method | Path             | Body                | Returns                       |
|--------|------------------|---------------------|-------------------------------|
| GET    | `/todos`         | —                   | `[{ id, text }, ...]`         |
| POST   | `/todos`         | `{ "text": "..." }` | `{ id, text }`                |
| DELETE | `/todos/{id}`    | —                   | `{ id }`                      |

`id` is the Mongo `_id` serialized as a string.

---

## Development without Docker

If you want to iterate on the backend without rebuilding the image each time:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
$env:MONGO_URL="mongodb://root:example@localhost:27017/?authSource=admin"
$env:MONGO_DB="mysite"
uvicorn mysite.main:app --reload --app-dir src
```

You'll still need MongoDB running — either keep the compose stack up (`docker compose up mongodb`) and expose port 27017, or run a local Mongo.

---

## Pushing to Docker Hub

The two custom images already carry the right `image:` names in `docker-compose.yml`. You don't need a separate `docker tag` step.

```powershell
docker compose build
docker login
docker push ahmedmostafadev12/dockertotrrial:backend
docker push ahmedmostafadev12/dockertotrrial:frontend
```

`mongo:7.0.12` is the official image and is **not** pushed — Compose pulls it directly from Docker Hub.

### Pulling on another machine

```powershell
docker compose pull
docker compose up
```

The user still needs to supply the two `.env` files.

---

## Versioning tip

`:backend` and `:frontend` are tags, not versions — pushing again overwrites them. For real releases, also push a versioned tag:

```powershell
docker tag ahmedmostafadev12/dockertotrrial:backend  ahmedmostafadev12/dockertotrrial:backend-0.1.0
docker push ahmedmostafadev12/dockertotrrial:backend-0.1.0
```

Then pin compose to the version you want to deploy.

---

## Troubleshooting

| Symptom                                                           | Likely cause / fix                                                                                                  |
|-------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------|
| `pull access denied for mysite-backend`                           | Image not built locally and not on Hub. Run `docker compose build` first, or `docker compose pull`.                  |
| `failed to read dockerfile: open Dockerfile: no such file`        | Building from the wrong directory. Run `docker compose build` from the project root, or pass the right context.      |
| Frontend loads but todos don't show                               | CORS or wrong API URL. Open DevTools → Network. The frontend hits `http://localhost:8000`; backend must be reachable.|
| Backend logs show `ServerSelectionTimeoutError`                   | Mongo not up yet, or wrong `MONGO_URL`. Check `backend/.env` and that `mongodb` service is healthy.                  |
| `pip install --no-chache-dir` error                               | Typo in old Dockerfile (`chache` → `cache`). Already fixed.                                                          |
| Want to wipe data                                                 | `docker compose down -v` removes the `mongodb_data` volume.                                                          |

---

## License

Personal/learning project. No license specified.
