from flask_jwt_extended import create_access_token

from ..extensions import db
from ..models import User
from ..utils.validators import validate_password, validate_required


def register_user(data):
    required_error = validate_required(data, ["username", "email", "password"])
    if required_error:
        return None, required_error

    if len(data["username"].strip()) <= 3:
        return None, "Username must be longer than 3 characters"

    password_error = validate_password(data["password"])
    if password_error:
        return None, password_error

    email = data["email"].strip().lower()
    if User.query.filter_by(email=email).first():
        return None, "Email is already registered"

    user = User(username=data["username"].strip(), email=email)
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()
    return user, None


def login_user(data):
    required_error = validate_required(data, ["email", "password"])
    if required_error:
        return None, required_error

    user = User.query.filter_by(email=data["email"].strip().lower()).first()
    if not user or not user.check_password(data["password"]):
        return None, "Invalid email or password"

    token = create_access_token(identity=str(user.id))
    return {"access_token": token, "user": user.to_dict()}, None

