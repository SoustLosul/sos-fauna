/* SOS Fauna Urbana - tela de pedidos (carrinho + finalizacao)
 * Regras tratadas aqui na tela (e repetidas no back-end): RN06 quantidade > 0,
 * RN07 aceite do termo, RN08 ao menos um item, RN10 status valido.
 */
(function () {
  'use strict';
  const S = window.SosFauna;
  const STATUS = [['Pendente', 'Pendente'], ['Confirmado', 'Confirmado'], ['Entregue', 'Entregue'], ['Cancelado', 'Cancelado']];

  document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('form-pedido');
    if (!form) return;

    const pedidos = S.colecao('pedidos');
    const carrinho = [];  // { id_produto, nome, quantidade, preco_unitario }
    const campoCidadao = form.querySelector('#id_cidadao');
    const campoTermo = form.querySelector('#aceite_termo');
    const campoProduto = form.querySelector('#id_produto');
    const campoQuantidade = form.querySelector('#quantidade');
    const corpoCarrinho = document.querySelector('#tabela-carrinho tbody');
    const rotuloTotal = document.getElementById('total-carrinho');

    const total = (itens) => itens.reduce((soma, i) => soma + i.quantidade * i.preco_unitario, 0);

    function desenharCarrinho() {
      corpoCarrinho.replaceChildren();
      if (carrinho.length === 0) {
        corpoCarrinho.append(S.criar('tr', {}, S.criar('td', { colspan: 4, classe: 'vazio', texto: 'Nenhum item adicionado.' })));
      }
      carrinho.forEach((item, indice) => {
        const remover = S.criar('button', { type: 'button', classe: 'perigo pequeno', texto: 'Remover', 'aria-label': 'Remover ' + item.nome });
        remover.addEventListener('click', () => { carrinho.splice(indice, 1); desenharCarrinho(); });
        corpoCarrinho.append(S.criar('tr', {},
          S.criar('td', { texto: item.nome }),
          S.criar('td', { texto: String(item.quantidade) }),
          S.criar('td', { texto: S.moeda(item.quantidade * item.preco_unitario) }),
          S.criar('td', { classe: 'col-acoes' }, remover)));
      });
      rotuloTotal.textContent = 'Total: ' + S.moeda(total(carrinho));
    }

    function erroNoCampo(campo, mensagem) {
      S.mostrarErro(campo, mensagem);
      if (mensagem) campo.focus();
      return mensagem !== '';
    }

    document.getElementById('adicionar-item').addEventListener('click', () => {
      const produto = S.colecao('produtos').buscar(Number(campoProduto.value));
      if (erroNoCampo(campoProduto, produto ? '' : 'Selecione um produto.')) return;
      const quantidade = Number(campoQuantidade.value);
      if (erroNoCampo(campoQuantidade, Number.isInteger(quantidade) && quantidade > 0 ? '' : 'A quantidade deve ser um número inteiro maior que zero.')) return;

      const existente = carrinho.find((i) => i.id_produto === produto.id);
      if (existente) existente.quantidade += quantidade;  // produto repetido soma a quantidade
      else carrinho.push({ id_produto: produto.id, nome: produto.nome, quantidade, preco_unitario: produto.preco });
      campoQuantidade.value = '1';
      desenharCarrinho();
    });

    form.addEventListener('submit', (ev) => {
      ev.preventDefault();
      let temErro = false;
      temErro = erroNoCampo(campoCidadao, campoCidadao.value ? '' : 'Selecione o cidadão que está fazendo o pedido.') || temErro;
      temErro = erroNoCampo(campoTermo, campoTermo.checked ? '' : 'É necessário aceitar o termo de responsabilidade.') || temErro;
      if (carrinho.length === 0) {
        S.mostrarMensagem('Adicione ao menos um item ao pedido.', 'falha');
        temErro = true;
      }
      if (temErro) return;

      const pedido = pedidos.salvar({
        id_cidadao: Number(campoCidadao.value),
        data: new Date().toISOString().slice(0, 10),
        status: 'Pendente',
        aceite_termo: true,
        itens: carrinho.map((i) => Object.assign({}, i)),
      });
      S.mostrarMensagem('Pedido #' + pedido.id + ' criado! Total: ' + S.moeda(total(pedido.itens)), 'ok');
      carrinho.length = 0;
      form.reset();
      desenharCarrinho();
      desenharPedidos();
    });
    S.ligarLimpezaDeErro(form);

    function desenharPedidos() {
      const corpo = document.querySelector('#tabela tbody');
      corpo.replaceChildren();
      const lista = pedidos.listar().slice().reverse();
      if (lista.length === 0) {
        corpo.append(S.criar('tr', {}, S.criar('td', { colspan: 7, classe: 'vazio', texto: 'Nenhum pedido realizado ainda.' })));
        return;
      }
      lista.forEach((pedido) => {
        const cidadao = S.colecao('cidadaos').buscar(pedido.id_cidadao);
        const itens = S.criar('ul', { classe: 'lista-itens' });
        pedido.itens.forEach((i) => itens.append(S.criar('li', { texto: i.nome + ' × ' + i.quantidade })));

        const seletor = S.criar('select', { 'aria-label': 'Status do pedido ' + pedido.id });
        STATUS.forEach(([valor, texto]) => seletor.append(S.criar('option', { value: valor, texto })));
        seletor.value = pedido.status;
        seletor.addEventListener('change', () => {
          pedido.status = seletor.value;
          pedidos.salvar(pedido);
          S.mostrarMensagem('Status do pedido #' + pedido.id + ' alterado para ' + pedido.status + '.', 'ok');
        });

        const excluir = S.criar('button', { type: 'button', classe: 'perigo pequeno', texto: 'Excluir', 'aria-label': 'Excluir pedido ' + pedido.id });
        excluir.addEventListener('click', async () => {
          if (!(await S.confirmar('Excluir o pedido #' + pedido.id + '?'))) return;
          pedidos.excluir(pedido.id);
          S.mostrarMensagem('Pedido excluído.', 'ok');
          desenharPedidos();
        });

        corpo.append(S.criar('tr', {},
          S.criar('td', { texto: '#' + pedido.id }),
          S.criar('td', { texto: cidadao ? cidadao.nome : '—' }),
          S.criar('td', { texto: S.dataBr(pedido.data) }),
          S.criar('td', {}, itens),
          S.criar('td', { texto: S.moeda(total(pedido.itens)) }),
          S.criar('td', {}, seletor),
          S.criar('td', { classe: 'col-acoes' }, excluir)));
      });
    }

    S.popularSelects(form);
    desenharCarrinho();
    desenharPedidos();
  });
}());
