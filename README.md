# Controle de estoque — Banco de Dados II

**Integrante(s):** preencha seu nome e, se houver, o nome da dupla.

Aplicação simples de controle de estoque em Python e SQLite. Permite cadastrar, listar, alterar e excluir produtos; escolher uma tabela ou view e seus campos para consultar; pesquisar nos campos selecionados; e exportar o resultado em CSV, que pode ser aberto no Excel.

## Como executar

É necessário ter **Python 3** instalado. Não há bibliotecas externas.

1. Abra um terminal nesta pasta.
2. Execute `python3 app.py` (no Windows, tente `python app.py`).
3. Acesse <http://localhost:8000> no navegador.
4. Para encerrar, pressione Ctrl+C no terminal.

Na primeira execução, o programa cria `dados.sqlite3`, as tabelas, a view e as triggers com base no arquivo `schema.sql` e insere categorias e produtos de exemplo. O banco fica salvo entre execuções. Para reiniciar os dados, encerre o programa e apague `dados.sqlite3`; a próxima execução recriará o banco e os exemplos.

## O que apresentar

- **CRUD:** cadastre um produto, edite seus dados e exclua-o. A listagem usa a view `vw_estoque`.
- **View (obrigatória):** `vw_estoque` combina `produtos` e `categorias` com `JOIN` e calcula `valor_estoque` como preço vezes quantidade. Escolha-a como fonte do relatório para ver esses dados.
- **Triggers:** após uma inserção, atualização ou exclusão de produto, uma trigger grava a operação em `historico_produtos`. Escolha essa tabela no relatório para demonstrar o registro automático.
- **Outros conceitos:** chave estrangeira, restrições `NOT NULL`, `UNIQUE` e `CHECK`, consultas com `JOIN` e pesquisas com `LIKE`.
- **Relatório:** escolha uma das tabelas disponíveis ou a view, marque os campos, digite uma busca e clique em **Gerar relatório**. A busca também atualiza ao digitar. O botão CSV exporta os filtros e campos atualmente selecionados, até 1.000 linhas.

As categorias são dados de apoio previamente cadastrados; o CRUD é de produtos. A seleção de campos é restrita a uma lista conhecida e os valores de pesquisa são parametrizados. O servidor atende apenas ao próprio computador e o projeto é destinado à demonstração acadêmica.

## Arquivos

- `schema.sql`: tabelas, view e triggers.
- `app.py`: servidor, acesso ao banco, CRUD e consultas.
- `static/`: página, estilos e comportamento da interface.
