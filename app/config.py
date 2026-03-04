# -*- coding: utf-8 -*-
"""Configurações da aplicação."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Carrega .env da raiz do projeto
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(env_path)


def _sqlite_path():
    """Caminho do arquivo SQLite (instância na pasta instance/)."""
    instance = Path(__file__).resolve().parent.parent / 'instance'
    instance.mkdir(exist_ok=True)
    return instance / 'sad.db'


def _sqlite_uri(path):
    """URI SQLite com path absoluto (compatível com Windows)."""
    p = Path(path).resolve()
    return f'sqlite:///{p.as_posix()}'


class Config:
    """Configuração base."""
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(Config):
    """Configuração para desenvolvimento."""
    db_path = os.getenv('DATABASE_PATH') or str(_sqlite_path())
    SQLALCHEMY_DATABASE_URI = _sqlite_uri(db_path) if not db_path.startswith(':') else f'sqlite:///{db_path}'


class TestingConfig(Config):
    """Configuração para testes."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    """Configuração para produção."""
    SECRET_KEY = os.getenv('SECRET_KEY') or None
    WTF_CSRF_ENABLED = True
    db_path = os.getenv('DATABASE_PATH') or str(_sqlite_path())
    SQLALCHEMY_DATABASE_URI = _sqlite_uri(db_path) if not db_path.startswith(':') else f'sqlite:///{db_path}'


config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig,
}
