import sqlite3

from werkzeug.security import generate_password_hash, check_password_hash


DATABASE = "projecthub.db"


# =========================================================
# POMOCNICZA FUNKCJA POŁĄCZENIA
# =========================================================

def get_connection():
    conn = sqlite3.connect(DATABASE)

    # SQLite domyślnie nie wymusza FOREIGN KEY.
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# =========================================================
# USERS
# =========================================================

def create_table_users():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def add_accounts(login, password):
    conn = get_connection()
    cursor = conn.cursor()

    hashed_password = generate_password_hash(password)

    cursor.execute("""
        INSERT INTO users (login, password)
        VALUES (?, ?)
    """, (
        login,
        hashed_password
    ))

    conn.commit()
    conn.close()


def login_user(login, password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM users
        WHERE login = ?
    """, (login,))

    user = cursor.fetchone()

    conn.close()

    if not user:
        return None

    if check_password_hash(user[2], password):
        return user

    return None


def login_check(login):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM users
        WHERE login = ?
    """, (login,))

    user = cursor.fetchone()

    conn.close()

    return user


def get_user_by_id(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM users
        WHERE id = ?
    """, (user_id,))

    user = cursor.fetchone()

    conn.close()

    return user


def search_user_by_login(login):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM users
        WHERE login = ?
    """, (login,))

    user = cursor.fetchone()

    conn.close()

    return user


# =========================================================
# PROJECTS
# =========================================================

def projects_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT UNIQUE NOT NULL,
            description TEXT NOT NULL,
            status TEXT NOT NULL,
            owner_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (owner_id)
                REFERENCES users(id)
                ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def add_project(title, description, status, owner_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO projects (
            title,
            description,
            status,
            owner_id
        )
        VALUES (?, ?, ?, ?)
    """, (
        title,
        description,
        status,
        owner_id
    ))

    conn.commit()
    conn.close()


def check_title(title):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM projects
        WHERE title = ?
    """, (title,))

    project = cursor.fetchone()

    conn.close()

    return project


def get_evry_projects_by_user_id(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM projects
        WHERE owner_id = ?
        ORDER BY created_at DESC
    """, (user_id,))

    projects = cursor.fetchall()

    conn.close()

    return projects


def get_project_by_id(project_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM projects
        WHERE id = ?
    """, (project_id,))

    project = cursor.fetchone()

    conn.close()

    return project


def edit_projects(description, project_id, owner_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE projects
        SET description = ?
        WHERE id = ?
          AND owner_id = ?
    """, (
        description,
        project_id,
        owner_id
    ))

    conn.commit()
    conn.close()


def delete_project(project_id, owner_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM projects
        WHERE id = ?
          AND owner_id = ?
    """, (
        project_id,
        owner_id
    ))

    conn.commit()
    conn.close()


# =========================================================
# PROJECT MEMBERS
# =========================================================

def project_members():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS project_members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,

            UNIQUE(project_id, user_id),

            FOREIGN KEY (project_id)
                REFERENCES projects(id)
                ON DELETE CASCADE,

            FOREIGN KEY (user_id)
                REFERENCES users(id)
                ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def add_member(project_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO project_members (
            project_id,
            user_id
        )
        VALUES (?, ?)
    """, (
        project_id,
        user_id
    ))

    conn.commit()
    conn.close()


def get_projects_by_member_id(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            projects.id,
            projects.title,
            projects.description,
            projects.status,
            projects.owner_id,
            projects.created_at
        FROM projects

        INNER JOIN project_members
            ON projects.id = project_members.project_id

        WHERE project_members.user_id = ?

        ORDER BY projects.created_at DESC
    """, (user_id,))

    projects = cursor.fetchall()

    conn.close()

    return projects


def is_member_project(project_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM project_members
        WHERE project_id = ?
          AND user_id = ?
    """, (
        project_id,
        user_id
    ))

    member = cursor.fetchone()

    conn.close()

    return member


def get_members_of_project(project_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            users.id,
            users.login
        FROM users

        INNER JOIN project_members
            ON users.id = project_members.user_id

        WHERE project_members.project_id = ?

        ORDER BY users.login ASC
    """, (project_id,))

    members = cursor.fetchall()

    conn.close()

    return members


def delete_members(project_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM project_members
        WHERE project_id = ?
          AND user_id = ?
    """, (
        project_id,
        user_id
    ))

    conn.commit()
    conn.close()


# =========================================================
# TASKS
# =========================================================

def create_tasks_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT NOT NULL,
            priority TEXT NOT NULL,
            deadline TEXT NOT NULL,
            project_id INTEGER NOT NULL,
            assigned_user_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (project_id)
                REFERENCES projects(id)
                ON DELETE CASCADE,

            FOREIGN KEY (assigned_user_id)
                REFERENCES users(id)
                ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def add_task(
    title,
    description,
    status,
    priority,
    deadline,
    project_id,
    assigned_user_id
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO tasks (
            title,
            description,
            status,
            priority,
            deadline,
            project_id,
            assigned_user_id
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        title,
        description,
        status,
        priority,
        deadline,
        project_id,
        assigned_user_id
    ))

    conn.commit()
    conn.close()


def get_task_by_id(task_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM tasks
        WHERE id = ?
    """, (task_id,))

    task = cursor.fetchone()

    conn.close()

    return task


def get_evry_task(project_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM tasks
        WHERE project_id = ?
        ORDER BY created_at DESC
    """, (project_id,))

    tasks = cursor.fetchall()

    conn.close()

    return tasks


def get_your_task(assigned_user_id, project_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM tasks
        WHERE assigned_user_id = ?
          AND project_id = ?
        ORDER BY created_at DESC
    """, (
        assigned_user_id,
        project_id
    ))

    tasks = cursor.fetchall()

    conn.close()

    return tasks


def get_user_in_task(task_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            users.id,
            users.login
        FROM users

        INNER JOIN tasks
            ON users.id = tasks.assigned_user_id

        WHERE tasks.id = ?
    """, (task_id,))

    user = cursor.fetchone()

    conn.close()

    return user


def edit_task(
    title,
    description,
    status,
    priority,
    deadline,
    assigned_user_id,
    task_id,
    project_id
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE tasks

        SET
            title = ?,
            description = ?,
            status = ?,
            priority = ?,
            deadline = ?,
            assigned_user_id = ?

        WHERE id = ?
          AND project_id = ?
    """, (
        title,
        description,
        status,
        priority,
        deadline,
        assigned_user_id,
        task_id,
        project_id
    ))

    conn.commit()
    conn.close()


def delete_task(task_id, project_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM tasks
        WHERE id = ?
          AND project_id = ?
    """, (
        task_id,
        project_id
    ))

    conn.commit()
    conn.close()


# =========================================================
# COMMENTS
# =========================================================

def create_comment_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            comment TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (task_id)
                REFERENCES tasks(id)
                ON DELETE CASCADE,

            FOREIGN KEY (user_id)
                REFERENCES users(id)
                ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def add_comment(task_id, user_id, comment):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO comments (
            task_id,
            user_id,
            comment
        )
        VALUES (?, ?, ?)
    """, (
        task_id,
        user_id,
        comment
    ))

    conn.commit()
    conn.close()


def get_comments_by_task_id(task_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM comments
        WHERE task_id = ?
        ORDER BY created_at ASC
    """, (task_id,))

    comments = cursor.fetchall()

    conn.close()

    return comments


def get_comments_by_id(comment_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM comments
        WHERE id = ?
    """, (comment_id,))

    comment = cursor.fetchone()

    conn.close()

    return comment


def comment_user_id(comment_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            users.id,
            users.login
        FROM users

        INNER JOIN comments
            ON users.id = comments.user_id

        WHERE comments.id = ?
    """, (comment_id,))

    user = cursor.fetchone()

    conn.close()

    return user


def edit_comment(
    comment,
    comment_id,
    task_id
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE comments
        SET comment = ?
        WHERE id = ?
          AND task_id = ?
    """, (
        comment,
        comment_id,
        task_id
    ))

    conn.commit()
    conn.close()


def delete_comment(
    comment_id,
    task_id
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM comments
        WHERE id = ?
          AND task_id = ?
    """, (
        comment_id,
        task_id
    ))

    conn.commit()
    conn.close()