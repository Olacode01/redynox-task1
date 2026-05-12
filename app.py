`# ============================================================
# TASK 1: Task Management System - REST API
# Built with Flask + SQLite
# Author:  Toheeb Olanrewaju Olagoke Intern ID: RDXINTTOHEWH86E
# ============================================================

from flask import Flask, request, jsonify
from database import init_db, get_db_connection
import sqlite3

# Create the Flask app
app = Flask(__name__)

# Initialize the database when the app starts
init_db()

# ─────────────────────────────────────────
# HELPER FUNCTION: Validate task input
# ─────────────────────────────────────────
def validate_task(data):
    """Check that required fields are present and not empty."""
    errors = []
    if not data.get("title") or data["title"].strip() == "":
        errors.append("Title is required and cannot be empty.")
    if "status" in data and data["status"] not in ["pending", "in_progress", "completed"]:
        errors.append("Status must be one of: pending, in_progress, completed.")
    return errors


# ─────────────────────────────────────────
# ROUTE 1: GET /tasks - Get all tasks
# ─────────────────────────────────────────
@app.route("/tasks", methods=["GET"])
def get_tasks():
    """Return a list of all tasks in the database."""
    try:
        conn = get_db_connection()
        tasks = conn.execute("SELECT * FROM tasks").fetchall()
        conn.close()

        # Convert each row into a dictionary so it can be returned as JSON
        task_list = [dict(task) for task in tasks]
        return jsonify({"success": True, "tasks": task_list, "count": len(task_list)}), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ─────────────────────────────────────────
# ROUTE 2: GET /tasks/<id> - Get one task
# ─────────────────────────────────────────
@app.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    """Return a single task by its ID."""
    try:
        conn = get_db_connection()
        task = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        conn.close()

        if task is None:
            return jsonify({"success": False, "error": f"Task with ID {task_id} not found."}), 404

        return jsonify({"success": True, "task": dict(task)}), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ─────────────────────────────────────────
# ROUTE 3: POST /tasks - Create a new task
# ─────────────────────────────────────────
@app.route("/tasks", methods=["POST"])
def create_task():
    """Create a new task. Requires a JSON body with at least a 'title'."""
    try:
        data = request.get_json()

        # Make sure the request has JSON data
        if not data:
            return jsonify({"success": False, "error": "Request body must be JSON."}), 400

        # Validate the input
        errors = validate_task(data)
        if errors:
            return jsonify({"success": False, "errors": errors}), 400

        title = data["title"].strip()
        description = data.get("description", "").strip()
        status = data.get("status", "pending")  # Default status is 'pending'

        conn = get_db_connection()
        cursor = conn.execute(
            "INSERT INTO tasks (title, description, status) VALUES (?, ?, ?)",
            (title, description, status)
        )
        conn.commit()
        new_id = cursor.lastrowid

        # Fetch the newly created task to return it
        task = conn.execute("SELECT * FROM tasks WHERE id = ?", (new_id,)).fetchone()
        conn.close()

        return jsonify({"success": True, "message": "Task created!", "task": dict(task)}), 201

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ─────────────────────────────────────────
# ROUTE 4: PUT /tasks/<id> - Update a task
# ─────────────────────────────────────────
@app.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    """Update an existing task by its ID."""
    try:
        conn = get_db_connection()
        task = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()

        if task is None:
            conn.close()
            return jsonify({"success": False, "error": f"Task with ID {task_id} not found."}), 404

        data = request.get_json()
        if not data:
            conn.close()
            return jsonify({"success": False, "error": "Request body must be JSON."}), 400

        # Validate if status is being changed
        errors = validate_task(data) if "title" in data or "status" in data else []
        if errors:
            conn.close()
            return jsonify({"success": False, "errors": errors}), 400

        # Use existing values if no new value is provided (partial update support)
        title = data.get("title", task["title"]).strip()
        description = data.get("description", task["description"]).strip()
        status = data.get("status", task["status"])

        conn.execute(
            "UPDATE tasks SET title = ?, description = ?, status = ? WHERE id = ?",
            (title, description, status, task_id)
        )
        conn.commit()

        updated_task = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        conn.close()

        return jsonify({"success": True, "message": "Task updated!", "task": dict(updated_task)}), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ─────────────────────────────────────────
# ROUTE 5: DELETE /tasks/<id> - Delete task
# ─────────────────────────────────────────
@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    """Delete a task by its ID."""
    try:
        conn = get_db_connection()
        task = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()

        if task is None:
            conn.close()
            return jsonify({"success": False, "error": f"Task with ID {task_id} not found."}), 404

        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        conn.close()

        return jsonify({"success": True, "message": f"Task {task_id} deleted successfully."}), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ─────────────────────────────────────────
# HOME ROUTE - just a welcome message
# ─────────────────────────────────────────
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Welcome to the Task Management API!",
        "endpoints": {
            "GET /tasks": "Get all tasks",
            "GET /tasks/<id>": "Get one task",
            "POST /tasks": "Create a task",
            "PUT /tasks/<id>": "Update a task",
            "DELETE /tasks/<id>": "Delete a task"
        }
    }), 200


# Run the app
if __name__ == "__main__":
    print("🚀 Task Management API is running at http://127.0.0.1:5000")
    app.run(debug=True)
