from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, TextAreaField, FieldList, FormField, IntegerField
from wtforms.validators import DataRequired, Email, Length, Optional, NumberRange
from wtforms import Form as WtForm # Usado para FormField

# ------------------------------------
# 1. Formularios anidados (Sub-formularios)
# ------------------------------------

class ExperienceForm(WtForm):
    """Formulario para una entrada de Experiencia Laboral."""
    company = StringField('Empresa', validators=[DataRequired(), Length(max=100)])
    position = StringField('Cargo', validators=[DataRequired(), Length(max=100)])
    start_date = StringField('Fecha de Inicio', validators=[DataRequired(), Length(max=50)])
    end_date = StringField('Fecha de Finalización', validators=[Optional(), Length(max=50)])
    description = TextAreaField('Descripción', validators=[DataRequired()])

class EducationForm(WtForm):
    """Formulario para una entrada de Formación Académica."""
    institution = StringField('Institución', validators=[DataRequired(), Length(max=100)])
    degree = StringField('Título Obtenido', validators=[DataRequired(), Length(max=100)])
    start_date = StringField('Fecha de Inicio', validators=[DataRequired(), Length(max=50)])
    end_date = StringField('Fecha de Finalización', validators=[Optional(), Length(max=50)])
    description = TextAreaField('Descripción Adicional', validators=[Optional()])

class SkillForm(WtForm):
    """Formulario para una entrada de Habilidad."""
    name = StringField('Habilidad', validators=[DataRequired(), Length(max=50)])
    level = IntegerField('Nivel (1-5)', validators=[DataRequired(), NumberRange(min=1, max=5)])


# ------------------------------------
# 2. Formularios de Autenticación
# ------------------------------------

class SignupForm(FlaskForm):
    """Formulario de registro."""
    name = StringField('Nombre', validators=[DataRequired(), Length(min=2, max=50)])
    # Requiere la instalación de 'email-validator'
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)]) 
    password = PasswordField('Contraseña', validators=[DataRequired(), Length(min=6)])
    submit = SubmitField('Registrarse')


class LoginForm(FlaskForm):
    """Formulario de inicio de sesión."""
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    remember_me = BooleanField('Recuérdame')
    submit = SubmitField('Iniciar Sesión')


# ------------------------------------
# 3. Formulario Principal de CV
# ------------------------------------

class CVForm(FlaskForm):
    """Formulario principal para crear/editar una Hoja de Vida."""
    full_name = StringField('Nombre Completo', validators=[DataRequired(), Length(max=150)])
    title = StringField('Título Profesional', validators=[DataRequired(), Length(max=150)])
    about_me = TextAreaField('Acerca de Mí', validators=[DataRequired()])
    
    # FieldList para entradas múltiples
    experience = FieldList(FormField(ExperienceForm), min_entries=0, label="Experiencia Laboral")
    education = FieldList(FormField(EducationForm), min_entries=0, label="Formación Académica")
    skills = FieldList(FormField(SkillForm), min_entries=0, label="Habilidades")
    
    submit = SubmitField('Guardar Hoja de Vida')