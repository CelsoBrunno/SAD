# -*- coding: utf-8 -*-
"""Funções de validação de entrada."""
import logging
from datetime import date
from functools import wraps
from flask import request, jsonify
from sqlalchemy.exc import IntegrityError

logger = logging.getLogger(__name__)


def get_json_or_400():
    """
    Obtém JSON do request. Retorna (data, None) ou (None, (response, status)).
    """
    data = request.get_json(silent=True)
    if data is None:
        return None, (jsonify({'erro': 'Corpo da requisição inválido ou não é JSON.'}), 400)
    return data, None


def get_required(data, key, msg=None):
    """
    Retorna data[key] se existir. Levanta ValueError com msg se não existir.
    """
    if key not in data or data[key] is None or (isinstance(data[key], str) and not data[key].strip()):
        raise ValueError(msg or f"Campo '{key}' é obrigatório.")
    return data[key]


def parse_date_safe(val):
    """
    Converte string para date. Retorna None se val for vazio/None.
    Levanta ValueError se a data for inválida.
    """
    if val is None or (isinstance(val, str) and not val.strip()):
        return None
    try:
        return date.fromisoformat(val)
    except (ValueError, TypeError) as e:
        raise ValueError(f"Data inválida: {val}") from e


def is_duplicate_error(msg):
    """Verifica se a mensagem de erro indica violação de UNIQUE (CPF duplicado)."""
    if not msg:
        return False
    m = str(msg).lower()
    return 'duplicate' in m or 'unique' in m or '1062' in m


def validar_cpf(cpf):
    """
    Valida CPF (dígitos verificadores). CPF deve ter 11 dígitos numéricos.
    Levanta ValueError se inválido.
    """
    if not cpf or not isinstance(cpf, str):
        raise ValueError('CPF é obrigatório.')
    nums = ''.join(c for c in cpf if c.isdigit())
    if len(nums) != 11:
        raise ValueError('CPF deve ter 11 dígitos.')
    if len(set(nums)) == 1:  # 111.111.111-11 etc
        raise ValueError('CPF inválido.')
    # Dígitos verificadores (pesos: 10-2 para 9 dígitos, 11-2 para 10 dígitos)
    def calc_dv(digs):
        peso_inicial = len(digs) + 1
        s = sum(int(d) * (peso_inicial - i) for i, d in enumerate(digs))
        r = s % 11
        return 0 if r < 2 else 11 - r
    if int(nums[9]) != calc_dv(nums[:9]) or int(nums[10]) != calc_dv(nums[:10]):
        raise ValueError('CPF inválido.')
    return nums


def parse_date_or_keep(val, current):
    """Retorna data parseada ou mantém current se val for vazio/None."""
    parsed = parse_date_safe(val)
    return parsed if parsed is not None else current


def api_db_safe(duplicate_msg=None):
    """
    Decorator que trata ValueError, IntegrityError e Exception em rotas API.
    Faz rollback e retorna JSON com erro. duplicate_msg: mensagem quando
    is_duplicate_error detecta CPF/UNIQUE duplicado.
    """
    from extensions import db

    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            try:
                return f(*args, **kwargs)
            except ValueError as e:
                db.session.rollback()
                return jsonify({'erro': str(e)}), 400
            except IntegrityError as e:
                db.session.rollback()
                if duplicate_msg and is_duplicate_error(str(e)):
                    return jsonify({'erro': duplicate_msg}), 400
                logger.exception(e)
                return jsonify({'erro': 'Erro de integridade no banco.'}), 400
            except Exception as e:
                db.session.rollback()
                logger.exception(e)
                return jsonify({'erro': str(e)}), 400
        return wrapper
    return decorator
