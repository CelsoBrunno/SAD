# -*- coding: utf-8 -*-
"""Testes da API de Documentos."""
from datetime import date
import pytest
from models import Aluno, Documento


@pytest.fixture
def aluno_com_doc(db_fresh):
    """Cria aluno com documento completo. Retorna dict com id."""
    with db_fresh['app'].app_context():
        a = Aluno(
            nome='Ana Costa',
            data_nascimento=date(1998, 3, 10),
            rg='1111111',
            cpf='11122233344',
            nome_mae='Carla Costa',
            endereco='Rua X',
            telefone='11777777777',
            curso='Pedagogia',
            turma='P1',
            turno='noite',
            ano_ingresso=2019
        )
        db_fresh['db'].session.add(a)
        db_fresh['db'].session.commit()
        aid = a.id
        d = Documento(aluno_id=aid, certidao=True, rg=True, cpf=True, endereco=True,
                      foto=True, historico=True, certificado=True, diploma=False)
        db_fresh['db'].session.add(d)
        db_fresh['db'].session.commit()
        return {'id': aid}


def test_listar_documentos_empty(logged_client, db_fresh):
    """GET /api/documentos retorna vazio sem alunos."""
    r = logged_client.get('/api/documentos')
    assert r.status_code == 200
    assert r.json == []


def test_criar_documento(logged_client, aluno_com_doc):
    """POST /api/documentos cria documento para aluno."""
    data = {'aluno_id': aluno_com_doc['id'], 'certidao': True, 'rg': True, 'cpf': True,
            'endereco': True, 'foto': True, 'historico': True, 'certificado': True}
    r = logged_client.post('/api/documentos', json=data)
    assert r.status_code == 201
    assert r.json['aluno_id'] == aluno_com_doc['id']
    assert r.json['certidao'] is True


def test_criar_documento_sem_aluno_id(logged_client, db_fresh):
    """POST sem aluno_id retorna 400."""
    r = logged_client.post('/api/documentos', json={})
    assert r.status_code == 400
