# Sistema de Controle Documental (SAD) - SENAC

Sistema web para cadastro de alunos, controle de documentos e registro/acompanhamento.

## Requisitos

- Python 3.10+
- MySQL 8.0+

## Instalação

1. **Criar ambiente virtual e instalar dependências:**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate   # Windows
   pip install -r requirements.txt
   ```

2. **Configurar MySQL:**
   - Crie o banco de dados: `CREATE DATABASE sad_senac CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`
   - Opcional: execute `database/schema.sql` para criar as tabelas manualmente (o Flask cria automaticamente na primeira execução)

   **Nota:** O sistema usa MySQL. Se existir `instance/sad.db` (SQLite), é um resquício antigo e pode ser removido.

3. **Configurar variáveis de ambiente:**
   ```bash
   copy .env.example .env
   ```
   Edite `.env` com suas credenciais MySQL (usuário, senha, host, porta).

4. **Executar a aplicação:**
   ```bash
   cd app
   python app.py
   ```
   Ou, a partir da raiz do projeto:
   ```bash
   python -m flask --app app.app run
   ```

Acesse: http://127.0.0.1:5000

## Estrutura

```
├── app/
│   ├── app.py          # Rotas e APIs
│   ├── config.py       # Configuração
│   ├── models.py       # Modelos SQLAlchemy
│   ├── extensions.py   # Flask-SQLAlchemy
│   ├── static/         # CSS, JS, imagens
│   └── templates/      # HTML (Jinja2)
├── database/
│   └── schema.sql      # Schema de referência
├── requirements.txt
└── .env.example
```

## Funcionalidades

- **Cadastro de Alunos:** CRUD completo com dados pessoais, responsáveis, contato e acadêmicos
- **Documentos:** Checklist de documentos por aluno (certidão, RG, CPF, etc.)
- **Registro:** Acompanhamento de matrícula, livro/folha de registro, diploma
- **Relatórios:** Resumo por status e por curso/turma
