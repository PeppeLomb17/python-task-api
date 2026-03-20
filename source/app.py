import json
import os

import redis
from flask import Flask, jsonify, request

app = Flask(__name__)

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
TASKS_KEY = os.getenv("TASKS_KEY", "tasks")
API_KEY = os.getenv("API_KEY", "my-secret-key")
APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
APP_PORT = int(os.getenv("APP_PORT", "5000"))
FLASK_DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    decode_responses=True,
)


def load_tasks():
    tasks_data = redis_client.get(TASKS_KEY)

    if tasks_data is None:
        initial_tasks = [
            {
                "id": 1,
                "titolo": "Studiare TCP",
                "completato": False,
            },
            {
                "id": 2,
                "titolo": "ripassare Flask",
                "completato": True,
            },
        ]
        save_tasks(initial_tasks)
        return initial_tasks

    return json.loads(tasks_data)


def save_tasks(tasks):
    redis_client.set(TASKS_KEY, json.dumps(tasks, ensure_ascii=False))


def check_api_key():
    provided_key = request.headers.get("X-API-Key")

    if provided_key != API_KEY:
        return jsonify({"error": "Unauthorized"}), 401

    return None


@app.route("/")
def home():
    return jsonify({"message": "Task API is running"})


@app.route("/tasks", methods=["GET"])
def get_tasks():
    auth_error = check_api_key()
    if auth_error is not None:
        return auth_error

    tasks = load_tasks()
    return jsonify(tasks)


@app.route("/tasks", methods=["POST"])
def create_task():
    auth_error = check_api_key()
    if auth_error is not None:
        return auth_error

    tasks = load_tasks()
    data = request.get_json()

    if data is None:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    titolo = data.get("titolo")
    completato = data.get("completato", False)

    if titolo is None or titolo == "":
        return jsonify({"error": "Field 'titolo' is required"}), 400

    new_id = 1
    if tasks:
        new_id = tasks[-1]["id"] + 1

    new_task = {
        "id": new_id,
        "titolo": titolo,
        "completato": completato,
    }

    tasks.append(new_task)
    save_tasks(tasks)

    return jsonify(new_task), 201


@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    auth_error = check_api_key()
    if auth_error is not None:
        return auth_error

    tasks = load_tasks()

    for index, task in enumerate(tasks):
        if task["id"] == task_id:
            deleted_task = tasks.pop(index)
            save_tasks(tasks)
            return jsonify(deleted_task), 200

    return jsonify({"error": "Task not found"}), 404


if __name__ == "__main__":
    app.run(host=APP_HOST, port=APP_PORT, debug=FLASK_DEBUG)