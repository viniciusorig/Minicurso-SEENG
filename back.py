import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv
import psycopg2

load_dotenv()

DB_HOST = os.getenv('DB_HOST')
DB_PORT = os.getenv('DB_PORT')
DB_NAME = os.getenv('DB_NAME')
DB_USER = os.getenv('DB_USER')
DB_PASSWORD = os.getenv('DB_PASSWORD')

def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )

app = Flask(__name__)

@app.route('/cliente', methods=['POST'])
def adicionar_cliente():
    data = request.json
    nome = data.get('nome')
    email = data.get('email')
    telefone = data.get('telefone')
    cpf = data.get('cpf')
    if not nome or not cpf or not telefone or not email:
        return jsonify({'error': 'Dados do cliente invalidos'}), 400

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO clientes (nome, email, telefone, cpf) VALUES (%s, %s, %s, %s) RETURNING nome, email, telefone, cpf;",
                (nome, email, telefone, cpf)
            )
            cliente = cur.fetchone()
    return jsonify({'message': 'Cliente adicionado', 'cliente': {'nome': cliente[0], 'email': cliente[1], 'telefone': cliente[2], 'cpf': cliente[3]}}), 201

if __name__ == '__main__':
    app.run(debug=True)

