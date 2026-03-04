# -*- coding: utf-8 -*-
"""Testes da API de Registros."""
from datetime import date
import pytest
from models import Aluno, Documento, Registro


@pytest.fixture
def aluno_apto(db_fresh):
    """Aluno com documentos obrigatórios completos. Retorna dict com id."""
    with db_fresh['app'].app_context():
        a = Aluno(
            nome='Pedro Lima',
            data_nascimento=date(1997, 7, 22),
            rg='5555555',
            cpf='55566677788',
            nome_mae='Lúcia Lima',
            endereco='Av Y',
            telefone='11666666666',
            curso='Enfermagem',
            turma='E1',
            turno='integral',
            ano_ingresso=2018
        )
        db_fresh['db'].session.add(a)
        db_fresh['db'].session.commit()
        aid = a.id
        d = Documento(aluno_id=aid, certidao=True, rg=True, cpf=True, endereco=True,
                      foto=True, historico=True, certificado=True, diploma=False)
        db_fresh['db'].session.add(d)
        db_fresh['db'].session.commit()
        return {'id': aid}


def test_criar_registro(logged_client, aluno_apto):
    """POST /api/registros cria registro com documentos ok."""
    data = {
        'aluno_id': aluno_apto['id'],
        'data_matricula': '2024-01-15',
        'livro_registro': 'L1',
        'folha_registro': 'F10'
    }
    r = logged_client.post('/api/registros', json=data)
    assert r.status_code == 201
    assert r.json['aluno_id'] == aluno_apto['id']
    assert r.json['data_matricula'] == '2024-01-15'


def test_criar_registro_sem_docs(logged_client, db_fresh):
    """POST sem documentos obrigatórios retorna 400."""
    with db_fresh['app'].app_context():
        a = Aluno(
            nome='Sem Doc',
            data_nascimento=date(2000, 1, 1),
            rg='999',
            cpf='99988877766',
            nome_mae='Mãe',
            endereco='Rua',
            telefone='11555555555',
            curso='C',
            turma='T',
            turno='manha',
            ano_ingresso=2023
        )
        db_fresh['db'].session.add(a)
        db_fresh['db'].session.commit()
        aid = a.id
    r = logged_client.post('/api/registros', json={'aluno_id': aid, 'data_matricula': '2024-01-01'})
    assert r.status_code == 400
