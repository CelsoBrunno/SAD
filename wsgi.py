# -*- coding: utf-8 -*-
"""
Arquivo WSGI para deploy (PythonAnywhere, etc.).
Funciona automaticamente quando o projeto está na estrutura padrão.

Para PythonAnywhere:
  1. Configure Source code: /home/SEU_USERNAME/sad
  2. Configure WSGI: /home/SEU_USERNAME/sad/wsgi.py
  3. Defina FLASK_ENV=production nas variáveis de ambiente
"""
import sys
import os

# Caminho do diretório app (ajuste manualmente se necessário)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
APP_DIR = os.path.join(BASE_DIR, 'app')
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

os.chdir(APP_DIR)
os.environ.setdefault('FLASK_ENV', 'production')

from app import app as application
