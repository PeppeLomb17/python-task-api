

# Python Task API

A production-minded learning project that evolves from a simple Flask REST API into a Dockerized multi-service application with Redis-backed persistence and API key protection.

This repository demonstrates the full development path of a small backend service:
- designing REST endpoints
- handling JSON requests and responses
- implementing CRUD operations
- persisting data locally, then migrating to Redis
- containerizing the application with Docker
- orchestrating multiple services with Docker Compose
- protecting endpoints with a custom API key header

It is intentionally structured as a hands-on backend engineering exercise, with clear architectural progression and practical testing using `curl`.

---

## Why this project matters

This project is useful as a recruiter-facing portfolio piece because it shows more than basic Python scripting. It demonstrates the ability to:

- build a real HTTP service with Flask
- design and expose REST endpoints
- validate client input and return proper HTTP status codes
- move from in-memory data to file-based persistence
- evolve an application toward service-based architecture
- containerize an application and run it consistently across environments
- integrate an external data store (Redis)
- apply basic access control using HTTP headers
- test backend behavior from the command line

In short, this repository shows the transition from “Python program” to “backend service”.

---

## Project overview

The API manages a list of tasks (todo items). Each task follows this structure:

```json
{
  "id": 1,
  "titolo": "studiare TCP",
  "completato": false
}
```

The system supports:
- listing all tasks
- creating a new task
- deleting an existing task

The final version of the project runs with two services:
- **app** → Flask REST API
- **redis** → persistence layer for tasks

Protected endpoints require a custom header:

```http
X-API-Key: my-secret-key
```

---

## Final architecture

```text
Client (curl / browser)
        |
        v
   Flask REST API
        |
        v
      Redis
```

### Service responsibilities

#### Flask app
The Flask service is responsible for:
- receiving HTTP requests
- routing requests to the correct Python function
- validating request data
- returning JSON responses
- reading and writing task data through Redis
- enforcing API key checks on protected endpoints

#### Redis
The Redis service is responsible for:
- storing task data outside the Flask process
- preserving application state independently of request handling logic
- acting as a dedicated persistence service in the Docker Compose setup

---

## Tech stack

- **Python 3**
- **Flask**
- **Redis (Python client + Redis server)**
- **Docker**
- **Docker Compose**
- **curl**

---

## Features

### 1. REST API endpoints
The project exposes the following endpoints:

#### `GET /`
Basic health/status endpoint.

Response example:

```json
{
  "message": "Task API is running"
}
```

#### `GET /tasks`
Returns the list of tasks.

Protected by `X-API-Key`.

#### `POST /tasks`
Creates a new task from JSON request data.

Protected by `X-API-Key`.

Expected request body:

```json
{
  "titolo": "studiare Redis",
  "completato": false
}
```

#### `DELETE /tasks/<id>`
Deletes a task by numeric ID.

Protected by `X-API-Key`.

---

### 2. Input validation
The API performs basic validation, including:
- rejecting missing or invalid JSON payloads
- requiring the `titolo` field
- returning structured JSON errors
- using appropriate HTTP status codes

Example validation error:

```json
{
  "error": "Field 'titolo' is required"
}
```

---

### 3. HTTP status code handling
The application uses meaningful status codes, including:

- `200 OK` → successful read/delete operations
- `201 Created` → successful creation of a new task
- `400 Bad Request` → invalid or missing request data
- `401 Unauthorized` → missing or incorrect API key
- `404 Not Found` → requested task does not exist

This is an important backend engineering detail, because it shows that the API does not just “work”, but communicates clearly with the client.

---

### 4. Persistence evolution
This project was developed in stages, and that evolution is itself part of its value.

#### Stage 1 — In-memory list
Tasks were initially stored in a Python list inside `app.py`.

This made it easy to:
- prototype endpoints quickly
- understand routing and JSON responses
- validate CRUD logic before introducing persistence complexity

#### Stage 2 — JSON file persistence
Tasks were then persisted in `tasks.json`.

This introduced:
- separation between code and data
- persistence across server restarts
- file-based storage logic using `json.load()` and `json.dump()`

#### Stage 3 — Redis persistence
The final version replaces file-based persistence with Redis.

This demonstrates:
- migration from local storage to service-based storage
- communication between containers
- architectural separation between API layer and data layer

---

## Security layer: API key authentication

The project adds a basic authentication mechanism using a custom HTTP header:

```http
X-API-Key: my-secret-key
```

### What it demonstrates
This is not meant to be enterprise-grade authentication. Instead, it demonstrates the backend concept of:
- inspecting request headers
- denying unauthorized access
- protecting selected endpoints
- returning correct authentication errors

### Protected routes
The following routes require the API key:
- `GET /tasks`
- `POST /tasks`
- `DELETE /tasks/<id>`

The root endpoint `GET /` remains unprotected as a simple service status endpoint.

Example unauthorized response:

```json
{
  "error": "Unauthorized"
}
```

---

## Dockerization

The application is containerized with a `Dockerfile` so it can run in a reproducible environment.

### What the Dockerfile does
The Dockerfile:
- starts from a lightweight Python base image
- sets a working directory inside the container
- copies project files
- installs dependencies from `requirements.txt`
- exposes port `5000`
- launches the Flask application

### Why this matters
This shows the ability to package an application so it can run consistently outside the local machine setup.

That is a key professional skill in backend and platform-oriented roles.

---

## Docker Compose orchestration

The project uses Docker Compose to coordinate two services:

- `app`
- `redis`

### Why Compose is important
Docker Compose allows the project to move from a single-container workflow to a multi-service workflow.

This demonstrates:
- service orchestration
- internal container networking
- environment consistency
- external dependency management

### Important networking concept
Inside Docker Compose, services communicate using service names as hostnames.

That means the Flask application connects to Redis using:

```python
REDIS_HOST = "redis"
```

not `localhost`.

This is a very important container networking concept.

---

## Project structure

```text
task-api/
├── app.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── tasks.json
├── README.md
├── .gitignore
└── task/               # local virtual environment (not committed)
```

### File-by-file explanation

#### `app.py`
Core application logic.

Contains:
- Flask app initialization
- routes
- request parsing
- Redis integration
- API key checks
- CRUD logic

#### `Dockerfile`
Defines how to build the Flask app image.

#### `docker-compose.yml`
Defines the multi-service environment with Flask and Redis.

#### `requirements.txt`
Lists Python dependencies needed by the application.

#### `tasks.json`
Used during the JSON persistence stage of the project. It represents an important learning step in the project’s evolution, even though the final version uses Redis.

#### `.gitignore`
Excludes local development artifacts such as the virtual environment and Python cache files.

---

## API examples with `curl`

### Health check

```bash
curl http://127.0.0.1:5001/
```

### List tasks with API key

```bash
curl http://127.0.0.1:5001/tasks \
  -H "X-API-Key: my-secret-key"
```

### Create a task

```bash
curl -X POST http://127.0.0.1:5001/tasks \
  -H "Content-Type: application/json" \
  -H "X-API-Key: my-secret-key" \
  -d '{"titolo": "studiare API key", "completato": false}'
```

### Delete a task

```bash
curl -X DELETE http://127.0.0.1:5001/tasks/1 \
  -H "X-API-Key: my-secret-key"
```

### Unauthorized request example

```bash
curl http://127.0.0.1:5001/tasks
```

Expected response:

```json
{
  "error": "Unauthorized"
}
```

---

## How to run locally without Docker

Create and activate a virtual environment, then install dependencies:

```bash
python3 -m venv task
source task/bin/activate
pip install -r requirements.txt
```

Then run the app:

```bash
python app.py
```

---

## How to run with Docker Compose

Build and start the full system:

```bash
docker compose up --build
```

Then test the API from another terminal on:

```text
http://127.0.0.1:5001
```

---

## Engineering concepts demonstrated

This project demonstrates understanding of:

- RESTful API design
- HTTP methods and status codes
- JSON serialization and deserialization
- request body parsing in Flask
- custom header-based authentication
- CRUD patterns
- service decomposition
- state persistence strategies
- Redis integration
- Docker image creation
- container networking
- multi-service orchestration with Docker Compose

---

## What I learned building this project

While developing this project, I practiced the full lifecycle of a backend service:
- starting from a simple local Flask API
- validating behavior with `curl`
- moving from in-memory state to persistent storage
- migrating persistence from local file to Redis
- containerizing the application
- orchestrating dependent services
- protecting endpoints with basic authentication

This project helped reinforce both software engineering fundamentals and practical backend infrastructure concepts.

---

## Possible future improvements

There are several natural next steps that could evolve this project further:

- move the API key into environment variables instead of hardcoding it
- add update endpoints such as `PUT /tasks/<id>` or `PATCH /tasks/<id>`
- introduce schema validation with a library such as Pydantic or Marshmallow
- add structured logging
- add automated tests with `pytest`
- add a production WSGI server such as Gunicorn
- add persistent Redis volumes in Compose
- document the API with OpenAPI / Swagger
- separate business logic from route handlers into service modules

These would be strong next steps toward a more production-oriented backend service.

---

## Recruiter summary

This project is a compact but complete backend engineering exercise.

It shows the ability to:
- build a REST API from scratch
- design meaningful endpoints and status codes
- evolve persistence architecture over time
- integrate external services
- containerize and orchestrate a multi-service system
- apply basic API protection

It is especially relevant for entry-level or junior roles involving:
- Python backend development
- Flask APIs
- Dockerized services
- Redis integration
- backend engineering fundamentals

---

## License

This project is for educational and portfolio purposes.