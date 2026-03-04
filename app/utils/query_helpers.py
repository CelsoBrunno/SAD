# -*- coding: utf-8 -*-
"""Helpers para queries SQLAlchemy."""
from sqlalchemy import or_
from sqlalchemy.sql import false


MIN_CHARS_BUSCA = 3


def apply_search_filter(query, busca, *columns):
    """
    Aplica filtro LIKE em colunas quando busca tem pelo menos MIN_CHARS_BUSCA caracteres.
    query: query SQLAlchemy
    busca: termo de busca (string)
    columns: colunas do modelo (ex: Aluno.nome, Aluno.cpf)
    """
    busca = (busca or '').strip()
    if len(busca) < MIN_CHARS_BUSCA:
        return query.filter(false())
    t = f'%{busca}%'
    return query.filter(or_(*[c.like(t) for c in columns]))
