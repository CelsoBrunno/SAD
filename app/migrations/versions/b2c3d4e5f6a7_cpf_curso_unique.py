"""cpf+curso unique

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2026-02-25

Altera constraint: CPF único -> CPF+curso único (mesma pessoa pode ter várias matrículas em cursos diferentes).
"""
from alembic import op
import sqlalchemy as sa


revision = 'b2c3d4e5f6a7'
down_revision = 'a1b2c3d4e5f6'
branch_labels = None
depends_on = None


def upgrade():
    # SQLite: recriar tabela aluno para trocar constraint
    op.create_table('aluno_new',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('nome', sa.String(255), nullable=False),
        sa.Column('data_nascimento', sa.Date(), nullable=False),
        sa.Column('rg', sa.String(20), nullable=False),
        sa.Column('rg_expedidor', sa.String(100), nullable=True),
        sa.Column('rg_data_expedicao', sa.Date(), nullable=True),
        sa.Column('cpf', sa.String(14), nullable=False),
        sa.Column('nacionalidade', sa.String(100), nullable=True),
        sa.Column('naturalidade', sa.String(100), nullable=True),
        sa.Column('uf', sa.String(2), nullable=True),
        sa.Column('nome_mae', sa.String(255), nullable=False),
        sa.Column('nome_pai', sa.String(255), nullable=True),
        sa.Column('endereco', sa.String(500), nullable=False),
        sa.Column('telefone', sa.String(20), nullable=False),
        sa.Column('email', sa.String(255), nullable=True),
        sa.Column('curso', sa.String(255), nullable=False),
        sa.Column('turma', sa.String(100), nullable=False),
        sa.Column('turno', sa.String(20), nullable=False),
        sa.Column('ano_ingresso', sa.Integer(), nullable=False),
        sa.Column('ano_formatura', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(20), nullable=True, server_default='ativo'),
        sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=True, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('cpf', 'curso', name='uq_aluno_cpf_curso')
    )
    op.execute('INSERT INTO aluno_new SELECT id, nome, data_nascimento, rg, rg_expedidor, rg_data_expedicao, '
               'cpf, nacionalidade, naturalidade, uf, nome_mae, nome_pai, endereco, telefone, email, '
               'curso, turma, turno, ano_ingresso, ano_formatura, status, created_at, updated_at FROM aluno')
    op.drop_table('aluno')
    op.rename_table('aluno_new', 'aluno')
    op.create_index('idx_cpf', 'aluno', ['cpf'], unique=False)
    op.create_index('idx_nome', 'aluno', ['nome'], unique=False)
    op.create_index('idx_curso', 'aluno', ['curso'], unique=False)
    op.create_index('idx_status', 'aluno', ['status'], unique=False)
    op.create_index('idx_turma', 'aluno', ['turma'], unique=False)


def downgrade():
    op.drop_index('idx_turma', 'aluno')
    op.drop_index('idx_status', 'aluno')
    op.drop_index('idx_curso', 'aluno')
    op.drop_index('idx_nome', 'aluno')
    op.drop_index('idx_cpf', 'aluno')
    op.create_table('aluno_old',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('nome', sa.String(255), nullable=False),
        sa.Column('data_nascimento', sa.Date(), nullable=False),
        sa.Column('rg', sa.String(20), nullable=False),
        sa.Column('rg_expedidor', sa.String(100), nullable=True),
        sa.Column('rg_data_expedicao', sa.Date(), nullable=True),
        sa.Column('cpf', sa.String(14), nullable=False),
        sa.Column('nacionalidade', sa.String(100), nullable=True),
        sa.Column('naturalidade', sa.String(100), nullable=True),
        sa.Column('uf', sa.String(2), nullable=True),
        sa.Column('nome_mae', sa.String(255), nullable=False),
        sa.Column('nome_pai', sa.String(255), nullable=True),
        sa.Column('endereco', sa.String(500), nullable=False),
        sa.Column('telefone', sa.String(20), nullable=False),
        sa.Column('email', sa.String(255), nullable=True),
        sa.Column('curso', sa.String(255), nullable=False),
        sa.Column('turma', sa.String(100), nullable=False),
        sa.Column('turno', sa.String(20), nullable=False),
        sa.Column('ano_ingresso', sa.Integer(), nullable=False),
        sa.Column('ano_formatura', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(20), nullable=True, server_default='ativo'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('cpf')
    )
    op.execute('INSERT INTO aluno_old SELECT id, nome, data_nascimento, rg, rg_expedidor, rg_data_expedicao, '
               'cpf, nacionalidade, naturalidade, uf, nome_mae, nome_pai, endereco, telefone, email, '
               'curso, turma, turno, ano_ingresso, ano_formatura, status, created_at, updated_at FROM aluno')
    op.drop_table('aluno')
    op.rename_table('aluno_old', 'aluno')
