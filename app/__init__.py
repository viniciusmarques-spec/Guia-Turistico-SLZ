from pathlib import Path
from flask import Flask, render_template

from config import CONFIG_BY_NAME
from app.extensions import db, migrate, login_manager, bcrypt, csrf, limiter, cors, mail


def create_app(config_name: str = "development") -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(CONFIG_BY_NAME.get(config_name, CONFIG_BY_NAME["development"]))

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)

    # Inicializar extensões
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})
    mail.init_app(app)

    # Registrar blueprints
    from app.blueprints.main.routes import main_bp
    from app.blueprints.auth.routes import auth_bp
    from app.blueprints.places.routes import places_bp
    from app.blueprints.reviews.routes import reviews_bp
    from app.blueprints.favorites.routes import favorites_bp
    from app.blueprints.itineraries.routes import itineraries_bp
    from app.blueprints.events.routes import events_bp
    from app.blueprints.partners.routes import partners_bp
    from app.blueprints.reservations.routes import reservations_bp
    from app.blueprints.admin.routes import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(places_bp, url_prefix="/locais")
    app.register_blueprint(reviews_bp, url_prefix="/avaliacoes")
    app.register_blueprint(favorites_bp, url_prefix="/favoritos")
    app.register_blueprint(itineraries_bp, url_prefix="/roteiros")
    app.register_blueprint(events_bp, url_prefix="/eventos")
    app.register_blueprint(partners_bp, url_prefix="/parceiros")
    app.register_blueprint(reservations_bp, url_prefix="/reservas")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    # Importar modelos para Flask-Migrate reconhecer todas as tabelas
    with app.app_context():
        from app import models  # noqa: F401

    # Context processors globais
    @app.context_processor
    def inject_globals():
        from app.models import Category
        return {
            "nav_categories": Category.query.order_by(Category.name.asc()).all(),
        }

    # Páginas de erro
    @app.errorhandler(403)
    def forbidden(_err):
        return render_template("errors/error.html", code=403, title="Acesso restrito", message="Você não tem permissão para acessar esta página."), 403

    @app.errorhandler(404)
    def not_found(_err):
        return render_template("errors/error.html", code=404, title="Página não encontrada", message="Não encontramos o conteúdo que você procurou no Guia SLZ."), 404

    @app.errorhandler(500)
    def server_error(_err):
        db.session.rollback()
        return render_template("errors/error.html", code=500, title="Erro interno", message="Ocorreu um problema inesperado. Tente novamente em instantes."), 500

    # Comandos CLI
    @app.cli.command("seed")
    def seed_command():
        """Popula o banco com dados turísticos reais de São Luís do Maranhão."""
        from seed import run_seed
        run_seed()

    return app
