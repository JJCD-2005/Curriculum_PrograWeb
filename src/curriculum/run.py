import os
from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, abort
from flask_login import LoginManager, login_user, logout_user, current_user, login_required

# Importaciones de formularios y modelos
from .forms import SignupForm, LoginForm, CVForm
from .models import User, get_user, users, CV, cvs, get_cv_by_user_id, get_cv_by_id, next_user_id, next_cv_id

# 1. Inicialización de la Aplicación y Configuración Global
app = Flask(__name__, instance_relative_config=True)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'una_clave_secreta_con_verificacion')


# ------------------------------------
# 2. Función de Fábrica: create_app()
# ------------------------------------

def create_app():
    # Inicializa el LoginManager
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.needs_refresh_message_category = "warning"

    @login_manager.user_loader
    def load_user(user_id):
        return next((u for u in users if str(u.id) == user_id), None)

    # ------------------------------------
    # Rutas de Autenticación
    # ------------------------------------

    # Ruta de Registro
    @app.route('/signup/', methods=['GET', 'POST'])
    def signup():
        if current_user.is_authenticated:
            return redirect(url_for('index'))

        form = SignupForm()
        if form.validate_on_submit():
            # 1. Verificar si el email ya existe
            if get_user(form.email.data):
                flash('El email ya está registrado. Intenta iniciar sesión.', 'danger')
                return redirect(url_for('login'))

            global next_user_id
            new_user = User(
                id=next_user_id,
                name=form.name.data,
                email=form.email.data,
                password=form.password.data,
                is_admin=(next_user_id == 1),
                is_confirmed=True # Confirmación automática
            )
            users.append(new_user)
            next_user_id += 1
            
            # 2. Iniciar sesión inmediatamente
            login_user(new_user)
            
            flash('¡Registro exitoso! ¡Bienvenido!', 'success')
            return redirect(url_for('index'))
        
        return render_template('admin/signup_form.html', form=form)

    # Ruta de Login
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('index'))

        form = LoginForm()
        if form.validate_on_submit():
            user = get_user(form.email.data)
            
            # Verificar usuario y contraseña
            if user and user.check_password(form.password.data):
                
                login_user(user, remember=form.remember_me.data)
                flash(f'¡Bienvenido, {user.name}!', 'success')
                next_page = request.args.get('next')
                return redirect(next_page or url_for('index'))
            else:
                flash('Email o contraseña inválidos.', 'danger')

        return render_template('login_form.html', form=form)

    # Ruta de Cierre de Sesión
    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('Has cerrado sesión exitosamente.', 'info')
        return redirect(url_for('index'))

    # ------------------------------------
    # Rutas Web y API
    # ------------------------------------

    # Ruta Principal (Index)
    @app.route('/')
    def index():
        return render_template('index.html', cvs=cvs)

    # Ruta para ver un CV
    @app.route('/cv/<int:cv_id>')
    def cv_view(cv_id):
        cv = get_cv_by_id(cv_id)
        if not cv:
            abort(404)
        return render_template('cv_view.html', cv=cv)

    # Ruta para Crear/Editar un CV
    @app.route('/admin/cv/', methods=['GET', 'POST'])
    @login_required
    def manage_cv():
        cv_data = get_cv_by_user_id(current_user.id)
        is_editing = cv_data is not None
        title = "Editar mi Hoja de Vida" if is_editing else "Crear mi Hoja de Vida"
        
        if is_editing and request.method == 'GET':
            form = CVForm(data=cv_data.to_dict()) 
        else:
            form = CVForm()

        if form.validate_on_submit():
            data = form.data
            data.pop('submit', None)
            data.pop('csrf_token', None)

            if is_editing:
                cv_data.full_name = data['full_name']
                cv_data.title = data['title']
                cv_data.about_me = data['about_me']
                cv_data.experience = data['experience']
                cv_data.education = data['education']
                cv_data.skills = data['skills']
                flash('¡Hoja de Vida actualizada con éxito!', 'success')
                cv_id_to_redirect = cv_data.id
            else:
                global next_cv_id
                new_cv = CV(
                    id=next_cv_id,
                    user_id=current_user.id,
                    **data
                )
                cvs.append(new_cv)
                next_cv_id += 1
                flash('¡Hoja de Vida creada con éxito!', 'success')
                cv_id_to_redirect = new_cv.id
                
            return redirect(url_for('cv_view', cv_id=cv_id_to_redirect))
        
        # Lógica para agregar campos dinámicos
        if request.method == 'POST' and not form.validate():
            pass
        elif request.args.get('action') == 'add_experience':
            form.experience.append_entry()
        elif request.args.get('action') == 'add_education':
            form.education.append_entry()
        elif request.args.get('action') == 'add_skill':
            form.skills.append_entry()
        elif not is_editing and request.method == 'GET':
            if not form.experience: form.experience.append_entry()
            if not form.education: form.education.append_entry()
            if not form.skills: form.skills.append_entry()

        return render_template('admin/cv_form.html', form=form, title=title, is_editing=is_editing)

    # API REST: Listar todos los CVs
    @app.route('/api/cvs', methods=['GET'])
    def api_get_all_cvs():
        return jsonify([cv.to_dict() for cv in cvs])

    # API REST: Obtener un CV específico
    @app.route('/api/cvs/<int:cv_id>', methods=['GET'])
    def api_get_cv(cv_id):
        cv = get_cv_by_id(cv_id)
        if cv:
            return jsonify(cv.to_dict())
        else:
            return jsonify({'error': 'CV no encontrado'}), 404

    # Manejador de errores 404
    @app.errorhandler(404)
    def not_found(error):
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Recurso no encontrado'}), 404
        return render_template('404.html'), 404

    return app