-- Tabela de clientes
CREATE TABLE IF NOT EXISTS cliente (
    id SERIAL PRIMARY KEY,
    nome TEXT NOT NULL,
    email TEXT UNIQUE,
    telefone TEXT
);

-- Tabela de produtos
CREATE TABLE IF NOT EXISTS produto (
    id SERIAL PRIMARY KEY,
    nome TEXT NOT NULL,
    preco NUMERIC(10,2) NOT NULL
);

-- Tabela de estoque
CREATE TABLE IF NOT EXISTS estoque (
    id SERIAL PRIMARY KEY,
    produto_id INT NOT NULL REFERENCES produto(id) ON DELETE CASCADE,
    quantidade INT NOT NULL DEFAULT 0,
    data_movimentacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de vendas
CREATE TABLE IF NOT EXISTS venda (
    id SERIAL PRIMARY KEY,
    produto_id INT NOT NULL REFERENCES produto(id) ON DELETE CASCADE,
    cliente_id INT NOT NULL REFERENCES cliente(id) ON DELETE CASCADE,
    quantidade INT NOT NULL,
    total NUMERIC(10,2) NOT NULL,
    data_venda TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE OR REPLACE VIEW vw_estoque_atual AS
SELECT 
    p.id AS produto_id,
    p.nome AS produto,
    p.preco AS preco,
    COALESCE(SUM(e.quantidade), 0) AS total_estoque
FROM produto p
LEFT JOIN estoque e ON e.produto_id = p.id
GROUP BY p.id, p.nome, p.preco
ORDER BY p.nome;

-- ========================================
-- Trigger para registrar saída de estoque após venda
-- ========================================

-- Função que será chamada pela trigger
CREATE OR REPLACE FUNCTION registrar_saida_estoque() RETURNS TRIGGER AS $$
BEGIN
    -- Insere uma movimentação de estoque com quantidade negativa
    INSERT INTO estoque (produto_id, quantidade, data_movimentacao)
    VALUES (NEW.produto_id, -NEW.quantidade, NEW.data_venda);

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger que chama a função após inserção de venda
CREATE TRIGGER tg_saida_estoque
AFTER INSERT ON venda
FOR EACH ROW
EXECUTE FUNCTION registrar_saida_estoque();
