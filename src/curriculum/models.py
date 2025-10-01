from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

# 1. Listas para almacenamiento en memoria (simulando una base de datos)
users = []
cvs = []

next_user_id = 1
next_cv_id = 1


# ------------------------------------
# 2. Clase User (Confirmación Automática)
# ------------------------------------

class User(UserMixin):
    """Modelo de usuario con hash de contraseña y confirmación automática."""

    def __init__(self, id, name, email, password, is_admin=False, is_confirmed=True):
        self.id = id
        self.name = name
        self.email = email
        self.password_hash = None
        self.is_admin = is_admin
        # Por requerimiento, el usuario se considera confirmado inmediatamente
        self.is_confirmed = is_confirmed 
        self.set_password(password)

    def set_password(self, password):
        """Genera y establece el hash seguro de la contraseña."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verifica si la contraseña proporcionada coincide con el hash almacenado."""
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User id={self.id}, email={self.email}>'


# ------------------------------------
# 3. Función get_user
# ------------------------------------

def get_user(email):
    """Busca y devuelve un usuario por su email o None si no existe."""
    return next((u for u in users if u.email == email), None)


# ------------------------------------
# 4. Clase CV y Funciones Auxiliares
# ------------------------------------

class CV:
    """Modelo para almacenar los datos de una Hoja de Vida."""
    def __init__(self, id, user_id, full_name, title, about_me, experience, education, skills):
        self.id = id
        self.user_id = user_id
        self.full_name = full_name
        self.title = title
        self.about_me = about_me
        self.experience = experience
        self.education = education
        self.skills = skills

    def to_dict(self):
        """Convierte el objeto CV a un diccionario para la API."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'full_name': self.full_name,
            'title': self.title,
            'about_me': self.about_me,
            'experience': self.experience,
            'education': self.education,
            'skills': self.skills,
        }

def get_cv_by_user_id(user_id):
    """Busca CV por ID de usuario."""
    return next((cv for cv in cvs if cv.user_id == user_id), None)

def get_cv_by_id(cv_id):
    """Busca CV por su propio ID."""
    return next((cv for cv in cvs if cv.id == cv_id), None)