from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from app.extensions import db
from app.models import User, Category, UserPreference
from app.forms import LoginForm, RegisterForm, ProfileForm, ChangePasswordForm

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/cadastro", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        if User.query.filter_by(email=email).first():
            flash("Este e-mail já está cadastrado. Tente fazer login.", "warning")
            return redirect(url_for("auth.login"))
        user = User(name=form.name.data.strip(), email=email, role="tourist")
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash("Conta criada com sucesso! Bem-vindo ao Guia SLZ.", "success")
        return redirect(url_for("main.index"))
    return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(form.password.data):
            flash("E-mail ou senha inválidos.", "danger")
            return render_template("auth/login.html", form=form), 401
        if not user.active:
            flash("Esta conta está desativada. Entre em contato com o suporte.", "danger")
            return render_template("auth/login.html", form=form), 403
        login_user(user, remember=form.remember.data)
        flash(f"Bem-vindo de volta, {user.name.split()[0]}!", "success")
        next_page = request.args.get("next")
        if next_page and next_page.startswith("/"):
            return redirect(next_page)
        return redirect(url_for("main.index"))
    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Você saiu da sua conta.", "info")
    return redirect(url_for("main.index"))


@auth_bp.route("/perfil", methods=["GET", "POST"])
@login_required
def profile():
    profile_form = ProfileForm(obj=current_user)
    password_form = ChangePasswordForm()
    categories = Category.query.order_by(Category.name.asc()).all()
    prefs = {
        p.category_id: p.preference_level
        for p in UserPreference.query.filter_by(user_id=current_user.id).all()
    }

    action = request.form.get("action")
    if request.method == "POST":
        if action == "profile" and profile_form.validate_on_submit():
            current_user.name = profile_form.name.data.strip()
            current_user.city = (profile_form.city.data or "").strip()
            current_user.bio = (profile_form.bio.data or "").strip()
            db.session.commit()
            flash("Dados do perfil atualizados com sucesso.", "success")
            return redirect(url_for("auth.profile"))

        if action == "password" and password_form.validate_on_submit():
            if not current_user.check_password(password_form.current_password.data):
                flash("Senha atual incorreta.", "danger")
            else:
                current_user.set_password(password_form.new_password.data)
                db.session.commit()
                flash("Senha alterada com sucesso!", "success")
                return redirect(url_for("auth.profile"))

        if action == "preferences":
            for cat in categories:
                level = request.form.get(f"pref_{cat.id}", type=int)
                if level is None:
                    continue
                level = max(1, min(5, level))
                existing = UserPreference.query.filter_by(
                    user_id=current_user.id, category_id=cat.id
                ).first()
                if existing:
                    existing.preference_level = level
                else:
                    db.session.add(
                        UserPreference(
                            user_id=current_user.id,
                            category_id=cat.id,
                            preference_level=level,
                        )
                    )
            db.session.commit()
            flash("Preferências atualizadas! Suas recomendações serão personalizadas.", "success")
            return redirect(url_for("auth.profile"))

    return render_template(
        "auth/profile.html",
        profile_form=profile_form,
        password_form=password_form,
        categories=categories,
        prefs=prefs,
    )
