# -*- coding: utf-8 -*-
"""API de Relatórios."""
from flask import Blueprint, jsonify
from flask_login import login_required
from sqlalchemy import func, case
from extensions import db
from models import Aluno

relatorios_bp = Blueprint('relatorios', __name__, url_prefix='/api')


@relatorios_bp.route('/relatorios/resumo')
@login_required
def relatorio_resumo():
    """Resumo geral: total, ativos, concluídos, evadidos (uma única query)."""
    row = db.session.query(
        func.count(Aluno.id).label('total'),
        func.sum(case((Aluno.status == 'ativo', 1), else_=0)).label('ativos'),
        func.sum(case((Aluno.status == 'concluido', 1), else_=0)).label('concluidos'),
        func.sum(case((Aluno.status == 'evadido', 1), else_=0)).label('evadidos')
    ).first()
    return jsonify({
        'total': row[0] or 0,
        'ativos': row[1] or 0,
        'concluidos': row[2] or 0,
        'evadidos': row[3] or 0
    })


@relatorios_bp.route('/relatorios/por-curso')
@login_required
def relatorio_curso():
    """Alunos agrupados por curso."""
    rows = db.session.query(
        Aluno.curso,
        func.count(Aluno.id).label('total'),
        func.sum(case((Aluno.status == 'ativo', 1), else_=0)).label('ativos'),
        func.sum(case((Aluno.status == 'concluido', 1), else_=0)).label('concluidos'),
        func.sum(case((Aluno.status == 'evadido', 1), else_=0)).label('evadidos')
    ).group_by(Aluno.curso).all()
    return jsonify([{
        'curso': r[0],
        'total': r[1],
        'ativos': r[2] or 0,
        'concluidos': r[3] or 0,
        'evadidos': r[4] or 0
    } for r in rows])


@relatorios_bp.route('/relatorios/por-turma')
@login_required
def relatorio_turma():
    """Alunos agrupados por turma."""
    rows = db.session.query(
        Aluno.turma,
        func.count(Aluno.id).label('total'),
        func.sum(case((Aluno.status == 'ativo', 1), else_=0)).label('ativos'),
        func.sum(case((Aluno.status == 'concluido', 1), else_=0)).label('concluidos'),
        func.sum(case((Aluno.status == 'evadido', 1), else_=0)).label('evadidos')
    ).group_by(Aluno.turma).all()
    return jsonify([{
        'turma': r[0],
        'total': r[1],
        'ativos': r[2] or 0,
        'concluidos': r[3] or 0,
        'evadidos': r[4] or 0
    } for r in rows])
