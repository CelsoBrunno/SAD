# -*- coding: utf-8 -*-
"""
Script para popular o banco com dados de teste.
Cria alunos com cadastros completos e incompletos, documentos e registros.

Uso: python scripts/seed.py
(Execute na raiz do projeto)
"""
import sys
from pathlib import Path
from datetime import date

# Adiciona o diretório app ao path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root / "app"))

from app import create_app
from extensions import db
from models import Aluno, Documento, Registro, User
from werkzeug.security import generate_password_hash

# Cursos para os 50 novos alunos
CURSOS_NOVOS = [
    "Técnico em Segurança do Trabalho",
    "Técnico em Nutrição",
    "Técnico em Jogos Digitais",
    "Técnico em Recursos Humanos",
]

# 40 pessoas únicas + 10 com 2ª matrícula = 50 matrículas
# Formato: (nome, ano_nasc, rg_base, nome_mae, uf, curso1, curso2_ou_none)
PESSOAS_50 = [
    ("Bruno Carvalho Lima", 1999, "2001001", "Luciana Carvalho", "DF", 0, None),
    ("Camila Rodrigues Santos", 2000, "2001002", "Mariana Rodrigues", "SP", 1, None),
    ("Diego Almeida Costa", 1998, "2001003", "Fernanda Almeida", "MG", 2, 3),
    ("Eduarda Martins Pereira", 2001, "2001004", "Adriana Martins", "RJ", 3, 0),
    ("Felipe Oliveira Souza", 1997, "2001005", "Cristina Oliveira", "BA", 0, 1),
    ("Gabriela Silva Nascimento", 2000, "2001006", "Patricia Silva", "PR", 1, None),
    ("Henrique Ferreira Rocha", 1999, "2001007", "Sandra Ferreira", "RS", 2, None),
    ("Isabela Costa Mendes", 2001, "2001008", "Renata Costa", "SC", 3, None),
    ("João Pedro Lima Barbosa", 1998, "2001009", "Leticia Lima", "GO", 0, None),
    ("Karina Alves Ribeiro", 2000, "2001010", "Vera Alves", "PE", 1, 2),
    ("Leonardo Santos Cardoso", 1999, "2001011", "Helena Santos", "CE", 2, None),
    ("Mariana Oliveira Dias", 2001, "2001012", "Tereza Oliveira", "DF", 3, None),
    ("Nathan Pereira Gomes", 1997, "2001013", "Claudia Pereira", "SP", 0, None),
    ("Otávio Rodrigues Castro", 2000, "2001014", "Eliane Rodrigues", "MG", 1, None),
    ("Paula Martins Fernandes", 1999, "2001015", "Gisele Martins", "RJ", 2, 3),
    ("Rafael Costa Nunes", 1998, "2001016", "Ivana Costa", "BA", 3, None),
    ("Sara Ferreira Pinto", 2001, "2001017", "Juliana Ferreira", "PR", 0, None),
    ("Thiago Almeida Correia", 1999, "2001018", "Kátia Almeida", "RS", 1, None),
    ("Vanessa Silva Moreira", 2000, "2001019", "Luciana Silva", "SC", 2, None),
    ("William Lima Barbosa", 1997, "2001020", "Mônica Lima", "GO", 3, 0),
    ("Ana Clara Santos Ribeiro", 2001, "2001021", "Nadia Santos", "PE", 0, None),
    ("Carlos Eduardo Costa Dias", 1998, "2001022", "Olga Costa", "CE", 1, None),
    ("Daniela Oliveira Gomes", 2000, "2001023", "Paula Oliveira", "DF", 2, None),
    ("Erick Pereira Castro", 1999, "2001024", "Quenia Pereira", "SP", 3, None),
    ("Fernanda Rodrigues Nunes", 1997, "2001025", "Rita Rodrigues", "MG", 0, 2),
    ("Gustavo Martins Pinto", 2001, "2001026", "Simone Martins", "RJ", 1, None),
    ("Helena Costa Correia", 1998, "2001027", "Tânia Costa", "BA", 2, None),
    ("Igor Ferreira Moreira", 2000, "2001028", "Úrsula Ferreira", "PR", 3, None),
    ("Julia Almeida Barbosa", 1999, "2001029", "Valeria Almeida", "RS", 0, None),
    ("Kevin Silva Ribeiro", 1997, "2001030", "Wanessa Silva", "SC", 1, 3),
    ("Larissa Lima Dias", 2001, "2001031", "Ximena Lima", "GO", 2, None),
    ("Marcos Santos Gomes", 1998, "2001032", "Yara Santos", "PE", 3, None),
    ("Natalia Costa Castro", 2000, "2001033", "Zilda Costa", "CE", 0, None),
    ("Oscar Pereira Nunes", 1999, "2001034", "Alice Pereira", "DF", 1, None),
    ("Priscila Rodrigues Pinto", 1997, "2001035", "Beatriz Rodrigues", "SP", 2, None),
    ("Quentin Martins Correia", 2001, "2001036", "Cecilia Martins", "MG", 3, 1),
    ("Renata Oliveira Moreira", 1998, "2001037", "Diana Oliveira", "RJ", 0, None),
    ("Samuel Ferreira Barbosa", 2000, "2001038", "Elena Ferreira", "BA", 1, None),
    ("Tatiana Almeida Ribeiro", 1999, "2001039", "Flavia Almeida", "PR", 2, None),
    ("Ubirajara Silva Dias", 1997, "2001040", "Gloria Silva", "RS", 3, 0),
]


def _calc_dv_cpf(digs: str) -> int:
    """Calcula dígito verificador do CPF (módulo 11)."""
    peso_inicial = len(digs) + 1
    s = sum(int(d) * (peso_inicial - i) for i, d in enumerate(digs))
    r = s % 11
    return 0 if r < 2 else 11 - r


def gerar_cpf_valido(seed: int) -> str:
    """Gera um CPF válido para teste (11 dígitos com verificadores corretos)."""
    base = f"{seed:09d}"[:9]
    if len(set(base)) == 1:
        base = f"{(seed % 100000000):09d}"
    dv1 = _calc_dv_cpf(base)
    dv2 = _calc_dv_cpf(base + str(dv1))
    return base + str(dv1) + str(dv2)


def gerar_alunos_50() -> list:
    """Gera lista de dicts para os 50 novos alunos (4 cursos, alguns com 2 matrículas)."""
    turmas = ["2023.01", "2023.06", "2024.01", "2024.06", "2025.01"]
    turnos = ["manha", "tarde", "noite", "integral"]
    status_opcoes = ["ativo", "concluido", "evadido"]
    cidades = {"DF": "Brasília", "SP": "São Paulo", "MG": "Belo Horizonte", "RJ": "Rio de Janeiro",
               "BA": "Salvador", "PR": "Curitiba", "RS": "Porto Alegre", "SC": "Florianópolis",
               "GO": "Goiânia", "PE": "Recife", "CE": "Fortaleza"}
    alunos_list = []
    for i, (nome, ano_nasc, rg, nome_mae, uf, curso1_idx, curso2_idx) in enumerate(PESSOAS_50):
        cpf = gerar_cpf_valido(200000 + i)
        base = {
            "nome": nome,
            "data_nascimento": date(ano_nasc, (i % 12) + 1, min((i % 28) + 1, 28)),
            "rg": rg,
            "rg_expedidor": "SESP/DF" if i % 3 == 0 else None,
            "rg_data_expedicao": date(2015 + (i % 5), 1, 10) if i % 2 == 0 else None,
            "cpf": cpf,
            "nacionalidade": "Brasileira",
            "naturalidade": cidades.get(uf, "Brasília"),
            "uf": uf,
            "nome_mae": nome_mae,
            "nome_pai": f"Pai de {nome.split()[0]}" if i % 4 != 0 else None,
            "endereco": f"Rua {2000 + i}, nº {i * 10} - {cidades.get(uf, 'Brasília')}",
            "telefone": f"(61) 9{8000 + i:04d}-{i:04d}",
            "email": f"aluno{i}@email.com" if i % 3 != 0 else None,
        }
        for seq, curso_idx in enumerate([curso1_idx, curso2_idx]):
            if curso_idx is None:
                continue
            curso = CURSOS_NOVOS[curso_idx]
            turma = turmas[(i + curso_idx + seq * 2) % len(turmas)]
            turno = turnos[(i + curso_idx + seq) % len(turnos)]
            status = status_opcoes[(i + seq) % 3]
            ano_ing = 2022 + (i % 4) + seq
            ano_fmt = ano_ing + 2 if status == "concluido" else None
            alunos_list.append({
                **base,
                "curso": curso,
                "turma": turma,
                "turno": turno,
                "ano_ingresso": ano_ing,
                "ano_formatura": ano_fmt,
                "status": status,
            })
    return alunos_list


def main():
    app = create_app()
    with app.app_context():
        # Cria usuário admin se não existir
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(username='admin', password_hash=generate_password_hash('admin'))
            db.session.add(admin)
            db.session.commit()
            print("Usuário admin criado (login: admin, senha: admin)")

        # Limpa dados existentes (opcional - comente se quiser manter)
        print("Limpando dados existentes...")
        Registro.query.delete()
        Documento.query.delete()
        Aluno.query.delete()
        db.session.commit()

        # === ALUNOS COM CADASTRO COMPLETO ===
        alunos_completos = [
            {
                "nome": "Maria Alves Silva",
                "data_nascimento": date(2000, 1, 15),
                "rg": "1234567",
                "rg_expedidor": "SESP/DF",
                "rg_data_expedicao": date(2015, 3, 10),
                "cpf": gerar_cpf_valido(100001),
                "nacionalidade": "Brasileira",
                "naturalidade": "Brasília",
                "uf": "DF",
                "nome_mae": "Ana Maria Alves",
                "nome_pai": "João da Silva",
                "endereco": "SQN 210 Bloco A, Brasília - DF",
                "telefone": "(61) 99999-1001",
                "email": "maria.silva@email.com",
                "curso": "Técnico em Administração",
                "turma": "2022.11.14",
                "turno": "manha",
                "ano_ingresso": 2022,
                "ano_formatura": 2024,
                "status": "concluido",
            },
            {
                "nome": "Pedro Henrique Santos",
                "data_nascimento": date(1999, 5, 22),
                "rg": "7654321",
                "rg_expedidor": "PC/GO",
                "rg_data_expedicao": date(2014, 8, 20),
                "cpf": gerar_cpf_valido(100002),
                "nacionalidade": "Brasileira",
                "naturalidade": "Goiânia",
                "uf": "GO",
                "nome_mae": "Carla Santos",
                "nome_pai": "Roberto Santos",
                "endereco": "Rua 15, 100 - Goiânia - GO",
                "telefone": "(62) 98888-2002",
                "email": "pedro.santos@email.com",
                "curso": "Técnico em Informática",
                "turma": "2023.01.05",
                "turno": "tarde",
                "ano_ingresso": 2023,
                "ano_formatura": 2025,
                "status": "ativo",
            },
            {
                "nome": "Fernanda Costa Oliveira",
                "data_nascimento": date(2001, 11, 8),
                "rg": "9876543",
                "rg_expedidor": "SSP/SP",
                "rg_data_expedicao": date(2018, 1, 5),
                "cpf": gerar_cpf_valido(100003),
                "nacionalidade": "Brasileira",
                "naturalidade": "São Paulo",
                "uf": "SP",
                "nome_mae": "Lucia Costa",
                "nome_pai": "Marcos Oliveira",
                "endereco": "Av. Paulista, 1000 - São Paulo - SP",
                "telefone": "(11) 97777-3003",
                "email": "fernanda.oliveira@email.com",
                "curso": "Técnico em Enfermagem",
                "turma": "2022.06.10",
                "turno": "noite",
                "ano_ingresso": 2022,
                "ano_formatura": 2024,
                "status": "concluido",
            },
        ]

        # === ALUNOS COM CADASTRO INCOMPLETO ===
        alunos_incompletos = [
            {
                "nome": "Lucas Ferreira",
                "data_nascimento": date(2002, 3, 30),
                "rg": "1112223",
                "rg_expedidor": None,
                "rg_data_expedicao": None,
                "cpf": gerar_cpf_valido(100004),
                "nacionalidade": None,
                "naturalidade": None,
                "uf": None,
                "nome_mae": "Rosa Ferreira",
                "nome_pai": None,
                "endereco": "Rua das Flores, 50",
                "telefone": "(61) 3333-4444",
                "email": None,
                "curso": "Técnico em Administração",
                "turma": "2024.01.20",
                "turno": "integral",
                "ano_ingresso": 2024,
                "ano_formatura": None,
                "status": "ativo",
            },
            {
                "nome": "Amanda Souza",
                "data_nascimento": date(2000, 7, 12),
                "rg": "4445556",
                "rg_expedidor": None,
                "rg_data_expedicao": None,
                "cpf": gerar_cpf_valido(100005),
                "nacionalidade": "Brasileira",
                "naturalidade": None,
                "uf": None,
                "nome_mae": "Patricia Souza",
                "nome_pai": None,
                "endereco": "Quadra 305 Norte",
                "telefone": "(63) 99999-5555",
                "email": None,
                "curso": "Técnico em Informática",
                "turma": "2023.07.15",
                "turno": "tarde",
                "ano_ingresso": 2023,
                "ano_formatura": None,
                "status": "ativo",
            },
            {
                "nome": "Rafael Mendes",
                "data_nascimento": date(1998, 12, 1),
                "rg": "7778889",
                "rg_expedidor": "SESP/DF",
                "rg_data_expedicao": None,
                "cpf": gerar_cpf_valido(100006),
                "nacionalidade": None,
                "naturalidade": "Brasília",
                "uf": "DF",
                "nome_mae": "Silvia Mendes",
                "nome_pai": "Antonio Mendes",
                "endereco": "SCS Quadra 1",
                "telefone": "(61) 99666-6666",
                "email": "rafael.m@email.com",
                "curso": "Técnico em Administração",
                "turma": "2021.02.01",
                "turno": "noite",
                "ano_ingresso": 2021,
                "ano_formatura": 2023,
                "status": "evadido",
            },
        ]

        print("Criando alunos...")
        todos_alunos = []
        for dados in alunos_completos + alunos_incompletos:
            aluno = Aluno(**dados)
            db.session.add(aluno)
            db.session.flush()
            todos_alunos.append(aluno)

        alunos_50 = gerar_alunos_50()
        for dados in alunos_50:
            aluno = Aluno(**dados)
            db.session.add(aluno)
            db.session.flush()
            todos_alunos.append(aluno)

        db.session.commit()
        print(f"  -> {len(todos_alunos)} alunos criados ({len(alunos_50)} nos 4 novos cursos)")

        # === DOCUMENTOS ===
        # Maria: todos os 7 docs + diploma (completo para registro)
        # Pedro: 5 docs (incompleto)
        # Fernanda: todos os 7 docs (completo, sem registro ainda)
        # Lucas: 2 docs (bem incompleto)
        # Amanda: nenhum documento
        # Rafael: 4 docs (parcial)

        docs_config = [
            (0, True, True, True, True, True, True, True, True),   # Maria - completo + diploma
            (1, True, True, True, True, True, False, False, False),  # Pedro - 5 docs
            (2, True, True, True, True, True, True, True, False),   # Fernanda - 7 docs
            (3, True, False, False, False, False, False, False, False),  # Lucas - 1 doc
            (4, False, False, False, False, False, False, False, False),  # Amanda - nenhum
            (5, True, True, True, True, False, False, False, False),   # Rafael - 4 docs
        ]

        print("Criando documentos...")
        for idx, (aluno_idx, certidao, rg, cpf, endereco, foto, historico, certificado, diploma) in enumerate(docs_config):
            aluno = todos_alunos[aluno_idx]
            doc = Documento(
                aluno_id=aluno.id,
                certidao=certidao,
                rg=rg,
                cpf=cpf,
                endereco=endereco,
                foto=foto,
                historico=historico,
                certificado=certificado,
                diploma=diploma,
            )
            db.session.add(doc)

        # Documentos para os 50 novos alunos (níveis variados de completude)
        for i in range(6, len(todos_alunos)):
            aluno = todos_alunos[i]
            n = i % 8
            cert = n >= 1
            rg_doc = n >= 2
            cpf_doc = n >= 3
            end = n >= 4
            fot = n >= 5
            hist = n >= 6
            certif = n >= 7
            doc = Documento(
                aluno_id=aluno.id,
                certidao=cert,
                rg=rg_doc,
                cpf=cpf_doc,
                endereco=end,
                foto=fot,
                historico=hist,
                certificado=certif,
                diploma=False,
            )
            db.session.add(doc)
        db.session.commit()
        print(f"  -> {len(docs_config) + len(todos_alunos) - 6} registros de documentos criados")

        # === REGISTROS (diploma) ===
        # Maria: tem registro completo
        # Fernanda: poderia ter (7 docs) - adicionamos um
        # Pedro, Lucas, Amanda, Rafael: não têm os 7 docs obrigatórios

        print("Criando registros de diploma...")
        registros_config = [
            (0, date(2024, 11, 28), "03", "210", date(2025, 8, 27), "1203/65E3E883", "Conclusão regular"),
            (2, date(2024, 6, 15), "03", "211", date(2025, 1, 10), "1204/65E3E884", None),
        ]

        for aluno_idx, data_mat, livro, folha, data_diploma, num_reg, obs in registros_config:
            aluno = todos_alunos[aluno_idx]
            reg = Registro(
                aluno_id=aluno.id,
                data_matricula=data_mat,
                livro_registro=livro,
                folha_registro=folha,
                data_emissao_diploma=data_diploma,
                numero_registro_diploma=num_reg,
                observacoes=obs,
            )
            db.session.add(reg)

        db.session.commit()
        print(f"  -> {len(registros_config)} registros de diploma criados")

        # Atualiza diploma=True no documento da Maria e Fernanda (já tem registro)
        for aluno_idx in [0, 2]:
            doc = Documento.query.filter_by(aluno_id=todos_alunos[aluno_idx].id).first()
            if doc:
                doc.diploma = True
        db.session.commit()

        print("\nConcluído! Resumo:")
        print(f"  - Alunos: {Aluno.query.count()} (6 originais + 50 nos 4 novos cursos, 10 com 2 matrículas)")
        print(f"  - Documentos: {Documento.query.count()}")
        print(f"  - Registros de diploma: {Registro.query.count()}")


if __name__ == "__main__":
    main()
