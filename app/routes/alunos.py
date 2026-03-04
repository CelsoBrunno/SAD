# -*- coding: utf-8 -*-
"""API de Alunos."""
from flask import Blueprint, request, jsonify, abort
from flask_login import login_required
from extensions import db
from utils.query_helpers import apply_search_filter
from models import Aluno, Documento
from utils.validators import (
    get_json_or_400, get_required, parse_date_safe, parse_date_or_keep,
    validar_cpf, api_db_safe
)

alunos_bp = Blueprint('alunos', __name__, url_prefix='/api')


def _normalize_cpf(val):
    """Remove formatação do CPF."""
    return (val or '').replace('.', '').replace('-', '')


@alunos_bp.route('/alunos', methods=['GET'])
@login_required
def listar_alunos():
    """
    Lista alunos com busca opcional.
    ---
    parameters:
      - name: q
        in: query
        type: string
        description: Termo de busca (nome, CPF, curso ou turma)
    responses:
      200:
        description: Lista de alunos
    """
    busca = request.args.get('q', '').strip()
    query = apply_search_filter(
        Aluno.query, busca,
        Aluno.nome, Aluno.cpf, Aluno.curso, Aluno.turma
    )
    alunos = query.order_by(Aluno.nome).all()
    return jsonify([a.to_dict() for a in alunos])


@alunos_bp.route('/alunos', methods=['POST'])
@login_required
@api_db_safe(duplicate_msg='Já existe matrícula deste CPF neste curso.')
def criar_aluno():
    """Cria novo aluno."""
    data, err_resp = get_json_or_400()
    if err_resp:
        return err_resp[0], err_resp[1]
    nome = get_required(data, 'nome', 'Nome é obrigatório.')
    data_nascimento = parse_date_safe(get_required(data, 'data_nascimento', 'Data de nascimento é obrigatória.'))
    rg = get_required(data, 'rg', 'RG é obrigatório.')
    cpf = validar_cpf(get_required(data, 'cpf', 'CPF é obrigatório.'))
    nome_mae = get_required(data, 'nome_mae', 'Nome da mãe é obrigatório.')
    endereco = get_required(data, 'endereco', 'Endereço é obrigatório.')
    telefone = get_required(data, 'telefone', 'Telefone é obrigatório.')
    curso = get_required(data, 'curso', 'Curso é obrigatório.')
    turma = get_required(data, 'turma', 'Turma é obrigatória.')
    turno = get_required(data, 'turno', 'Turno é obrigatório.')
    ano_ingresso = int(get_required(data, 'ano_ingresso', 'Ano de ingresso é obrigatório.'))

    rg_expedidor = data.get('rg_expedidor') or None
    rg_data_expedicao = parse_date_safe(data.get('rg_data_expedicao'))
    if Aluno.query.filter_by(cpf=cpf, curso=curso).first():
        return jsonify({'erro': 'Já existe matrícula deste CPF neste curso.'}), 400
    nome_pai = data.get('nome_pai') or None
    email = data.get('email') or None
    nacionalidade = data.get('nacionalidade') or None
    naturalidade = data.get('naturalidade') or None
    uf = data.get('uf') or None
    ano_formatura = int(data['ano_formatura']) if data.get('ano_formatura') else None
    status = data.get('status', 'ativo')

    aluno = Aluno(
        nome=nome,
        data_nascimento=data_nascimento,
        rg=rg,
        rg_expedidor=rg_expedidor,
        rg_data_expedicao=rg_data_expedicao,
        cpf=cpf,
        nacionalidade=nacionalidade,
        naturalidade=naturalidade,
        uf=uf,
        nome_mae=nome_mae,
        nome_pai=nome_pai,
        endereco=endereco,
        telefone=telefone,
        email=email,
        curso=curso,
        turma=turma,
        turno=turno,
        ano_ingresso=ano_ingresso,
        ano_formatura=ano_formatura,
        status=status
    )
    db.session.add(aluno)
    db.session.commit()
    return jsonify(aluno.to_dict()), 201


@alunos_bp.route('/alunos/<int:id>', methods=['GET', 'PUT', 'DELETE'])
@login_required
@api_db_safe(duplicate_msg='Já existe matrícula deste CPF neste curso.')
def aluno_id(id):
    """GET, PUT ou DELETE de aluno por ID."""
    aluno = db.session.get(Aluno, id)
    if aluno is None:
        abort(404)
    if request.method == 'GET':
        return jsonify(aluno.to_dict())

    if request.method == 'PUT':
        data, err_resp = get_json_or_400()
        if err_resp:
            return err_resp[0], err_resp[1]
        aluno.nome = data.get('nome', aluno.nome)
        aluno.data_nascimento = parse_date_or_keep(data.get('data_nascimento'), aluno.data_nascimento)
        aluno.rg = data.get('rg', aluno.rg)
        aluno.rg_expedidor = data.get('rg_expedidor') or None
        aluno.rg_data_expedicao = parse_date_or_keep(data.get('rg_data_expedicao'), aluno.rg_data_expedicao)
        cpf_val = data.get('cpf', aluno.cpf)
        curso_val = data.get('curso', aluno.curso)
        novo_cpf = validar_cpf(cpf_val) if cpf_val else aluno.cpf
        novo_curso = curso_val if curso_val else aluno.curso
        outro = Aluno.query.filter(Aluno.cpf == novo_cpf, Aluno.curso == novo_curso, Aluno.id != id).first()
        if outro:
            return jsonify({'erro': 'Já existe matrícula deste CPF neste curso.'}), 400
        aluno.cpf = novo_cpf
        aluno.curso = novo_curso
        aluno.nacionalidade = data.get('nacionalidade') or None
        aluno.naturalidade = data.get('naturalidade') or None
        aluno.uf = data.get('uf') or None
        aluno.nome_mae = data.get('nome_mae', aluno.nome_mae)
        aluno.nome_pai = data.get('nome_pai') or None
        aluno.endereco = data.get('endereco', aluno.endereco)
        aluno.telefone = data.get('telefone', aluno.telefone)
        aluno.email = data.get('email') or None
        aluno.turma = data.get('turma', aluno.turma)
        aluno.turno = data.get('turno', aluno.turno)
        aluno.ano_ingresso = int(data.get('ano_ingresso', aluno.ano_ingresso))
        aluno.ano_formatura = int(data['ano_formatura']) if data.get('ano_formatura') else None
        aluno.status = data.get('status', aluno.status)
        db.session.commit()
        return jsonify(aluno.to_dict())

    if request.method == 'DELETE':
        db.session.delete(aluno)
        db.session.commit()
        return '', 204


@alunos_bp.route('/alunos/por-cpf')
@login_required
def aluno_por_cpf():
    """
    Busca aluno por CPF. Retorna o primeiro encontrado (para preencher dados em nova matrícula).
    ---
    parameters:
      - name: cpf
        in: query
        type: string
        required: true
        description: CPF (com ou sem formatação)
    responses:
      200:
        description: Aluno encontrado ou null
    """
    cpf_raw = _normalize_cpf(request.args.get('cpf', ''))
    if len(cpf_raw) != 11:
        return jsonify(None)
    try:
        cpf = validar_cpf(cpf_raw)
    except ValueError:
        return jsonify(None)
    aluno = Aluno.query.filter_by(cpf=cpf).first()
    return jsonify(aluno.to_dict() if aluno else None)


@alunos_bp.route('/alunos/aptos-registro')
@login_required
def alunos_aptos_registro():
    """Retorna alunos com documentos obrigatórios completos (exceto diploma)."""
    alunos = (Aluno.query.join(Documento).filter(
        Documento.certidao == True,
        Documento.rg == True,
        Documento.cpf == True,
        Documento.endereco == True,
        Documento.foto == True,
        Documento.historico == True,
        Documento.certificado == True
    ).order_by(Aluno.nome).all())
    return jsonify([a.to_dict() for a in alunos])
