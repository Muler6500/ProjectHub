import os
# test branch

from flask import (
    Flask,
    render_template,
    request,
    url_for,
    redirect,
    flash,
    session,
)

from database import (
    create_table_users,
    add_accounts,
    login_user,
    login_check,
    get_user_by_id,

    add_project,
    check_title,
    projects_table,
    get_evry_projects_by_user_id,
    get_project_by_id,
    edit_projects,
    delete_project,

    project_members,
    add_member,
    search_user_by_login,
    get_projects_by_member_id,
    is_member_project,
    get_members_of_project,
    delete_members,

    create_tasks_table,
    add_task,
    get_evry_task,
    get_your_task,
    edit_task,
    get_task_by_id,
    delete_task,
    get_user_in_task,

    create_comment_table,
    add_comment,
    edit_comment,
    delete_comment,
    get_comments_by_task_id,
    get_comments_by_id,
    comment_user_id,
)

from decorators import login_required


app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "dev-secret-key-change-me"
)


# =========================
# TWORZENIE TABEL
# =========================

create_table_users()
projects_table()
project_members()
create_tasks_table()
create_comment_table()


# =========================
# FUNKCJE POMOCNICZE
# =========================

def has_project_access(project, user_id):
    """
    True, jeżeli użytkownik jest właścicielem
    albo członkiem projektu.
    """

    if not project:
        return False

    if project[4] == user_id:
        return True

    member = is_member_project(project[0], user_id)

    return bool(member)


def is_project_owner(project, user_id):
    if not project:
        return False

    return project[4] == user_id


def task_belongs_to_project(task, project_id):
    if not task:
        return False

    return task[6] == project_id


def comment_belongs_to_task(comment, task_id):
    if not comment:
        return False

    return comment[1] == task_id


# =========================
# STRONA GŁÓWNA
# =========================

@app.route("/")
def index():
    return render_template("index.html")


# =========================
# REJESTRACJA
# =========================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        login = request.form.get("login", "").strip()
        password = request.form.get("password", "").strip()

        if not login:
            flash("Login nie może być pusty")
            return redirect(url_for("register"))

        if not password:
            flash("Hasło nie może być puste")
            return redirect(url_for("register"))

        user = login_check(login)

        if user:
            flash("Ten login jest już zajęty")
            return redirect(url_for("register"))

        add_accounts(login, password)

        flash("Konto zostało utworzone")
        return redirect(url_for("login"))

    return render_template("register.html")


# =========================
# LOGOWANIE
# =========================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        login = request.form.get("login", "").strip()
        password = request.form.get("password", "").strip()

        if not login:
            flash("Login nie może być pusty")
            return redirect(url_for("login"))

        if not password:
            flash("Hasło nie może być puste")
            return redirect(url_for("login"))

        user = login_user(login, password)

        if not user:
            flash("Błędny login lub hasło")
            return redirect(url_for("login"))

        session["user_id"] = user[0]

        return redirect(url_for("profile"))

    return render_template("login.html")


# =========================
# WYLOGOWANIE
# =========================

@app.route("/logout")
@login_required
def logout():

    session.pop("user_id", None)

    flash("Zostałeś wylogowany")

    return redirect(url_for("index"))


# =========================
# PROFIL
# =========================

@app.route("/profile")
@login_required
def profile():

    user = get_user_by_id(session["user_id"])

    return render_template(
        "profile.html",
        user=user
    )


# =========================
# DODAWANIE PROJEKTU
# =========================

@app.route("/add_projects", methods=["GET", "POST"])
@login_required
def add_projects():

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        status = request.form.get("status", "").strip()

        owner_id = session["user_id"]

        if not title:
            flash("Tytuł nie może być pusty")
            return redirect(url_for("add_projects"))

        if not description:
            flash("Opis nie może być pusty")
            return redirect(url_for("add_projects"))

        allowed_statuses = {
            "Planowany",
            "Rozpoczęty",
            "Zakończony",
        }

        if status not in allowed_statuses:
            flash("Nieprawidłowy status projektu")
            return redirect(url_for("add_projects"))

        project = check_title(title)

        if project:
            flash("Projekt o takim tytule już istnieje")
            return redirect(url_for("add_projects"))

        add_project(
            title,
            description,
            status,
            owner_id
        )

        flash("Dodano projekt")

        return redirect(url_for("projects"))

    return render_template("add_project.html")


# =========================
# LISTA PROJEKTÓW
# =========================

@app.route("/projects")
@login_required
def projects():

    user_id = session["user_id"]

    user = get_user_by_id(user_id)

    owner_projects = get_evry_projects_by_user_id(
        user_id
    )

    members_projects = get_projects_by_member_id(
        user_id
    )

    return render_template(
        "projects.html",
        projects=owner_projects,
        members_projects=members_projects,
        user=user
    )


# =========================
# KONKRETNY PROJEKT
# =========================

@app.route("/project/<int:id>")
@login_required
def project(id):

    user_id = session["user_id"]

    project_data = get_project_by_id(id)

    if not project_data:
        flash("Projekt nie istnieje")
        return redirect(url_for("projects"))

    if not has_project_access(project_data, user_id):
        flash("Nie masz dostępu do tego projektu")
        return redirect(url_for("projects"))

    user = get_user_by_id(user_id)

    owner = get_user_by_id(
        project_data[4]
    )

    members = get_members_of_project(id)

    if is_project_owner(project_data, user_id):

        return render_template(
            "project.html",
            project=project_data,
            user=user,
            owner=owner,
            members=members
        )

    return render_template(
        "project_member.html",
        project=project_data,
        user=user,
        owner=owner
    )


# =========================
# EDYCJA PROJEKTU
# =========================

@app.route(
    "/edit_project_description/<int:id>",
    methods=["GET", "POST"]
)
@login_required
def edit_project_description(id):

    user_id = session["user_id"]

    project_data = get_project_by_id(id)

    if not project_data:
        flash("Projekt nie istnieje")
        return redirect(url_for("projects"))

    if not is_project_owner(project_data, user_id):
        flash("Nie masz uprawnień do edycji projektu")
        return redirect(url_for("project", id=id))

    if request.method == "POST":

        description = request.form.get(
            "description",
            ""
        ).strip()

        if not description:
            flash("Opis nie może być pusty")

            return redirect(
                url_for(
                    "edit_project_description",
                    id=id
                )
            )

        edit_projects(
            description,
            id,
            user_id
        )

        flash("Opis został zaktualizowany")

        return redirect(
            url_for("project", id=id)
        )

    return render_template(
        "edit_project_description.html",
        project=project_data
    )


# =========================
# USUWANIE PROJEKTU
# =========================

@app.route(
    "/delete_project/<int:id>",
    methods=["POST"]
)
@login_required
def delete(id):

    user_id = session["user_id"]

    project_data = get_project_by_id(id)

    if not project_data:
        flash("Projekt nie istnieje")
        return redirect(url_for("projects"))

    if not is_project_owner(project_data, user_id):
        flash("Nie masz uprawnień do usunięcia projektu")
        return redirect(url_for("projects"))

    delete_project(
        id,
        user_id
    )

    flash("Projekt został usunięty")

    return redirect(url_for("projects"))


# =========================
# DODAWANIE CZŁONKA
# =========================

@app.route(
    "/add_member/<int:id>",
    methods=["GET", "POST"]
)
@login_required
def add_members(id):

    user_id = session["user_id"]

    project_data = get_project_by_id(id)

    if not project_data:
        flash("Projekt nie istnieje")
        return redirect(url_for("projects"))

    if not is_project_owner(project_data, user_id):
        flash("Tylko właściciel może dodawać członków")
        return redirect(url_for("project", id=id))

    if request.method == "POST":

        member_login = request.form.get(
            "members",
            ""
        ).strip()

        if not member_login:
            flash("Login nie może być pusty")
            return redirect(
                url_for("add_members", id=id)
            )

        member = search_user_by_login(
            member_login
        )

        if not member:
            flash("Użytkownik nie istnieje")
            return redirect(
                url_for("add_members", id=id)
            )

        member_id = member[0]

        if member_id == project_data[4]:
            flash("Właściciel już należy do projektu")

            return redirect(
                url_for("add_members", id=id)
            )

        if is_member_project(id, member_id):
            flash("Ten użytkownik już należy do projektu")

            return redirect(
                url_for("add_members", id=id)
            )

        add_member(
            id,
            member_id
        )

        flash("Dodano użytkownika do projektu")

        return redirect(
            url_for("project", id=id)
        )

    return render_template(
        "add_members_to_project.html",
        id=id
    )


# =========================
# USUWANIE CZŁONKA
# =========================

@app.route(
    "/delete_member/<int:id>/<int:member_id>",
    methods=["POST"]
)
@login_required
def delete_member(id, member_id):

    user_id = session["user_id"]

    project_data = get_project_by_id(id)

    if not project_data:
        flash("Projekt nie istnieje")
        return redirect(url_for("projects"))

    if not is_project_owner(project_data, user_id):
        flash("Tylko właściciel może usuwać członków")

        return redirect(
            url_for("project", id=id)
        )

    if not is_member_project(id, member_id):
        flash("Ten użytkownik nie należy do projektu")

        return redirect(
            url_for("project", id=id)
        )

    delete_members(
        id,
        member_id
    )

    flash("Usunięto użytkownika z projektu")

    return redirect(
        url_for("project", id=id)
    )


# =========================
# DODAWANIE TASKA
# =========================

@app.route(
    "/add_tasks/<int:id>",
    methods=["GET", "POST"]
)
@login_required
def add_task_to_project(id):

    user_id = session["user_id"]

    project_data = get_project_by_id(id)

    if not project_data:
        flash("Projekt nie istnieje")
        return redirect(url_for("projects"))

    if not is_project_owner(project_data, user_id):
        flash("Tylko właściciel może dodawać zadania")

        return redirect(
            url_for("project", id=id)
        )

    if request.method == "POST":

        title = request.form.get(
            "title",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()

        status = request.form.get(
            "status",
            ""
        ).strip()

        priority = request.form.get(
            "priority",
            ""
        ).strip()

        deadline = request.form.get(
            "deadline",
            ""
        ).strip()

        assigned_user_login = request.form.get(
            "assigned_user_login",
            ""
        ).strip()

        if not title:
            flash("Tytuł nie może być pusty")
            return redirect(
                url_for(
                    "add_task_to_project",
                    id=id
                )
            )

        if not description:
            flash("Opis nie może być pusty")
            return redirect(
                url_for(
                    "add_task_to_project",
                    id=id
                )
            )

        if not status:
            flash("Status nie może być pusty")
            return redirect(
                url_for(
                    "add_task_to_project",
                    id=id
                )
            )

        if not priority:
            flash("Priorytet nie może być pusty")
            return redirect(
                url_for(
                    "add_task_to_project",
                    id=id
                )
            )

        if not deadline:
            flash("Deadline nie może być pusty")
            return redirect(
                url_for(
                    "add_task_to_project",
                    id=id
                )
            )

        assigned_user = search_user_by_login(
            assigned_user_login
        )

        if not assigned_user:
            flash("Taki użytkownik nie istnieje")

            return redirect(
                url_for(
                    "add_task_to_project",
                    id=id
                )
            )

        assigned_user_id = assigned_user[0]

        # Zadanie może dostać właściciel
        # albo członek projektu.

        if (
            assigned_user_id != project_data[4]
            and not is_member_project(
                id,
                assigned_user_id
            )
        ):
            flash(
                "Możesz przypisać zadanie tylko "
                "osobie należącej do projektu"
            )

            return redirect(
                url_for(
                    "add_task_to_project",
                    id=id
                )
            )

        add_task(
            title,
            description,
            status,
            priority,
            deadline,
            id,
            assigned_user_id
        )

        flash("Dodano zadanie")

        return redirect(
            url_for("get_every_task", id=id)
        )

    return render_template(
        "add_taks.html",
        project=project_data
    )


# =========================
# WSZYSTKIE TASKI
# =========================

@app.route("/every_tasks/<int:id>")
@login_required
def get_every_task(id):

    user_id = session["user_id"]

    project_data = get_project_by_id(id)

    if not project_data:
        flash("Projekt nie istnieje")
        return redirect(url_for("projects"))

    if not has_project_access(
        project_data,
        user_id
    ):
        flash("Nie masz dostępu do tego projektu")
        return redirect(url_for("projects"))

    tasks = get_evry_task(id)

    # Dla każdego taska pobieramy użytkownika.
    task_users = {}

    for task in tasks:
        task_users[task[0]] = get_user_in_task(
            task[0]
        )

    return render_template(
        "every_task.html",
        project=project_data,
        tasks=tasks,
        task_users=task_users
    )


# =========================
# MOJE TASKI
# =========================

@app.route("/your_task/<int:id>")
@login_required
def your_task(id):

    user_id = session["user_id"]

    project_data = get_project_by_id(id)

    if not project_data:
        flash("Projekt nie istnieje")
        return redirect(url_for("projects"))

    if not has_project_access(
        project_data,
        user_id
    ):
        flash("Nie masz dostępu do tego projektu")
        return redirect(url_for("projects"))

    tasks = get_your_task(
        user_id,
        id
    )

    return render_template(
        "task.html",
        project=project_data,
        tasks=tasks
    )


# =========================
# SZCZEGÓŁY TASKA
# =========================

@app.route(
    "/project/<int:id>/task/<int:task_id>"
)
@login_required
def task_detail(id, task_id):

    user_id = session["user_id"]

    project_data = get_project_by_id(id)
    task = get_task_by_id(task_id)

    if not project_data:
        flash("Projekt nie istnieje")
        return redirect(url_for("projects"))

    if not task:
        flash("Zadanie nie istnieje")
        return redirect(
            url_for("project", id=id)
        )

    if not task_belongs_to_project(
        task,
        id
    ):
        flash("To zadanie nie należy do tego projektu")

        return redirect(
            url_for("project", id=id)
        )

    if not has_project_access(
        project_data,
        user_id
    ):
        flash("Nie masz dostępu do tego zadania")

        return redirect(
            url_for("projects")
        )

    assigned_user = get_user_in_task(
        task_id
    )

    comments = get_comments_by_task_id(
        task_id
    )

    comment_users = {}

    for comment in comments:

        comment_users[comment[0]] = comment_user_id(
            comment[0]
        )

    return render_template(
        "task_detail.html",
        project=project_data,
        task=task,
        assigned_user=assigned_user,
        comments=comments,
        comment_users=comment_users,
        current_user_id=user_id
    )


# =========================
# EDYCJA TASKA
# =========================

@app.route(
    "/edit_task/<int:id>/<int:task_id>",
    methods=["GET", "POST"]
)
@login_required
def edit_tasks(id, task_id):

    user_id = session["user_id"]

    project_data = get_project_by_id(id)
    task = get_task_by_id(task_id)

    if not project_data:
        flash("Projekt nie istnieje")
        return redirect(url_for("projects"))

    if not task:
        flash("Zadanie nie istnieje")
        return redirect(
            url_for("project", id=id)
        )

    if not task_belongs_to_project(
        task,
        id
    ):
        flash("To zadanie nie należy do tego projektu")

        return redirect(
            url_for("project", id=id)
        )

    if not is_project_owner(
        project_data,
        user_id
    ):
        flash("Tylko właściciel może edytować zadania")

        return redirect(
            url_for(
                "task_detail",
                id=id,
                task_id=task_id
            )
        )

    assigned_user = get_user_in_task(
        task_id
    )

    if request.method == "POST":

        title = request.form.get(
            "title",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()

        status = request.form.get(
            "status",
            ""
        ).strip()

        priority = request.form.get(
            "priority",
            ""
        ).strip()

        deadline = request.form.get(
            "deadline",
            ""
        ).strip()

        assigned_user_login = request.form.get(
            "assigned_user_login",
            ""
        ).strip()

        if not title:
            flash("Tytuł nie może być pusty")
            return redirect(
                url_for(
                    "edit_tasks",
                    id=id,
                    task_id=task_id
                )
            )

        if not description:
            flash("Opis nie może być pusty")
            return redirect(
                url_for(
                    "edit_tasks",
                    id=id,
                    task_id=task_id
                )
            )

        if not status:
            flash("Status nie może być pusty")
            return redirect(
                url_for(
                    "edit_tasks",
                    id=id,
                    task_id=task_id
                )
            )

        if not priority:
            flash("Priorytet nie może być pusty")
            return redirect(
                url_for(
                    "edit_tasks",
                    id=id,
                    task_id=task_id
                )
            )

        if not deadline:
            flash("Deadline nie może być pusty")
            return redirect(
                url_for(
                    "edit_tasks",
                    id=id,
                    task_id=task_id
                )
            )

        new_user = search_user_by_login(
            assigned_user_login
        )

        if not new_user:
            flash("Taki użytkownik nie istnieje")

            return redirect(
                url_for(
                    "edit_tasks",
                    id=id,
                    task_id=task_id
                )
            )

        assigned_user_id = new_user[0]

        if (
            assigned_user_id != project_data[4]
            and not is_member_project(
                id,
                assigned_user_id
            )
        ):
            flash(
                "Możesz przypisać zadanie tylko "
                "członkowi projektu"
            )

            return redirect(
                url_for(
                    "edit_tasks",
                    id=id,
                    task_id=task_id
                )
            )

        edit_task(
            title,
            description,
            status,
            priority,
            deadline,
            assigned_user_id,
            task_id,
            id
        )

        flash("Zadanie zostało zedytowane")

        return redirect(
            url_for(
                "task_detail",
                id=id,
                task_id=task_id
            )
        )

    return render_template(
        "edit_task.html",
        project=project_data,
        task=task,
        user=assigned_user
    )


# =========================
# USUWANIE TASKA
# =========================

@app.route(
    "/delete_task/<int:id>/<int:task_id>",
    methods=["POST"]
)
@login_required
def delete_your_task(id, task_id):

    user_id = session["user_id"]

    project_data = get_project_by_id(id)
    task = get_task_by_id(task_id)

    if not project_data:
        flash("Projekt nie istnieje")
        return redirect(url_for("projects"))

    if not task:
        flash("Zadanie nie istnieje")
        return redirect(
            url_for("project", id=id)
        )

    if not task_belongs_to_project(
        task,
        id
    ):
        flash("To zadanie nie należy do tego projektu")

        return redirect(
            url_for("project", id=id)
        )

    if not is_project_owner(
        project_data,
        user_id
    ):
        flash("Tylko właściciel może usuwać zadania")

        return redirect(
            url_for(
                "task_detail",
                id=id,
                task_id=task_id
            )
        )

    delete_task(
        task_id,
        id
    )

    flash("Zadanie zostało usunięte")

    return redirect(
        url_for("get_every_task", id=id)
    )


# =========================
# DODAWANIE KOMENTARZA
# =========================

@app.route(
    "/add_comment/<int:id>/<int:task_id>",
    methods=["POST"]
)
@login_required
def add_comment_to_task(id, task_id):

    user_id = session["user_id"]

    project_data = get_project_by_id(id)
    task = get_task_by_id(task_id)

    if not project_data:
        flash("Projekt nie istnieje")
        return redirect(url_for("projects"))

    if not task:
        flash("Zadanie nie istnieje")
        return redirect(
            url_for("project", id=id)
        )

    if not task_belongs_to_project(
        task,
        id
    ):
        flash("To zadanie nie należy do tego projektu")

        return redirect(
            url_for("project", id=id)
        )

    if not has_project_access(
        project_data,
        user_id
    ):
        flash("Nie masz dostępu do tego projektu")
        return redirect(url_for("projects"))

    comment = request.form.get(
        "comment",
        ""
    ).strip()

    if not comment:
        flash("Komentarz nie może być pusty")

        return redirect(
            url_for(
                "task_detail",
                id=id,
                task_id=task_id
            )
        )

    add_comment(
        task_id,
        user_id,
        comment
    )

    flash("Dodano komentarz")

    return redirect(
        url_for(
            "task_detail",
            id=id,
            task_id=task_id
        )
    )


# =========================
# EDYCJA KOMENTARZA
# =========================

@app.route(
    "/edit_comment/<int:id>/<int:task_id>/<int:comment_id>",
    methods=["GET", "POST"]
)
@login_required
def edit_comments(
    id,
    task_id,
    comment_id
):

    user_id = session["user_id"]

    project_data = get_project_by_id(id)
    task = get_task_by_id(task_id)
    comment = get_comments_by_id(comment_id)

    if not project_data:
        flash("Projekt nie istnieje")
        return redirect(url_for("projects"))

    if not task:
        flash("Zadanie nie istnieje")
        return redirect(
            url_for("project", id=id)
        )

    if not comment:
        flash("Komentarz nie istnieje")
        return redirect(
            url_for(
                "task_detail",
                id=id,
                task_id=task_id
            )
        )

    if not task_belongs_to_project(
        task,
        id
    ):
        flash("To zadanie nie należy do tego projektu")

        return redirect(
            url_for("project", id=id)
        )

    if not comment_belongs_to_task(
        comment,
        task_id
    ):
        flash("Komentarz nie należy do tego zadania")

        return redirect(
            url_for(
                "task_detail",
                id=id,
                task_id=task_id
            )
        )

    if comment[2] != user_id:
        flash("Możesz edytować tylko swój komentarz")

        return redirect(
            url_for(
                "task_detail",
                id=id,
                task_id=task_id
            )
        )

    if request.method == "POST":

        new_comment = request.form.get(
            "comment",
            ""
        ).strip()

        if not new_comment:
            flash("Komentarz nie może być pusty")

            return redirect(
                url_for(
                    "edit_comments",
                    id=id,
                    task_id=task_id,
                    comment_id=comment_id
                )
            )

        edit_comment(
            new_comment,
            comment_id,
            task_id
        )

        flash("Komentarz został zedytowany")

        return redirect(
            url_for(
                "task_detail",
                id=id,
                task_id=task_id
            )
        )

    return render_template(
        "edit_comment.html",
        project=project_data,
        task=task,
        comment=comment
    )


# =========================
# USUWANIE KOMENTARZA
# =========================

@app.route(
    "/delete_comment/<int:id>/<int:task_id>/<int:comment_id>",
    methods=["POST"]
)
@login_required
def delete_comments(
    id,
    task_id,
    comment_id
):

    user_id = session["user_id"]

    project_data = get_project_by_id(id)
    task = get_task_by_id(task_id)
    comment = get_comments_by_id(comment_id)

    if not project_data:
        flash("Projekt nie istnieje")
        return redirect(url_for("projects"))

    if not task:
        flash("Zadanie nie istnieje")
        return redirect(
            url_for("project", id=id)
        )

    if not comment:
        flash("Komentarz nie istnieje")
        return redirect(
            url_for(
                "task_detail",
                id=id,
                task_id=task_id
            )
        )

    if not task_belongs_to_project(
        task,
        id
    ):
        flash("To zadanie nie należy do tego projektu")

        return redirect(
            url_for("project", id=id)
        )

    if not comment_belongs_to_task(
        comment,
        task_id
    ):
        flash("Komentarz nie należy do tego zadania")

        return redirect(
            url_for(
                "task_detail",
                id=id,
                task_id=task_id
            )
        )

    if comment[2] != user_id:
        flash("Możesz usunąć tylko swój komentarz")

        return redirect(
            url_for(
                "task_detail",
                id=id,
                task_id=task_id
            )
        )

    delete_comment(
        comment_id,
        task_id
    )

    flash("Komentarz został usunięty")

    return redirect(
        url_for(
            "task_detail",
            id=id,
            task_id=task_id
        )
    )


# =========================
# START
# =========================

if __name__ == "__main__":
    app.run(debug=True)