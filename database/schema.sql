-- Schema do banco de dados - Sistema de Controle Documental SENAC
-- Execute este script no MySQL após criar o banco

CREATE DATABASE IF NOT EXISTS sad_senac
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE sad_senac;

-- Tabela de Alunos
CREATE TABLE IF NOT EXISTS aluno (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(255) NOT NULL,
    data_nascimento DATE NOT NULL,
    rg VARCHAR(20) NOT NULL,
    rg_expedidor VARCHAR(100),
    rg_data_expedicao DATE,
    cpf VARCHAR(14) NOT NULL UNIQUE,
    nacionalidade VARCHAR(100),
    naturalidade VARCHAR(100),
    uf VARCHAR(2),
    nome_mae VARCHAR(255) NOT NULL,
    nome_pai VARCHAR(255),
    endereco VARCHAR(500) NOT NULL,
    telefone VARCHAR(20) NOT NULL,
    email VARCHAR(255),
    curso VARCHAR(255) NOT NULL,
    turma VARCHAR(100) NOT NULL,
    turno ENUM('manha', 'tarde', 'noite', 'integral') NOT NULL,
    ano_ingresso INT NOT NULL,
    ano_formatura INT,
    status ENUM('ativo', 'concluido', 'evadido') NOT NULL DEFAULT 'ativo',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_cpf (cpf),
    INDEX idx_status (status),
    INDEX idx_curso (curso),
    INDEX idx_turma (turma),
    INDEX idx_nome (nome)
);

-- Tabela de Documentos (checklist por aluno)
CREATE TABLE IF NOT EXISTS documento (
    id INT AUTO_INCREMENT PRIMARY KEY,
    aluno_id INT NOT NULL,
    certidao TINYINT(1) DEFAULT 0,
    rg TINYINT(1) DEFAULT 0,
    cpf TINYINT(1) DEFAULT 0,
    endereco TINYINT(1) DEFAULT 0,
    foto TINYINT(1) DEFAULT 0,
    historico TINYINT(1) DEFAULT 0,
    certificado TINYINT(1) DEFAULT 0,
    diploma TINYINT(1) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (aluno_id) REFERENCES aluno(id) ON DELETE CASCADE,
    UNIQUE KEY uk_aluno_doc (aluno_id)
);

-- Tabela de Registro e Acompanhamento (diploma, livro, etc.)
CREATE TABLE IF NOT EXISTS registro (
    id INT AUTO_INCREMENT PRIMARY KEY,
    aluno_id INT NOT NULL,
    data_matricula DATE NOT NULL,
    livro_registro VARCHAR(100),
    folha_registro VARCHAR(50),
    data_emissao_diploma DATE,
    numero_registro_diploma VARCHAR(100),
    observacoes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (aluno_id) REFERENCES aluno(id) ON DELETE CASCADE,
    INDEX idx_aluno (aluno_id)
);
