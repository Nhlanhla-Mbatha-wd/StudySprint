import sqlite3
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)
DATABASE = "study.db"


def init_db():
    connection = sqlite3.connect(DATABASE)
    connection.execute(
        "CREATE TABLE IF NOT EXISTS tasks "
        "(id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "task TEXT NOT NULL, "
        "completed INTEGER NOT NULL DEFAULT 0)"
    )

    columns = [
        row[1]
        for row in connection.execute("PRAGMA table_info(tasks)").fetchall()
    ]

    if "completed" not in columns:
        connection.execute(
            "ALTER TABLE tasks ADD COLUMN completed INTEGER NOT NULL DEFAULT 0"
        )

    connection.commit()
    connection.close()


init_db()


@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":
        task = request.form.get("task", "").strip()

        if task:
            connection = sqlite3.connect(DATABASE)
            connection.execute(
                "INSERT INTO tasks (task) VALUES (?)",
                (task,)
            )
            connection.commit()
            connection.close()

        return redirect(url_for("home"))

    connection = sqlite3.connect(DATABASE)
    tasks = connection.execute(
        "SELECT id, task, completed FROM tasks ORDER BY id"
    ).fetchall()
    connection.close()

    completed_count = sum(task[2] for task in tasks)
    total_count = len(tasks)

    return render_template(
        "index.html",
        tasks=tasks,
        completed_count=completed_count,
        total_count=total_count
    )


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    connection = sqlite3.connect(DATABASE)
    connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    connection.commit()
    connection.close()

    return redirect(url_for("home"))


@app.route("/toggle/<int:task_id>", methods=["POST"])
def toggle_task(task_id):
    connection = sqlite3.connect(DATABASE)
    connection.execute(
        "UPDATE tasks SET completed = 1 - completed WHERE id = ?",
        (task_id,)
    )
    connection.commit()
    connection.close()

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)




