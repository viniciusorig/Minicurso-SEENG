import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv
import psycopg

load_dotenv()

# Configuração do banco
DB_HOST = os.getenv('DB_HOST')
DB_PORT = os.getenv('DB_PORT')
DB_NAME = os.getenv('DB_NAME')
DB_USER = os.getenv('DB_USER')
DB_PASSWORD = os.getenv('DB_PASSWORD')

app = Flask(__name__)

# Função para criar conexão com PostgreSQL
def get_connection():
    return psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )

# =========================================
# Endpoints
# =========================================

# ----------------------
# Cliente
# ----------------------
@app.route('/cliente', methods=['POST'])
def adicionar_cliente():
    data = request.json
    nome = data.get('nome')
    email = data.get('email')
    telefone = data.get('telefone')
    if not nome:
        return jsonify({'error': 'Nome do cliente é obrigatório'}), 400

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO cliente (nome, email, telefone) VALUES (%s, %s, %s) RETURNING id, nome, email, telefone;",
                (nome, email, telefone)
            )
            cliente = cur.fetchone()
    return jsonify({'message': 'Cliente adicionado', 'cliente': {'id': cliente[0], 'nome': cliente[1], 'email': cliente[2], 'telefone': cliente[3]}}), 201

# ----------------------
# Produto
# ----------------------
@app.route('/produto', methods=['POST'])
def adicionar_produto():
    data = request.json
    nome = data.get('nome')
    preco = data.get('preco')
    if not nome or preco is None:
        return jsonify({'error': 'Nome e preço são obrigatórios'}), 400

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO produto (nome, preco) VALUES (%s, %s) RETURNING id, nome, preco;",
                (nome, preco)
            )
            produto = cur.fetchone()
    return jsonify({'message': 'Produto adicionado', 'produto': {'id': produto[0], 'nome': produto[1], 'preco': float(produto[2])}}), 201

# ----------------------
# Estoque
# ----------------------
@app.route('/estoque', methods=['POST'])
def movimentar_estoque():
    """
    Adiciona ou remove quantidade do estoque
    Para entrada de estoque, quantidade positiva
    Para saída manual, quantidade negativa
    """
    data = request.json
    produto_id = data.get('produto_id')
    quantidade = data.get('quantidade', 0)
    if not produto_id:
        return jsonify({'error': 'produto_id é obrigatório'}), 400

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM produto WHERE id=%s;", (produto_id,))
            if not cur.fetchone():
                return jsonify({'error': 'Produto não encontrado'}), 404

            cur.execute(
                "INSERT INTO estoque (produto_id, quantidade) VALUES (%s, %s) RETURNING id, produto_id, quantidade, data_movimentacao;",
                (produto_id, quantidade)
            )
            movimento = cur.fetchone()
    return jsonify({
        'message': 'Movimentação de estoque registrada',
        'movimento': {
            'id': movimento[0],
            'produto_id': movimento[1],
            'quantidade': movimento[2],
            'data_movimentacao': str(movimento[3])
        }
    }), 201

# ----------------------
# Consultar estoque atual
# ----------------------
@app.route('/estoque/atual', methods=['GET'])
def consultar_estoque_atual():
    """
    Retorna o estoque atual de cada produto usando a view vw_estoque_atual
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT produto_id, produto, preco, total_estoque FROM vw_estoque_atual ORDER BY produto;")
            resultados = cur.fetchall()
    estoque = [
        {'produto_id': r[0], 'produto': r[1], 'preco': float(r[2]), 'total_estoque': r[3]}
        for r in resultados
    ]
    return jsonify(estoque)

# ----------------------
# Venda
# ----------------------
@app.route('/venda', methods=['POST'])
def realizar_venda():
    data = request.json
    produto_id = data.get('produto_id')
    cliente_id = data.get('cliente_id')
    quantidade = data.get('quantidade', 0)
    if not produto_id or not cliente_id:
        return jsonify({'error': 'produto_id e cliente_id são obrigatórios'}), 400

    with get_connection() as conn:
        with conn.cursor() as cur:
            # Verifica produto
            cur.execute("SELECT nome, preco FROM produto WHERE id=%s;", (produto_id,))
            produto = cur.fetchone()
            if not produto:
                return jsonify({'error': 'Produto não encontrado'}), 404

            # Verifica cliente
            cur.execute("SELECT id FROM cliente WHERE id=%s;", (cliente_id,))
            if not cur.fetchone():
                return jsonify({'error': 'Cliente não encontrado'}), 404

            # Calcula estoque atual
            cur.execute("SELECT COALESCE(SUM(quantidade),0) FROM estoque WHERE produto_id=%s;", (produto_id,))
            estoque_atual = cur.fetchone()[0]
            if estoque_atual < quantidade:
                return jsonify({'error': 'Estoque insuficiente'}), 400

            # Registra venda
            total = float(produto[1]) * quantidade
            cur.execute(
                "INSERT INTO venda (produto_id, cliente_id, quantidade, total) VALUES (%s, %s, %s, %s) RETURNING id, produto_id, cliente_id, quantidade, total, data_venda;",
                (produto_id, cliente_id, quantidade, total)
            )
            venda = cur.fetchone()

            # Atualiza estoque como saída
            cur.execute("INSERT INTO estoque (produto_id, quantidade) VALUES (%s, %s);", (produto_id, -quantidade))

    return jsonify({
        'message': 'Venda realizada',
        'venda': {
            'id': venda[0],
            'produto_id': venda[1],
            'cliente_id': venda[2],
            'quantidade': venda[3],
            'total': float(venda[4]),
            'data_venda': str(venda[5])
        }
    }), 201

# ----------------------
# Consultar caixa
# ----------------------
@app.route('/caixa', methods=['GET'])
def consultar_caixa():
    """
    Retorna o total de vendas registradas
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COALESCE(SUM(total),0) FROM venda;")
            total_caixa = cur.fetchone()[0]
    return jsonify({'total_caixa': float(total_caixa)})

# =========================================
# Run
# =========================================
if __name__ == '__main__':
    app.run(debug=True)
