# -*- coding: utf-8 -*-
"""API de Registros de diploma."""
from flask import Blueprint, request, jsonify, abort
from flask_login import login_required
from sqlalchemy.orm import joinedload
from extensions import db
from models import Aluno, Documento, Registro
from datetime import date
from utils.validators import get_json_or_400, parse_date_safe, parse_date_or_keep, api_db_safe
from utils.query_helpers import apply_search_filter

registros_bp = Blueprint('registros', __name__, url_prefix='/api')


@registros_bp.route('/registros', methods=['GET'])
@login_required
def listar_registros():
    """Lista registros com busca e filtro por aluno."""
    busca = request.args.get('q', '').strip()
    aluno_id = request.args.get('aluno_id', type=int)
    query = Registro.query.options(joinedload(Registro.aluno)).join(Aluno)
    query = apply_search_filter(query, busca, Aluno.nome, Aluno.curso, Aluno.turma)
    if aluno_id:
        query = query.filter(Registro.aluno_id == aluno_id)
    regs = query.order_by(Registro.data_matricula.desc()).all()
    return jsonify([r.to_dict() for r in regs])


@registros_bp.route('/registros', methods=['POST'])
@login_required
@api_db_safe()
def criar_registro():
    """Cria registro de diploma (exige documentos obrigatórios)."""
    data, err_resp = get_json_or_400()
    if err_resp:
        return err_resp[0], err_resp[1]
    aluno_id = int(data.get('aluno_id') or 0)
    if not aluno_id:
        return jsonify({'erro': 'aluno_id é obrigatório.'}), 400
    data_matricula = parse_date_safe(data.get('data_matricula'))
    if not data_matricula:
        return jsonify({'erro': 'Data de matrícula é obrigatória.'}), 400

    doc = Documento.query.filter_by(aluno_id=aluno_id).first()
    if not doc:
        return jsonify({
            'erro': 'O aluno não possui registro de documentos. Complete todos os itens na aba Documentos antes de criar o registro de diploma.'
        }), 400
    docs_obrigatorios = [
        doc.certidao, doc.rg, doc.cpf, doc.endereco,
        doc.foto, doc.historico, doc.certificado
    ]
    if not all(docs_obrigatorios):
        return jsonify({
            'erro': 'O aluno precisa ter todos os documentos (exceto Diploma) marcados como entregues na aba Documentos antes de criar o registro de diploma.'
        }), 400

    data_emissao = parse_date_safe(data.get('data_emissao_diploma'))

    reg = Registro(
        aluno_id=aluno_id,
        data_matricula=data_matricula,
        livro_registro=data.get('livro_registro') or None,
        folha_registro=data.get('folha_registro') or None,
        data_emissao_diploma=data_emissao,
        numero_registro_diploma=data.get('numero_registro_diploma') or None,
        observacoes=data.get('observacoes') or None
    )
    doc.diploma = True
    db.session.add(reg)
    db.session.commit()
    return jsonify(reg.to_dict()), 201


@registros_bp.route('/registros/<int:id>', methods=['GET', 'PUT', 'DELETE'])
@login_required
@api_db_safe()
def registro_id(id):
    """GET, PUT ou DELETE de registro por ID."""
    reg = db.session.get(Registro, id)
    if reg is None:
        abort(404)
    if request.method == 'GET':
        return jsonify(reg.to_dict())

    if request.method == 'PUT':
        data, err_resp = get_json_or_400()
        if err_resp:
            return err_resp[0], err_resp[1]
        reg.data_matricula = parse_date_or_keep(data.get('data_matricula'), reg.data_matricula)
        reg.livro_registro = data.get('livro_registro') or None
        reg.folha_registro = data.get('folha_registro') or None
        reg.data_emissao_diploma = parse_date_or_keep(data.get('data_emissao_diploma'), reg.data_emissao_diploma)
        reg.numero_registro_diploma = data.get('numero_registro_diploma') or None
        reg.observacoes = data.get('observacoes') or None
        db.session.commit()
        return jsonify(reg.to_dict())

    if request.method == 'DELETE':
        aluno_id = reg.aluno_id
        db.session.delete(reg)
        db.session.commit()
        restantes = Registro.query.filter_by(aluno_id=aluno_id).count()
        if restantes == 0:
            doc = Documento.query.filter_by(aluno_id=aluno_id).first()
            if doc:
                doc.diploma = False
                db.session.commit()
        return '', 204
