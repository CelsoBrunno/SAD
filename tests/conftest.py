# -*- coding: utf-8 -*-
"""Configuração de testes com pytest-flask."""
import os
import sys

# Garante que o diretório app está no path
app_dir = os.path.join(os.path.dirname(__file__), '..', 'app')
sys.path.insert(0, app_dir)
os.chdir(app_dir)

import pytest
from app import create_app
from extensions import db
from models import User
from werkzeug.security import generate_password_hash


@pytest.fixture
def app():
    """Aplicação Flask para testes com SQLite em memória."""
    return create_app('testing')


@pytest.fixture
def client(app):
    """Cliente de teste."""
    return app.test_client()


@pytest.fixture
def app_context(app):
    """Contexto da aplicação para testes."""
    with app.app_context():
        yield


@pytest.fixture
def db_fresh(app):
    """Banco de dados limpo para cada teste."""
    with app.app_context():
        db.create_all()
        # Cria usuário admin para login nos testes
        u = User(username='admin', password_hash=generate_password_hash('admin'))
        db.session.add(u)
        db.session.commit()
        yield {'app': app, 'db': db}
        db.session.remove()
        db.drop_all()


@pytest.fixture
def logged_client(client, db_fresh):
    """Cliente já autenticado."""
    client.post('/login', data={'username': 'admin', 'password': 'admin'})
    return client
