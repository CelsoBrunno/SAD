# -*- coding: utf-8 -*-
"""Rotas de páginas principais."""
from flask import Blueprint, render_template, abort
from flask_login import login_required
from extensions import db
from models import Registro
from utils.formatters import formatar_cpf, calcular_data_conclusao

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
@login_required
def index():
    """Página inicial - Cadastro de Alunos."""
    return render_template('index.html', active='alunos')


@main_bp.route('/documentos')
@login_required
def documentos():
    """Página de Controle de Documentos."""
    return render_template('documentos.html', active='documentos')


@main_bp.route('/registros')
@login_required
def registros():
    """Página de Registro e Acompanhamento."""
    return render_template('registro.html', active='registros')


@main_bp.route('/registro/<int:id>/imprimir')
@login_required
def registro_imprimir(id):
    """Página de impressão do Livro de Registro de Diploma."""
    reg = db.session.get(Registro, id)
    if reg is None:
        abort(404)
    aluno = reg.aluno
    cpf_fmt = formatar_cpf(aluno.cpf)
    data_conclusao = calcular_data_conclusao(aluno, reg)
    return render_template(
        'registro_impressao.html',
        reg=reg,
        aluno=aluno,
        cpf_fmt=cpf_fmt,
        data_conclusao=data_conclusao,
    )


@main_bp.route('/relatorios')
@login_required
def relatorios():
    """Página de Relatórios."""
    return render_template('relatorios.html', active='relatorios')
