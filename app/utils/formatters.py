# -*- coding: utf-8 -*-
"""Funções de formatação."""
from datetime import date


def formatar_cpf(cpf):
    """
    Formata CPF para exibição: 000.000.000-00.
    Retorna o valor original se não tiver 11 dígitos.
    """
    if not cpf:
        return ''
    cpf_str = str(cpf).replace('.', '').replace('-', '')
    if len(cpf_str) == 11:
        return f"{cpf_str[:3]}.{cpf_str[3:6]}.{cpf_str[6:9]}-{cpf_str[9:]}"
    return cpf


def calcular_data_conclusao(aluno, registro):
    """
    Calcula a data de conclusão para impressão do registro.
    Usa ano_formatura (31/12/ano), data_emissao_diploma ou data_matricula.
    """
    if aluno.ano_formatura:
        return f"31/12/{aluno.ano_formatura}"
    if registro.data_emissao_diploma:
        return registro.data_emissao_diploma.strftime('%d/%m/%Y')
    return registro.data_matricula.strftime('%d/%m/%Y')
