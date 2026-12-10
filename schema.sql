PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS categorias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    categoria_id INTEGER NOT NULL REFERENCES categorias(id),
    preco REAL NOT NULL CHECK (preco >= 0),
    estoque INTEGER NOT NULL CHECK (estoque >= 0),
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS historico_produtos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produto_id INTEGER NOT NULL,
    operacao TEXT NOT NULL,
    nome TEXT NOT NULL,
    registrado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- View: reúne dados de duas tabelas e calcula o valor do estoque.
CREATE VIEW IF NOT EXISTS vw_estoque AS
SELECT p.id, p.nome AS produto, c.nome AS categoria, p.preco,
       p.estoque, ROUND(p.preco * p.estoque, 2) AS valor_estoque, p.criado_em
FROM produtos AS p JOIN categorias AS c ON c.id = p.categoria_id;

-- Triggers: registram automaticamente o histórico do CRUD de produtos.
CREATE TRIGGER IF NOT EXISTS produtos_inserir AFTER INSERT ON produtos
BEGIN
    INSERT INTO historico_produtos (produto_id, operacao, nome) VALUES (NEW.id, 'INSERT', NEW.nome);
END;
CREATE TRIGGER IF NOT EXISTS produtos_atualizar AFTER UPDATE ON produtos
BEGIN
    INSERT INTO historico_produtos (produto_id, operacao, nome) VALUES (NEW.id, 'UPDATE', NEW.nome);
END;
CREATE TRIGGER IF NOT EXISTS produtos_excluir AFTER DELETE ON produtos
BEGIN
    INSERT INTO historico_produtos (produto_id, operacao, nome) VALUES (OLD.id, 'DELETE', OLD.nome);
END;
