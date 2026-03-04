# -*- coding: utf-8 -*-
"""Testes da API de Relatórios."""

def test_relatorio_resumo(logged_client, db_fresh):
    """GET /api/relatorios/resumo retorna totais."""
    r = logged_client.get('/api/relatorios/resumo')
    assert r.status_code == 200
    j = r.json
    assert 'total' in j
    assert 'ativos' in j
    assert 'concluidos' in j
    assert 'evadidos' in j


def test_relatorio_por_curso(logged_client, db_fresh):
    """GET /api/relatorios/por-curso retorna lista."""
    r = logged_client.get('/api/relatorios/por-curso')
    assert r.status_code == 200
    assert isinstance(r.json, list)


def test_relatorio_por_turma(logged_client, db_fresh):
    """GET /api/relatorios/por-turma retorna lista."""
    r = logged_client.get('/api/relatorios/por-turma')
    assert r.status_code == 200
    assert isinstance(r.json, list)
