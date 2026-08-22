# ProjectHub

ProjectHub is a web application built with Python and Flask for managing projects, team members, tasks and comments.

The project was created as part of my Python backend development learning journey. Its main purpose was to practice building a complete web application with authentication, database operations, relationships between data and access control.

## Features

### User accounts
- User registration
- User login and logout
- Password hashing
- User sessions
- Protected routes

### Project management
- Create projects
- View owned projects
- View projects you are a member of
- Edit project descriptions
- Delete projects
- Display project information and creation date

### Project members
- Add users to projects
- Search users by login
- Remove users from projects
- Separate project owner and member permissions
- View project members

### Task management
- Create tasks inside projects
- Edit tasks
- Delete tasks
- Assign tasks to users
- View all tasks in a project
- View tasks assigned to the logged-in user
- Task status
- Task priority
- Deadlines
- Task creation date
- Detailed task view

### Comments
- Add comments to tasks
- View task comments
- Display comment authors
- Edit your own comments
- Delete your own comments
- Permission checks for comment operations

### Access control
ProjectHub contains authorization checks to prevent users from accessing or modifying resources they should not have access to.

For example:
- Only project members or the owner can access project resources
- Tasks are checked against their project
- Comments are checked against their task
- Users can edit or delete only their own comments
- Project management actions are restricted to the project owner

## Technologies

- Python
- Flask
- SQLite
- HTML
- CSS
- Jinja2
- Werkzeug
- Git
- GitHub

## Project structure

```text
ProjectHub/
│
├── app.py
├── database.py
├── decorators.py
├── .gitignore
│
├── static/
│   └── style.css
│
└── templates/
    ├── index.html
    ├── register.html
    ├── login.html
    ├── profile.html
    ├── projects.html
    ├── project.html
    ├── project_member.html
    ├── add_project.html
    ├── edit_project_description.html
    ├── add_members_to_project.html
    ├── add_taks.html
    ├── every_task.html
    ├── task.html
    ├── task_detail.html
    ├── edit_task.html
    └── edit_comment.html
```

## Database

The application uses SQLite.

The database contains data related to:

- users
- projects
- project members
- tasks
- comments

The local database file is excluded from the repository using `.gitignore`.

## Running the project locally

Clone the repository:

```bash
git clone https://github.com/Muler6500/ProjectHub.git
```

Enter the project directory:

```bash
cd ProjectHub
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it on Linux:

```bash
source .venv/bin/activate
```

Install the required dependencies:

```bash
pip install flask
```

Run the application:

```bash
python app.py
```

Then open:

```text
http://127.0.0.1:5000
```

## What I learned

While building ProjectHub I practiced:

- Flask routing
- GET and POST requests
- HTML forms
- Jinja2 templates
- SQLite queries
- SQL JOIN operations
- CRUD operations
- User authentication
- Password hashing
- Sessions
- Decorators
- Database relationships
- Authorization and permission checks
- Working with multiple Python files
- Debugging Flask applications
- Git and GitHub workflow

One of the most important parts of the project was learning the difference between authentication and authorization. Logging in is not enough — the application also needs to verify whether a user has permission to access a specific project, task or comment.

## Future improvements

Possible future improvements include:

- Improved frontend design
- Responsive layout
- Better form validation
- Database foreign keys
- Flash message styling
- Task filtering and sorting
- Search
- User profile improvements
- REST API
- Automated tests
- Deployment

## Author

**Tomasz Talaga**

Student and aspiring Python Developer.

GitHub: [Muler6500](https://github.com/Muler6500)
