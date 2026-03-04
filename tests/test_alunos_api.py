# -*- coding: utf-8 -*-
"""Testes da API de Alunos."""
from datetime import date
import pytest
from models import Aluno


@pytest.fixture
def aluno_sample(db_fresh):
    """Cria um aluno de exemplo. Retorna dict com id para evitar DetachedInstanceError."""
    with db_fresh['app'].app_context():
        a = Aluno(
            nome='João Silva',
            data_nascimento=date(2000, 1, 15),
            rg='1234567',
            cpf='98765432100',
            nome_mae='Maria Silva',
            endereco='Rua A, 1',
            telefone='11999999999',
            curso='Informática',
            turma='T1',
            turno='manha',
            ano_ingresso=2020
        )
        db_fresh['db'].session.add(a)
        db_fresh['db'].session.commit()
        return {'id': a.id}


def test_get_alunos_empty(logged_client, db_fresh):
    """GET /api/alunos retorna lista vazia quando não há alunos."""
    r = logged_client.get('/api/alunos')
    assert r.status_code == 200
    assert r.json == []


def test_post_aluno(logged_client, db_fresh):
    """POST /api/alunos cria aluno com dados válidos."""
    data = {
            'nome': 'Maria Santos',
            'data_nascimento': '1999-05-20',
            'rg': '9876543',
            'cpf': '98765432100',
            'nome_mae': 'Ana Santos',
            'endereco': 'Av B, 10',
            'telefone': '11888888888',
            'curso': 'Administração',
            'turma': 'T2',
            'turno': 'tarde',
            'ano_ingresso': 2021
    }
    r = logged_client.post('/api/alunos', json=data)
    assert r.status_code == 201
    j = r.json
    assert j['nome'] == 'Maria Santos'
    assert j['cpf'] == '98765432100'
    assert 'id' in j


def test_get_aluno_by_id(logged_client, aluno_sample):
    """GET /api/alunos/<id> retorna aluno."""
    r = logged_client.get(f'/api/alunos/{aluno_sample["id"]}')
    assert r.status_code == 200
    assert r.json['nome'] == 'João Silva'


def test_put_aluno(logged_client, aluno_sample):
    """PUT /api/alunos/<id> atualiza aluno."""
    data = {'nome': 'João Atualizado', 'data_nascimento': '2000-01-15', 'rg': '1234567',
            'cpf': '98765432100', 'nome_mae': 'Maria', 'endereco': 'Rua A', 'telefone': '11999999999',
            'curso': 'Info', 'turma': 'T1', 'turno': 'manha', 'ano_ingresso': 2020}
    r = logged_client.put(f'/api/alunos/{aluno_sample["id"]}', json=data)
    assert r.status_code == 200
    assert r.json['nome'] == 'João Atualizado'


def test_delete_aluno(logged_client, db_fresh, aluno_sample):
    """DELETE /api/alunos/<id> remove aluno."""
    aid = aluno_sample['id']
    r = logged_client.delete(f'/api/alunos/{aid}')
    assert r.status_code == 204
    with db_fresh['app'].app_context():
        from extensions import db
        assert db.session.get(Aluno, aid) is None


def test_post_aluno_invalid_json(logged_client, db_fresh):
    """POST com corpo inválido retorna 400."""
    r = logged_client.post('/api/alunos', data='not json', headers={'Content-Type': 'text/plain'})
    assert r.status_code == 400


def test_post_aluno_invalid_cpf(logged_client, db_fresh):
    """POST com CPF inválido retorna 400."""
    data = {
        'nome': 'Teste',
        'data_nascimento': '1999-05-20',
        'rg': '1234567',
        'cpf': '12345678901',  # CPF inválido (dígitos verificadores)
        'nome_mae': 'Mãe',
        'endereco': 'Rua X',
        'telefone': '11999999999',
        'curso': 'Curso',
        'turma': 'T1',
        'turno': 'manha',
        'ano_ingresso': 2021
    }
    r = logged_client.post('/api/alunos', json=data)
    assert r.status_code == 400
    assert 'CPF' in r.json.get('erro', '')
