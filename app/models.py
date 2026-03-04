# -*- coding: utf-8 -*-
"""Modelos do banco de dados."""
from datetime import date
from flask_login import UserMixin
from extensions import db


class User(UserMixin, db.Model):
    """Modelo de usuário para autenticação."""
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)


class Aluno(db.Model):
    """Modelo de Aluno (matrícula = pessoa + curso). Mesmo CPF pode ter várias matrículas em cursos diferentes."""
    __tablename__ = 'aluno'
    __table_args__ = (db.UniqueConstraint('cpf', 'curso', name='uq_aluno_cpf_curso'),)

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nome = db.Column(db.String(255), nullable=False)
    data_nascimento = db.Column(db.Date, nullable=False)
    rg = db.Column(db.String(20), nullable=False)
    rg_expedidor = db.Column(db.String(100))
    rg_data_expedicao = db.Column(db.Date)
    cpf = db.Column(db.String(14), nullable=False)
    nacionalidade = db.Column(db.String(100))
    naturalidade = db.Column(db.String(100))
    uf = db.Column(db.String(2))
    nome_mae = db.Column(db.String(255), nullable=False)
    nome_pai = db.Column(db.String(255))
    endereco = db.Column(db.String(500), nullable=False)
    telefone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(255))
    curso = db.Column(db.String(255), nullable=False)
    turma = db.Column(db.String(100), nullable=False)
    turno = db.Column(db.Enum('manha', 'tarde', 'noite', 'integral'), nullable=False)
    ano_ingresso = db.Column(db.Integer, nullable=False)
    ano_formatura = db.Column(db.Integer)
    status = db.Column(db.Enum('ativo', 'concluido', 'evadido'), default='ativo')
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, server_default=db.func.now(), onupdate=db.func.now())

    documentos = db.relationship('Documento', backref='aluno', uselist=False, cascade='all, delete-orphan')
    registros = db.relationship('Registro', backref='aluno', cascade='all, delete-orphan')

    def to_dict(self):
        """Serializa para JSON."""
        return {
            'id': self.id,
            'nome': self.nome,
            'data_nascimento': self.data_nascimento.isoformat() if self.data_nascimento else None,
            'rg': self.rg,
            'rg_expedidor': self.rg_expedidor or '',
            'rg_data_expedicao': self.rg_data_expedicao.isoformat() if self.rg_data_expedicao else None,
            'cpf': self.cpf,
            'nacionalidade': self.nacionalidade or '',
            'naturalidade': self.naturalidade or '',
            'uf': self.uf or '',
            'nome_mae': self.nome_mae,
            'nome_pai': self.nome_pai or '',
            'endereco': self.endereco,
            'telefone': self.telefone,
            'email': self.email or '',
            'curso': self.curso,
            'turma': self.turma,
            'turno': self.turno,
            'ano_ingresso': self.ano_ingresso,
            'ano_formatura': self.ano_formatura or '',
            'status': self.status,
        }


class Documento(db.Model):
    """Modelo de Documentos (checklist por aluno)."""
    __tablename__ = 'documento'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    aluno_id = db.Column(db.Integer, db.ForeignKey('aluno.id', ondelete='CASCADE'), nullable=False)
    certidao = db.Column(db.Boolean, default=False)
    rg = db.Column(db.Boolean, default=False)
    cpf = db.Column(db.Boolean, default=False)
    endereco = db.Column(db.Boolean, default=False)
    foto = db.Column(db.Boolean, default=False)
    historico = db.Column(db.Boolean, default=False)
    certificado = db.Column(db.Boolean, default=False)
    diploma = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, server_default=db.func.now(), onupdate=db.func.now())

    def to_dict(self):
        """Serializa para JSON."""
        return {
            'id': self.id,
            'aluno_id': self.aluno_id,
            'certidao': bool(self.certidao),
            'rg': bool(self.rg),
            'cpf': bool(self.cpf),
            'endereco': bool(self.endereco),
            'foto': bool(self.foto),
            'historico': bool(self.historico),
            'certificado': bool(self.certificado),
            'diploma': bool(self.diploma),
        }


class Registro(db.Model):
    """Modelo de Registro e Acompanhamento."""
    __tablename__ = 'registro'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    aluno_id = db.Column(db.Integer, db.ForeignKey('aluno.id', ondelete='CASCADE'), nullable=False)
    data_matricula = db.Column(db.Date, nullable=False)
    livro_registro = db.Column(db.String(100))
    folha_registro = db.Column(db.String(50))
    data_emissao_diploma = db.Column(db.Date)
    numero_registro_diploma = db.Column(db.String(100))
    observacoes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, server_default=db.func.now(), onupdate=db.func.now())

    def to_dict(self):
        """Serializa para JSON."""
        return {
            'id': self.id,
            'aluno_id': self.aluno_id,
            'aluno_nome': self.aluno.nome if self.aluno else None,
            'aluno_curso': self.aluno.curso if self.aluno else None,
            'data_matricula': self.data_matricula.isoformat() if self.data_matricula else None,
            'livro_registro': self.livro_registro or '',
            'folha_registro': self.folha_registro or '',
            'data_emissao_diploma': self.data_emissao_diploma.isoformat() if self.data_emissao_diploma else None,
            'numero_registro_diploma': self.numero_registro_diploma or '',
            'observacoes': self.observacoes or '',
        }
