# -*- coding: utf-8 -*-
"""Aplicação principal - Sistema de Controle Documental SENAC."""
import logging
import os
from flask import Flask
from flask_migrate import Migrate
from config import config
from extensions import db, login_manager, csrf

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)


def create_app(config_name=None):
    """Application factory."""
    app = Flask(__name__)
    env = config_name or os.getenv('FLASK_ENV', 'development')
    cfg = config[env]
    if env == 'production':
        if not getattr(cfg, 'SECRET_KEY', None):
            raise ValueError('Em produção, SECRET_KEY deve estar definida nas variáveis de ambiente.')
    app.config.from_object(cfg)
    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Faça login para acessar.'
    Migrate(app, db)

    @login_manager.user_loader
    def load_user(user_id):
        from models import User
        return db.session.get(User, int(user_id)) if user_id else None

    @login_manager.unauthorized_handler
    def unauthorized():
        from flask import request, jsonify, redirect, url_for
        if request.path.startswith('/api/'):
            return jsonify({'erro': 'Não autorizado. Faça login.'}), 401
        return redirect(url_for('auth.login', next=request.url))

    with app.app_context():
        db.create_all()
        db.session.close()
        db.engine.dispose()

    from routes.main import main_bp
    from routes.auth import auth_bp
    from routes.alunos import alunos_bp
    from routes.documentos import documentos_bp
    from routes.registros import registros_bp
    from routes.relatorios import relatorios_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(alunos_bp)
    app.register_blueprint(documentos_bp)
    app.register_blueprint(registros_bp)
    app.register_blueprint(relatorios_bp)

    # Isenta rotas /api/ do CSRF (autenticadas por sessão/cookie)
    for name in list(app.view_functions):
        if name.startswith(('alunos.', 'documentos.', 'registros.', 'relatorios.')):
            csrf.exempt(app.view_functions[name])

    from flasgger import Swagger
    Swagger(app, template={
        'info': {
            'title': 'SAD - API',
            'description': 'Sistema de Acompanhamento de Diplomas - API REST',
            'version': '1.0'
        }
    }, config={
        'headers': [],
        'specs': [{
            'endpoint': 'apispec',
            'route': '/api/docs.json',
            'rule_filter': lambda r: r.rule.startswith('/api/'),
            'model_filter': lambda m: True
        }],
        'static_url_path': '/flasgger_static',
        'swagger_ui': True,
        'specs_route': '/api/docs'
    })

    return app


app = create_app()


if __name__ == '__main__':
    app.run(debug=True)
