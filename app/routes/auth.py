# -*- coding: utf-8 -*-
"""Rotas de autenticação."""
from flask import Blueprint, render_template, redirect, request, url_for
from flask_login import login_user, logout_user, login_required
from werkzeug.security import check_password_hash
from models import User

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Página de login e processamento do formulário."""
    if request.method == 'GET':
        return render_template('login.html')
    username = (request.form.get('username') or '').strip()
    password = request.form.get('password') or ''
    if not username or not password:
        return render_template('login.html', erro='Usuário e senha são obrigatórios.')
    user = User.query.filter_by(username=username).first()
    if not user or not check_password_hash(user.password_hash, password):
        return render_template('login.html', erro='Usuário ou senha incorretos.')
    login_user(user)
    next_url = request.args.get('next') or url_for('main.index')
    return redirect(next_url)


@auth_bp.route('/logout')
@login_required
def logout():
    """Encerra a sessão do usuário."""
    logout_user()
    return redirect(url_for('auth.login'))
