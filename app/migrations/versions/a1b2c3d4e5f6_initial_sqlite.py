"""initial sqlite

Revision ID: a1b2c3d4e5f6
Revises:
Create Date: 2026-02-24

"""
from alembic import op
import sqlalchemy as sa


revision = 'a1b2c3d4e5f6'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('user',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('username', sa.String(80), nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('username')
    )
    op.create_table('aluno',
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
        sa.UniqueConstraint('cpf')
    )
    op.create_table('documento',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('aluno_id', sa.Integer(), nullable=False),
        sa.Column('certidao', sa.Boolean(), nullable=True, server_default='0'),
        sa.Column('rg', sa.Boolean(), nullable=True, server_default='0'),
        sa.Column('cpf', sa.Boolean(), nullable=True, server_default='0'),
        sa.Column('endereco', sa.Boolean(), nullable=True, server_default='0'),
        sa.Column('foto', sa.Boolean(), nullable=True, server_default='0'),
        sa.Column('historico', sa.Boolean(), nullable=True, server_default='0'),
        sa.Column('certificado', sa.Boolean(), nullable=True, server_default='0'),
        sa.Column('diploma', sa.Boolean(), nullable=True, server_default='0'),
        sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=True, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['aluno_id'], ['aluno.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('aluno_id')
    )
    op.create_table('registro',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('aluno_id', sa.Integer(), nullable=False),
        sa.Column('data_matricula', sa.Date(), nullable=False),
        sa.Column('livro_registro', sa.String(100), nullable=True),
        sa.Column('folha_registro', sa.String(50), nullable=True),
        sa.Column('data_emissao_diploma', sa.Date(), nullable=True),
        sa.Column('numero_registro_diploma', sa.String(100), nullable=True),
        sa.Column('observacoes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=True, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['aluno_id'], ['aluno.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_aluno', 'registro', ['aluno_id'], unique=False)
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
    op.drop_index('idx_aluno', 'registro')
    op.drop_table('registro')
    op.drop_table('documento')
    op.drop_table('aluno')
    op.drop_table('user')
