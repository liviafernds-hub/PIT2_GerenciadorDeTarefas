# Arquivo: app.py (VERSAO 2.0 - SOLUCAO FINAL DE AMBIENTE E CODIFICACAO)

import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash

# Configuração
app = Flask(__name__)
app.config['SECRET_KEY'] = 'uma_chave_secreta_muito_segura' # Chave para o flash

# --- MODELO (Interação com o Banco de Dados) ---

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# O SCHEMA SQL foi EMBUTIDO aqui para evitar o erro de codificacao do arquivo schema.sql
def init_db():
    conn = get_db_connection()
    # SQL EMBUITDO (Versao 2.0 sem acentos)
    conn.executescript("""
        CREATE TABLE tarefas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descricao TEXT,
            prioridade TEXT NOT NULL DEFAULT 'Media', 
            data_prazo DATE, 
            status TEXT NOT NULL DEFAULT 'Pendente',
            criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        INSERT INTO tarefas (titulo, descricao, prioridade, data_prazo, status) VALUES
        ('Revisar Documentacao PIT-I', 'Foco na Situacao 1 e nos feedbacks.', 'Alta', '2025-11-15', 'Concluido'),
        ('Codificar Modulo MVC', 'Continuar a implementacao em Flask.', 'Alta', '2025-11-01', 'Em Andamento'),
        ('Criar Roteiro de Video', 'Seguir o roteiro detalhado do tutor.','Media', '2025-11-10', 'Pendente');
    """)
    conn.close()

# Garante que o banco de dados é criado na primeira execução
try:
    with open('database.db', 'r'):
        pass
except FileNotFoundError:
    print("Banco de dados 'database.db' nao encontrado. Criando e populando...")
    init_db()

def get_tarefa(tarefa_id):
    conn = get_db_connection()
    tarefa = conn.execute('SELECT * FROM tarefas WHERE id = ?', (tarefa_id,)).fetchone()
    conn.close()
    return tarefa

def get_all_tarefas():
    conn = get_db_connection()
    # Ordenacao por Prioridade (Alta, Media, Baixa) e depois por data de criacao
    tarefas = conn.execute("SELECT * FROM tarefas ORDER BY CASE prioridade WHEN 'Alta' THEN 1 WHEN 'Media' THEN 2 WHEN 'Baixa' THEN 3 END, criado_em DESC").fetchall()
    conn.close()
    return tarefas

def add_tarefa(titulo, descricao, prioridade, data_prazo):
    conn = get_db_connection()
    conn.execute('INSERT INTO tarefas (titulo, descricao, prioridade, data_prazo) VALUES (?, ?, ?, ?)',
                 (titulo, descricao, prioridade, data_prazo))
    conn.commit()
    conn.close()

def update_status(tarefa_id, novo_status):
    conn = get_db_connection()
    conn.execute('UPDATE tarefas SET status = ? WHERE id = ?', (novo_status, tarefa_id))
    conn.commit()
    conn.close()
    return True

def update_tarefa(tarefa_id, titulo, descricao, prioridade, data_prazo):
    conn = get_db_connection()
    conn.execute('UPDATE tarefas SET titulo = ?, descricao = ?, prioridade = ?, data_prazo = ? WHERE id = ?',
                 (titulo, descricao, prioridade, data_prazo, tarefa_id))
    conn.commit()
    conn.close() # <--- Linha que faltava
    return True # <--- Retorno que faltava

def delete_tarefa(tarefa_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM tarefas WHERE id = ?', (tarefa_id,))
    conn.commit()
    conn.close()
    return True

# --- CONTROLADOR (Rotas da Aplicacao) ---

@app.route('/')
def index():
    tarefas = get_all_tarefas()

    # Calculo dos Contadores
    pendentes = sum(1 for t in tarefas if t['status'] == 'Pendente')
    concluidas = sum(1 for t in tarefas if t['status'] == 'Concluido')
    em_andamento = sum(1 for t in tarefas if t['status'] == 'Em Andamento')

    return render_template('index.html',
                           tarefas=tarefas,
                           pendentes=pendentes,
                           concluidas=concluidas,
                           em_andamento=em_andamento)

@app.route('/adicionar', methods=('GET', 'POST'))
def adicionar():
    if request.method == 'POST':
        titulo = request.form['titulo']
        descricao = request.form['descricao']
        prioridade = request.form['prioridade']
        data_prazo = request.form['data_prazo']

        if titulo:
            add_tarefa(titulo, descricao, prioridade, data_prazo)
            flash('Tarefa "{}" criada com sucesso!'.format(titulo), 'success')
            return redirect(url_for('index'))
        else:
            flash('O titulo da tarefa e obrigatorio!', 'error')
            return render_template('adicionar.html'), 400

    return render_template('adicionar.html')

@app.route('/<int:id>/editar', methods=('GET', 'POST'))
def editar(id):
    tarefa = get_tarefa(id)

    if request.method == 'POST':
        titulo = request.form['titulo']
        descricao = request.form['descricao']
        prioridade = request.form['prioridade']
        data_prazo = request.form['data_prazo']

        if titulo:
            update_tarefa(id, titulo, descricao, prioridade, data_prazo)
            flash('Tarefa "{}" atualizada com sucesso!'.format(titulo), 'success')
            return redirect(url_for('index'))
        else:
            flash('O titulo da tarefa e obrigatorio!', 'error')
            return render_template('editar.html', tarefa=tarefa), 400

    return render_template('editar.html', tarefa=tarefa)

@app.route('/<int:id>/status', methods=('POST',))
def mudar_status(id):
    novo_status = request.form['status']
    if update_status(id, novo_status):
        flash('Status da tarefa atualizado para {}!'.format(novo_status), 'info')
    return redirect(url_for('index'))

@app.route('/<int:id>/deletar', methods=('POST',))
def deletar(id):
    tarefa = get_tarefa(id)
    if delete_tarefa(id):
        flash('Tarefa "{}" excluida com sucesso!'.format(tarefa['titulo']), 'warning')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
