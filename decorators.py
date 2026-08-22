from functools import wraps
from flask import session, redirect, url_for

def login_required(funkcja):
    @wraps(funkcja)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))

        return funkcja(*args, **kwargs)

    return wrapper