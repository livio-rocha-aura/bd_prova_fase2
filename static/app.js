const $ = id => document.getElementById(id);
let fontes = {}, produtos = [], categorias = [];
const celula = valor => { const td = document.createElement('td'); td.textContent = valor ?? ''; return td; };
async function api(url, options) {
  const r = await fetch(url, options); const data = await r.json();
  if (!r.ok) throw new Error(data.erro || 'Não foi possível concluir a operação.');
  return data;
}
function mensagem(id, texto, erro = false) { $(id).textContent = texto; $(id).className = erro ? 'error' : 'success'; }
function limpar() { $('form').reset(); $('id').value = ''; }
async function carregarProdutos() {
  produtos = await api('/api/produtos'); $('produtos').replaceChildren();
  produtos.forEach(p => {
    const tr = document.createElement('tr');
    [p.id, p.produto, p.categoria, Number(p.preco).toFixed(2), p.estoque, Number(p.valor_estoque).toFixed(2)].forEach(v => tr.append(celula(v)));
    const acoes = document.createElement('td');
    const editar = document.createElement('button'); editar.textContent = 'Editar'; editar.className = 'small secondary'; editar.onclick = () => {
      $('id').value = p.id; $('nome').value = p.produto; $('categoria').value = categorias.find(c => c.nome === p.categoria).id; $('preco').value = p.preco; $('estoque').value = p.estoque; $('nome').focus();
    };
    const excluir = document.createElement('button'); excluir.textContent = 'Excluir'; excluir.className = 'small danger'; excluir.onclick = async () => {
      if (!confirm(`Excluir o produto “${p.produto}”?`)) return;
      try { await api('/api/produtos', {method:'DELETE', headers:{'Content-Type':'application/json'}, body:JSON.stringify({id:p.id})}); mensagem('mensagem', 'Produto excluído.'); limpar(); await carregarProdutos(); }
      catch(e) { mensagem('mensagem', e.message, true); }
    };
    acoes.append(editar, excluir); tr.append(acoes); $('produtos').append(tr);
  });
}
function atualizarCampos() {
  $('campos').replaceChildren();
  fontes[$('fonte').value].forEach(c => {
    const label = document.createElement('label'); const input = document.createElement('input'); input.type = 'checkbox'; input.value = c; input.checked = true;
    label.append(input, document.createTextNode(' ' + c)); $('campos').append(label);
  });
  $('relatorio-head').replaceChildren(); $('relatorio-body').replaceChildren(); mensagem('relatorio-msg', '');
}
function parametros() {
  const p = new URLSearchParams(); p.set('fonte', $('fonte').value);
  document.querySelectorAll('#campos input:checked').forEach(i => p.append('campo', i.value));
  p.set('busca', $('busca').value); return p;
}
async function gerar() {
  try {
    const dados = await api('/api/relatorio?' + parametros());
    const tr = document.createElement('tr'); dados.campos.forEach(c => { const th = document.createElement('th'); th.textContent = c; tr.append(th); }); $('relatorio-head').replaceChildren(tr);
    $('relatorio-body').replaceChildren(); dados.linhas.forEach(linha => { const tr = document.createElement('tr'); linha.forEach(v => tr.append(celula(v))); $('relatorio-body').append(tr); });
    mensagem('relatorio-msg', `${dados.linhas.length} registro(s) encontrado(s).`);
  } catch(e) { $('relatorio-head').replaceChildren(); $('relatorio-body').replaceChildren(); mensagem('relatorio-msg', e.message, true); }
}
$('form').onsubmit = async e => {
  e.preventDefault(); const id = $('id').value;
  try { await api('/api/produtos', {method:id ? 'PUT' : 'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({id, nome:$('nome').value, categoria_id:$('categoria').value, preco:$('preco').value, estoque:$('estoque').value})}); mensagem('mensagem', id ? 'Produto atualizado.' : 'Produto cadastrado.'); limpar(); await carregarProdutos(); }
  catch(e) { mensagem('mensagem', e.message, true); }
};
$('cancelar').onclick = limpar; $('fonte').onchange = atualizarCampos; $('gerar').onclick = gerar;
$('busca').oninput = gerar;
$('exportar').onclick = () => { if (!document.querySelector('#campos input:checked')) return mensagem('relatorio-msg', 'Selecione ao menos um campo.', true); window.location.href = '/api/exportar?' + parametros(); };
async function iniciar() {
  try {
    [fontes, categorias] = await Promise.all([api('/api/fontes'), api('/api/categorias')]);
    categorias.forEach(c => $('categoria').add(new Option(c.nome, c.id)));
    Object.keys(fontes).forEach(f => $('fonte').add(new Option(f, f))); $('fonte').value = 'vw_estoque'; atualizarCampos(); await carregarProdutos(); await gerar();
  } catch(e) { mensagem('mensagem', e.message, true); }
}
iniciar();
