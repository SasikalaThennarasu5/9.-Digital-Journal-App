from flask import Flask, render_template, redirect, url_for, flash, request, session
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from models import db, User, Entry
from forms import LoginForm, RegisterForm, EntryForm
from config import Config
from datetime import datetime

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)

    login_manager = LoginManager(app)
    login_manager.login_view = 'login'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    with app.app_context():
        db.create_all()

    @app.route('/')
    @login_required
    def index():
        # store/display login timestamp using session
        login_time = session.get('login_time')
        if not login_time:
            login_time = datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')
            session['login_time'] = login_time
        entries = Entry.query.filter_by(user_id=current_user.id).order_by(Entry.created_at.desc()).all()
        return render_template('index.html', entries=entries, login_time=login_time, app_name='Digital Journal', title='My Journal')

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data.lower()).first()
            if user and user.check_password(form.password.data):
                login_user(user, remember=form.remember.data)
                flash('Logged in.', 'success')
                # reset login timestamp
                session['login_time'] = datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')
                return redirect(url_for('index'))
            flash('Invalid credentials.', 'danger')
        return render_template('login.html', form=form, app_name='Digital Journal', title='Login')

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        form = RegisterForm()
        if form.validate_on_submit():
            if User.query.filter_by(email=form.email.data.lower()).first():
                flash('Email already registered.', 'warning')
            else:
                user = User(email=form.email.data.lower())
                user.set_password(form.password.data)
                db.session.add(user)
                db.session.commit()
                flash('Registration successful. Please log in.', 'success')
                return redirect(url_for('login'))
        return render_template('register.html', form=form, app_name='Digital Journal', title='Register')

    @app.route('/logout')
    @login_required
    def logout():
        # logout clears session and redirects to login
        session.clear()
        logout_user()
        flash('Logged out.', 'info')
        return redirect(url_for('login'))

    @app.route('/entries/new', methods=['GET', 'POST'])
    @login_required
    def new_entry():
        form = EntryForm()
        if form.validate_on_submit():
            e = Entry(title=form.title.data, content=form.content.data, user_id=current_user.id)
            db.session.add(e)
            db.session.commit()
            flash('Entry created.', 'success')
            return redirect(url_for('index'))
        return render_template('entry_form.html', form=form, app_name='Digital Journal', title='New Entry')

    @app.route('/entries/<int:eid>/edit', methods=['GET', 'POST'])
    @login_required
    def edit_entry(eid):
        e = Entry.query.get_or_404(eid)
        if e.user_id != current_user.id:
            flash('Not authorized.', 'danger')
            return redirect(url_for('index'))
        form = EntryForm(obj=e)
        if form.validate_on_submit():
            e.title = form.title.data
            e.content = form.content.data
            db.session.commit()
            flash('Entry updated.', 'success')
            return redirect(url_for('index'))
        return render_template('entry_form.html', form=form, app_name='Digital Journal', title='Edit Entry')

    @app.route('/entries/<int:eid>/delete', methods=['POST'])
    @login_required
    def delete_entry(eid):
        e = Entry.query.get_or_404(eid)
        if e.user_id != current_user.id:
            flash('Not authorized.', 'danger')
            return redirect(url_for('index'))
        db.session.delete(e)
        db.session.commit()
        flash('Entry deleted.', 'warning')
        return redirect(url_for('index'))

    return app


app = create_app()
if __name__ == "__main__":
    app.run(debug=True)
