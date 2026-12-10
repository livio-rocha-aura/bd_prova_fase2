import csv
import io
import json
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

BASE = Path(__file__).resolve().parent
DB = BASE / 'dados.sqlite3'
FONTES = {
    'produtos': ['id', 'nome', 'categoria_id', 'preco', 'estoque', 'criado_em'],
    'categorias': ['id', 'nome'],
    'vw_estoque': ['id', 'produto', 'categoria', 'preco', 'estoque', 'valor_estoque', 'criado_em'],
    'historico_produtos': ['id', 'produto_id', 'operacao', 'nome', 'registrado_em'],
}

def conectar():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys = ON')
    return con

def iniciar():
    with conectar() as con:
        con.executescript((BASE / 'schema.sql').read_text(encoding='utf-8'))
        # Dados de exemplo apenas na primeira criação do banco.
        if not con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='inicializacao'").fetchone():
            con.execute('CREATE TABLE inicializacao (id INTEGER PRIMARY KEY)')
            con.executemany('INSERT INTO categorias (nome) VALUES (?)', [('Bebidas',), ('Alimentos',), ('Limpeza',)])
            con.executemany('INSERT INTO produtos (nome, categoria_id, preco, estoque) VALUES (?, ?, ?, ?)', [
                ('Café', 2, 18.90, 25), ('Água mineral', 1, 3.50, 40), ('Detergente', 3, 4.75, 15)])
            con.execute('INSERT INTO inicializacao VALUES (1)')

def relatorio(params):
    fonte = params.get('fonte', [''])[0]
    campos = params.get('campo', [])
    busca = params.get('busca', [''])[0].strip()
    if fonte not in FONTES or not campos or len(campos) != len(set(campos)) or any(c not in FONTES[fonte] for c in campos):
        raise ValueError('Selecione uma fonte e ao menos um campo válido.')
    # Identificadores são limitados à lista fixa; texto de busca é parametrizado.
    sql = 'SELECT ' + ', '.join('"' + c + '"' for c in campos) + ' FROM "' + fonte + '"'
    valores = []
    if busca:
        sql += ' WHERE ' + ' OR '.join('CAST("' + c + '" AS TEXT) LIKE ?' for c in campos)
        valores = ['%' + busca + '%'] * len(campos)
    sql += ' ORDER BY id DESC LIMIT 1000'
    with conectar() as con:
        linhas = [list(r) for r in con.execute(sql, valores)]
    return campos, linhas

class Handler(BaseHTTPRequestHandler):
    def enviar(self, status, corpo, tipo='application/json; charset=utf-8', extra=None):
        if isinstance(corpo, (dict, list)):
            corpo = json.dumps(corpo, ensure_ascii=False).encode('utf-8')
        elif isinstance(corpo, str):
            corpo = corpo.encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', tipo)
        self.send_header('Content-Length', str(len(corpo)))
        if extra:
            for k, v in extra.items(): self.send_header(k, v)
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        rota = urlparse(self.path)
        try:
            if rota.path in ('/', '/app.js', '/style.css'):
                arquivo = BASE / ('static/index.html' if rota.path == '/' else 'static/' + rota.path[1:])
                tipo = {'/': 'text/html', '/app.js': 'text/javascript', '/style.css': 'text/css'}[rota.path]
                return self.enviar(200, arquivo.read_bytes(), tipo + '; charset=utf-8')
            if rota.path == '/api/fontes': return self.enviar(200, FONTES)
            if rota.path == '/api/produtos':
                with conectar() as con: linhas = [dict(r) for r in con.execute('SELECT * FROM vw_estoque ORDER BY id DESC')]
                return self.enviar(200, linhas)
            if rota.path == '/api/categorias':
                with conectar() as con: linhas = [dict(r) for r in con.execute('SELECT * FROM categorias ORDER BY nome')]
                return self.enviar(200, linhas)
            if rota.path in ('/api/relatorio', '/api/exportar'):
                campos, linhas = relatorio(parse_qs(rota.query))
                if rota.path.endswith('exportar'):
                    saida = io.StringIO(newline='')
                    escritor = csv.writer(saida, delimiter=';')
                    escritor.writerow(campos)
                    # Evita interpretação de texto como fórmula em planilhas.
                    for linha in linhas:
                        escritor.writerow(["'" + str(v) if isinstance(v, str) and v.lstrip().startswith(('=', '+', '-', '@')) else v for v in linha])
                    return self.enviar(200, '\ufeff' + saida.getvalue(), 'text/csv; charset=utf-8', {'Content-Disposition': 'attachment; filename="relatorio.csv"'})
                return self.enviar(200, {'campos': campos, 'linhas': linhas})
            self.enviar(404, {'erro': 'Rota não encontrada.'})
        except (ValueError, sqlite3.Error) as e: self.enviar(400, {'erro': str(e)})

    def alterar(self, metodo):
        try:
            dados = json.loads(self.rfile.read(int(self.headers.get('Content-Length', '0'))) or b'{}')
            identificador = int(dados.get('id', 0))
            with conectar() as con:
                if metodo == 'DELETE':
                    cursor = con.execute('DELETE FROM produtos WHERE id = ?', (identificador,))
                else:
                    nome = str(dados.get('nome', '')).strip()
                    if not nome: raise ValueError('Informe o nome do produto.')
                    categoria = int(dados['categoria_id'])
                    preco = float(dados['preco'])
                    estoque = int(dados['estoque'])
                    if not (0 <= preco < 1000000000 and 0 <= estoque < 1000000000): raise ValueError('Preço ou estoque inválido.')
                    if metodo == 'POST':
                        cursor = con.execute('INSERT INTO produtos (nome, categoria_id, preco, estoque) VALUES (?, ?, ?, ?)', (nome, categoria, preco, estoque))
                    else:
                        cursor = con.execute('UPDATE produtos SET nome = ?, categoria_id = ?, preco = ?, estoque = ? WHERE id = ?', (nome, categoria, preco, estoque, identificador))
                if cursor.rowcount == 0: raise ValueError('Produto não encontrado.')
            self.enviar(200, {'ok': True})
        except (ValueError, KeyError, TypeError, sqlite3.Error, json.JSONDecodeError) as e: self.enviar(400, {'erro': str(e)})

    def do_POST(self):
        if self.path == '/api/produtos': return self.alterar('POST')
        self.enviar(404, {'erro': 'Rota não encontrada.'})
    def do_PUT(self):
        if self.path == '/api/produtos': return self.alterar('PUT')
        self.enviar(404, {'erro': 'Rota não encontrada.'})
    def do_DELETE(self):
        if self.path == '/api/produtos': return self.alterar('DELETE')
        self.enviar(404, {'erro': 'Rota não encontrada.'})

if __name__ == '__main__':
    iniciar()
    print('Acesse http://localhost:8000 (Ctrl+C para encerrar)', flush=True)
    ThreadingHTTPServer(('127.0.0.1', 8000), Handler).serve_forever()
