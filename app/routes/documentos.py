# -*- coding: utf-8 -*-
"""API de Documentos."""
from flask import Blueprint, request, jsonify, abort
from flask_login import login_required
from extensions import db
from models import Aluno, Documento
from utils.validators import get_json_or_400, api_db_safe
from utils.query_helpers import apply_search_filter

documentos_bp = Blueprint('documentos', __name__, url_prefix='/api')


@documentos_bp.route('/documentos', methods=['GET'])
@login_required
def listar_documentos():
    """Lista todos os alunos com status de documentos (evita N+1)."""
    busca = request.args.get('q', '').strip()
    query = apply_search_filter(Aluno.query, busca, Aluno.nome, Aluno.curso, Aluno.turma)
    alunos = query.order_by(Aluno.nome).all()
    if not alunos:
        return jsonify([])
    ids = [a.id for a in alunos]
    docs = Documento.query.filter(Documento.aluno_id.in_(ids)).all()
    doc_por_aluno = {d.aluno_id: d for d in docs}
    resultado = []
    for aluno in alunos:
        doc = doc_por_aluno.get(aluno.id)
        if doc:
            r = doc.to_dict()
            r['aluno_nome'] = aluno.nome
            r['aluno_curso'] = aluno.curso
            r['aluno_id'] = aluno.id
        else:
            r = {
                'id': None,
                'aluno_id': aluno.id,
                'aluno_nome': aluno.nome,
                'aluno_curso': aluno.curso,
                'certidao': False, 'rg': False, 'cpf': False, 'endereco': False,
                'foto': False, 'historico': False, 'certificado': False, 'diploma': False
            }
        resultado.append(r)
    return jsonify(resultado)


@documentos_bp.route('/documentos', methods=['POST'])
@login_required
@api_db_safe()
def criar_documento():
    """Cria ou atualiza documento do aluno."""
    data, err_resp = get_json_or_400()
    if err_resp:
        return err_resp[0], err_resp[1]
    aluno_id = int(data.get('aluno_id') or 0)
    if not aluno_id:
        return jsonify({'erro': 'aluno_id é obrigatório.'}), 400
    existing = Documento.query.filter_by(aluno_id=aluno_id).first()
    if existing:
        existing.certidao = bool(data.get('certidao'))
        existing.rg = bool(data.get('rg'))
        existing.cpf = bool(data.get('cpf'))
        existing.endereco = bool(data.get('endereco'))
        existing.foto = bool(data.get('foto'))
        existing.historico = bool(data.get('historico'))
        existing.certificado = bool(data.get('certificado'))
    else:
        doc = Documento(
            aluno_id=aluno_id,
            certidao=bool(data.get('certidao')),
            rg=bool(data.get('rg')),
            cpf=bool(data.get('cpf')),
            endereco=bool(data.get('endereco')),
            foto=bool(data.get('foto')),
            historico=bool(data.get('historico')),
            certificado=bool(data.get('certificado')),
            diploma=False
        )
        db.session.add(doc)
    db.session.commit()
    doc = Documento.query.filter_by(aluno_id=aluno_id).first()
    r = doc.to_dict()
    r['aluno_nome'] = doc.aluno.nome
    r['aluno_curso'] = doc.aluno.curso
    return jsonify(r), 201


@documentos_bp.route('/documentos/<int:id>', methods=['GET', 'PUT', 'DELETE'])
@login_required
@api_db_safe()
def documento_id(id):
    """GET, PUT ou DELETE de documento por ID."""
    doc = db.session.get(Documento, id)
    if doc is None:
        abort(404)
    if request.method == 'GET':
        r = doc.to_dict()
        r['aluno_nome'] = doc.aluno.nome
        r['aluno_curso'] = doc.aluno.curso
        return jsonify(r)

    if request.method == 'PUT':
        data, err_resp = get_json_or_400()
        if err_resp:
            return err_resp[0], err_resp[1]
        aluno_id_body = data.get('aluno_id')
        if aluno_id_body is not None and int(aluno_id_body or 0) != doc.aluno_id:
            return jsonify({'erro': 'aluno_id não pode ser alterado.'}), 400
        doc.certidao = bool(data.get('certidao', doc.certidao))
        doc.rg = bool(data.get('rg', doc.rg))
        doc.cpf = bool(data.get('cpf', doc.cpf))
        doc.endereco = bool(data.get('endereco', doc.endereco))
        doc.foto = bool(data.get('foto', doc.foto))
        doc.historico = bool(data.get('historico', doc.historico))
        doc.certificado = bool(data.get('certificado', doc.certificado))
        db.session.commit()
        r = doc.to_dict()
        r['aluno_nome'] = doc.aluno.nome
        r['aluno_curso'] = doc.aluno.curso
        return jsonify(r)

    if request.method == 'DELETE':
        db.session.delete(doc)
        db.session.commit()
        return '', 204
