/* SOS Fauna Urbana - JavaScript da interface web
 *
 * Esta interface esta SEPARADA do back-end Python (integracao nao e obrigatoria nesta etapa).
 * Por isso os dados de demonstracao ficam no navegador (localStorage), numa camada isolada
 * ("Armazenamento" e "colecao"). Para integrar depois, basta trocar o corpo de colecao()
 * por chamadas fetch() às rotas Flask; o restante da tela nao muda.
 *
 * Seguranca: textos digitados sao sempre inseridos com textContent (nunca innerHTML).
 * Senhas sao validadas na tela, mas NAO sao guardadas (atributo data-nao-salvar).
 */
(function () {
  'use strict';

  // ======================================================================
  // Armazenamento (localStorage com plano B em memoria)
  // ======================================================================
  const PREFIXO = 'sosfauna:';
  const memoria = {};

  const Armazenamento = {
    ler(chave) {
      try {
        const bruto = window.localStorage.getItem(PREFIXO + chave);
        if (bruto !== null) return JSON.parse(bruto);
      } catch (erro) { /* storage bloqueado ou JSON quebrado: usa a memoria */ }
      return chave in memoria ? memoria[chave] : null;
    },
    gravar(chave, valor) {
      memoria[chave] = valor;
      try { window.localStorage.setItem(PREFIXO + chave, JSON.stringify(valor)); } catch (erro) { /* segue em memoria */ }
    },
    limparTudo() {
      Object.keys(memoria).forEach((k) => delete memoria[k]);
      try {
        Object.keys(window.localStorage).filter((k) => k.startsWith(PREFIXO))
          .forEach((k) => window.localStorage.removeItem(k));
      } catch (erro) { /* ignora */ }
    },
  };

  const EXEMPLOS = {
    cidadaos: [
      { id: 1, nome: 'Maria Silva', email: 'maria@email.com', telefone: '84999990000', rua: 'Rua das Flores', numero: '120', bairro: 'Centro', cidade: 'Natal', cep: '59000-000' },
      { id: 2, nome: 'João Souza', email: 'joao@email.com', telefone: '84988880000', rua: 'Av. Principal', numero: '45', bairro: 'Tirol', cidade: 'Natal', cep: '59020-000' },
    ],
    equipes: [{ id: 1, nome_equipe: 'Equipe Alfa', area_atuacao: 'Zona Sul' }],
    agentes: [{ id: 1, nome: 'Carla Mendes', matricula: 'MAT001', cargo: 'Bióloga', email: '', telefone: '', id_equipe: 1 }],
    especies: [
      { id: 1, nome_popular: 'Sagui', nome_cientifico: 'Callithrix jacchus', nivel_risco: 'Baixo', orientacoes_captura: 'Não toque no animal; chame a equipe de resgate.' },
      { id: 2, nome_popular: 'Jiboia', nome_cientifico: 'Boa constrictor', nivel_risco: 'Medio', orientacoes_captura: 'Mantenha distância e isole a área.' },
    ],
    produtos: [
      { id: 1, nome: 'Luva de proteção', descricao: 'Luva resistente para manejo', preco: 45.9, categoria: 'Segurança' },
      { id: 2, nome: 'Rede de captura', descricao: 'Rede leve para pequenos animais', preco: 89.9, categoria: 'Captura' },
    ],
    solicitacoes: [
      { id: 1, id_cidadao: 1, descricao: 'Sagui preso no telhado', id_especie: 1, id_equipe: 1, rua: 'Rua das Flores', bairro: 'Centro', cidade: 'Natal', cep: '59000-000', referencia: '', status: 'Aberta' },
    ],
    pedidos: [
      { id: 1, id_cidadao: 1, data: '2026-12-07', status: 'Pendente', aceite_termo: true, itens: [{ id_produto: 1, nome: 'Luva de proteção', quantidade: 2, preco_unitario: 45.9 }] },
    ],
  };

  function iniciarDados() {
    if (Armazenamento.ler('iniciado') === true) return;
    Object.keys(EXEMPLOS).forEach((nome) => Armazenamento.gravar(nome, EXEMPLOS[nome]));
    Armazenamento.gravar('iniciado', true);
  }

  function colecao(nome) {
    return {
      listar() { return Armazenamento.ler(nome) || []; },
      buscar(id) { return this.listar().find((r) => r.id === id) || null; },
      salvar(registro) {
        const todos = this.listar();
        if (registro.id === undefined || registro.id === null) {
          registro.id = todos.reduce((maior, r) => Math.max(maior, r.id), 0) + 1;
          todos.push(registro);
        } else {
          const i = todos.findIndex((r) => r.id === registro.id);
          if (i >= 0) todos[i] = registro; else todos.push(registro);
        }
        Armazenamento.gravar(nome, todos);
        return registro;
      },
      excluir(id) { Armazenamento.gravar(nome, this.listar().filter((r) => r.id !== id)); },
      gravarTodos(lista) { Armazenamento.gravar(nome, lista); },
    };
  }

  // ======================================================================
  // Utilitarios de tela
  // ======================================================================
  function criar(tag, propriedades, ...filhos) {
    const el = document.createElement(tag);
    Object.entries(propriedades || {}).forEach(([k, v]) => {
      if (k === 'texto') el.textContent = v;
      else if (k === 'classe') el.className = v;
      else el.setAttribute(k, v);
    });
    filhos.forEach((f) => el.append(f));
    return el;
  }

  const moeda = (n) => Number(n).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
  const dataBr = (iso) => (iso ? iso.slice(0, 10).split('-').reverse().join('/') : '');

  let temporizadorMensagem = null;
  function mostrarMensagem(texto, tipo) {
    const area = document.getElementById('mensagem');
    if (!area) return;
    area.replaceChildren(criar('p', { classe: tipo === 'ok' ? 'ok' : 'falha', texto }));
    clearTimeout(temporizadorMensagem);
    temporizadorMensagem = setTimeout(() => area.replaceChildren(), 8000);
  }

  function confirmar(pergunta) {
    const dialogo = document.getElementById('dialogo-confirmar');
    if (!dialogo || typeof dialogo.showModal !== 'function') {
      return Promise.resolve(window.confirm(pergunta));
    }
    dialogo.querySelector('[data-pergunta]').textContent = pergunta;
    return new Promise((resolve) => {
      dialogo.addEventListener('close', () => resolve(dialogo.returnValue === 'sim'), { once: true });
      dialogo.returnValue = 'nao';
      dialogo.showModal();
    });
  }

  // ======================================================================
  // Selects ligados a outras colecoes (ex.: escolher o cidadao de uma solicitacao)
  // ======================================================================
  function popularSelects(raiz) {
    raiz.querySelectorAll('select[data-origem]').forEach((select) => {
      const anterior = select.value;
      const rotulo = select.dataset.rotulo || 'nome';
      Array.from(select.options).filter((o) => o.value !== '').forEach((o) => o.remove());
      colecao(select.dataset.origem).listar().forEach((r) => {
        let texto = r[rotulo];
        if (select.hasAttribute('data-mostrar-preco')) texto += ' (' + moeda(r.preco) + ')';
        select.append(criar('option', { value: String(r.id), texto }));
      });
      select.value = anterior;
    });
  }

  // ======================================================================
  // Validacao dos campos (mensagens claras, sem depender do balao do navegador)
  // ======================================================================
  function rotuloDe(campo) {
    const label = document.querySelector('label[for="' + campo.id + '"]');
    return label ? label.firstChild.textContent.trim() : campo.name;
  }

  function validarCampo(campo, editando) {
    const valor = campo.type === 'checkbox' ? '' : campo.value.trim();
    const rotulo = rotuloDe(campo);
    // senha nao e guardada: ao editar, em branco significa "manter a atual"
    const exigido = campo.required && !(editando && campo.hasAttribute('data-nao-salvar'));

    if (campo.type === 'checkbox') return campo.required && !campo.checked ? 'Marque a opção "' + rotulo + '".' : '';
    if (valor === '') return exigido ? 'Preencha o campo "' + rotulo + '".' : '';

    const v = campo.validity;
    if (v.typeMismatch) return campo.type === 'email' ? 'Informe um e-mail válido (ex.: nome@dominio.com).' : 'Valor inválido em "' + rotulo + '".';
    if (v.patternMismatch) return campo.dataset.mensagemPadrao || 'Formato inválido em "' + rotulo + '".';
    if (campo.minLength > 0 && valor.length < campo.minLength) return '"' + rotulo + '" deve ter pelo menos ' + campo.minLength + ' caracteres.';
    if (v.rangeUnderflow) return campo.min === '0' ? '"' + rotulo + '" não pode ser negativo.' : '"' + rotulo + '" deve ser no mínimo ' + campo.min + '.';
    if (v.badInput || v.stepMismatch) return 'Valor inválido em "' + rotulo + '".';

    if (campo.dataset.unico) {  // regra de unicidade (email, matricula)
      const idAtual = campo.form.dataset.editandoId ? Number(campo.form.dataset.editandoId) : null;
      const duplicado = campo.dataset.unico.split(',').some((nome) =>
        colecao(nome).listar().some((r) => !(nome === campo.form.dataset.entidade && r.id === idAtual)
          && String(r[campo.name] || '').trim().toLowerCase() === valor.toLowerCase()));
      if (duplicado) return 'Já existe um registro com este valor em "' + rotulo + '".';
    }
    return '';
  }

  function mostrarErro(campo, mensagem) {
    const area = document.getElementById('erro-' + campo.id);
    if (area) area.textContent = mensagem;
    campo.setAttribute('aria-invalid', mensagem ? 'true' : 'false');
  }

  function ligarLimpezaDeErro(form) {
    form.addEventListener('input', (ev) => {
      if (ev.target.id && ev.target.getAttribute('aria-invalid') === 'true') mostrarErro(ev.target, '');
    });
  }

  // ======================================================================
  // Regras de integridade (espelham o banco: ON DELETE RESTRICT / SET NULL)
  // ======================================================================
  const EM_USO = {
    cidadaos: (id) => colecao('solicitacoes').listar().some((s) => s.id_cidadao === id)
      || colecao('pedidos').listar().some((p) => p.id_cidadao === id),
    produtos: (id) => colecao('pedidos').listar().some((p) => p.itens.some((i) => i.id_produto === id)),
  };
  const LIMPAR_AO_EXCLUIR = {
    equipes: [['agentes', 'id_equipe'], ['solicitacoes', 'id_equipe']],
    especies: [['solicitacoes', 'id_especie']],
  };

  // ======================================================================
  // CRUD generico dirigido pelo HTML (form[data-entidade] + table#tabela)
  // ======================================================================
  function iniciarCrud(form) {
    const entidade = form.dataset.entidade;
    const col = colecao(entidade);
    const tabela = document.getElementById('tabela');
    const campos = Array.from(form.elements).filter((el) => el.name && el.type !== 'submit' && el.type !== 'button');
    const botaoSalvar = form.querySelector('[data-salvar]');
    const botaoCancelar = form.querySelector('[data-cancelar]');
    const titulo = document.getElementById('titulo-form');
    let editandoId = null;

    function lerValor(campo) {
      if (campo.type === 'checkbox') return campo.checked;
      const texto = campo.value.trim();
      if (campo.tagName === 'SELECT' && campo.dataset.origem) return texto === '' ? null : Number(texto);
      if (campo.type === 'number') return texto === '' ? null : Number(texto);
      return texto;
    }

    function lerRegistro() {
      const base = editandoId === null ? {} : Object.assign({}, col.buscar(editandoId));
      campos.filter((c) => !c.hasAttribute('data-nao-salvar')).forEach((c) => { base[c.name] = lerValor(c); });
      if (editandoId !== null) base.id = editandoId;
      return base;
    }

    function limparFormulario() {
      form.reset();
      editandoId = null;
      delete form.dataset.editandoId;
      campos.forEach((c) => mostrarErro(c, ''));
      botaoSalvar.textContent = 'Cadastrar';
      botaoCancelar.hidden = true;
      if (titulo) titulo.textContent = titulo.dataset.novo;
    }

    function editar(registro) {
      limparFormulario();
      editandoId = registro.id;
      form.dataset.editandoId = String(registro.id);
      campos.forEach((c) => {
        if (c.hasAttribute('data-nao-salvar')) { c.value = ''; return; }
        const valor = registro[c.name];
        if (c.type === 'checkbox') c.checked = Boolean(valor);
        else c.value = valor === null || valor === undefined ? '' : String(valor);
      });
      botaoSalvar.textContent = 'Salvar alterações';
      botaoCancelar.hidden = false;
      if (titulo) titulo.textContent = titulo.dataset.editar;
      form.scrollIntoView({ behavior: 'smooth', block: 'start' });
      campos[0].focus();
    }

    function nomeDe(r) {
      return r.nome || r.nome_equipe || r.nome_popular || (r.descricao ? r.descricao.slice(0, 40) : '#' + r.id);
    }

    async function excluir(registro) {
      if (EM_USO[entidade] && EM_USO[entidade](registro.id)) {
        mostrarMensagem('Não é possível excluir "' + nomeDe(registro) + '": ele está sendo usado por solicitações ou pedidos.', 'falha');
        return;
      }
      if (!(await confirmar('Excluir "' + nomeDe(registro) + '"? Esta ação não pode ser desfeita.'))) return;
      (LIMPAR_AO_EXCLUIR[entidade] || []).forEach(([outra, campo]) => {
        const c = colecao(outra);
        c.gravarTodos(c.listar().map((r) => (r[campo] === registro.id ? Object.assign({}, r, { [campo]: null }) : r)));
      });
      col.excluir(registro.id);
      if (editandoId === registro.id) limparFormulario();
      mostrarMensagem('Registro excluído.', 'ok');
      desenharTabela();
    }

    function textoDaCelula(coluna, registro) {
      const valor = registro[coluna.dataset.campo];
      if (valor === null || valor === undefined || valor === '') return '—';
      if (coluna.dataset.origem) {
        const alvo = colecao(coluna.dataset.origem).buscar(valor);
        return alvo ? alvo[coluna.dataset.rotulo || 'nome'] : '—';
      }
      if (coluna.dataset.formato === 'moeda') return moeda(valor);
      const select = form.querySelector('select[name="' + coluna.dataset.campo + '"]:not([data-origem])');
      if (select) {  // mostra o rotulo bonito (ex.: "Médio" em vez de "Medio")
        const opcao = Array.from(select.options).find((o) => o.value === String(valor));
        if (opcao) return opcao.textContent;
      }
      return String(valor);
    }

    function desenharTabela() {
      const colunas = Array.from(tabela.tHead.querySelectorAll('th[data-campo]'));
      const corpo = tabela.tBodies[0];
      corpo.replaceChildren();
      const registros = col.listar();
      if (registros.length === 0) {
        corpo.append(criar('tr', {}, criar('td', { colspan: colunas.length + 1, classe: 'vazio', texto: 'Nenhum registro cadastrado ainda.' })));
        return;
      }
      registros.forEach((registro) => {
        const linha = criar('tr');
        colunas.forEach((coluna) => {
          const texto = textoDaCelula(coluna, registro);
          const celula = criar('td');
          if (coluna.dataset.formato === 'selo' && texto !== '—') {
            celula.append(criar('span', { classe: 'selo selo--' + String(registro[coluna.dataset.campo]).replace(/ /g, '-'), texto }));
          } else {
            celula.textContent = texto;
          }
          linha.append(celula);
        });
        const acoes = criar('td', { classe: 'col-acoes' });
        const bEditar = criar('button', { type: 'button', classe: 'secundario pequeno', texto: 'Editar', 'aria-label': 'Editar ' + nomeDe(registro) });
        const bExcluir = criar('button', { type: 'button', classe: 'perigo pequeno', texto: 'Excluir', 'aria-label': 'Excluir ' + nomeDe(registro) });
        bEditar.addEventListener('click', () => editar(registro));
        bExcluir.addEventListener('click', () => excluir(registro));
        acoes.append(bEditar, bExcluir);
        linha.append(acoes);
        corpo.append(linha);
      });
    }

    form.addEventListener('submit', (ev) => {
      ev.preventDefault();
      let primeiroErro = null;
      campos.forEach((c) => {
        const mensagem = validarCampo(c, editandoId !== null);
        mostrarErro(c, mensagem);
        if (mensagem && !primeiroErro) primeiroErro = c;
      });
      if (primeiroErro) {
        primeiroErro.focus();
        mostrarMensagem('Corrija os campos destacados antes de salvar.', 'falha');
        return;
      }
      const atualizando = editandoId !== null;
      col.salvar(lerRegistro());
      mostrarMensagem(atualizando ? 'Registro atualizado com sucesso!' : 'Cadastro realizado com sucesso!', 'ok');
      limparFormulario();
      desenharTabela();
    });
    botaoCancelar.addEventListener('click', limparFormulario);

    ligarLimpezaDeErro(form);
    popularSelects(form);
    limparFormulario();
    desenharTabela();
  }

  // ======================================================================
  // Inicializacao
  // ======================================================================
  iniciarDados();

  document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('form[data-entidade]');
    if (form) iniciarCrud(form);

    const restaurar = document.getElementById('restaurar');
    if (restaurar) {
      restaurar.addEventListener('click', async () => {
        if (await confirmar('Apagar os dados desta demonstração e voltar aos exemplos?')) {
          Armazenamento.limparTudo();
          window.location.reload();
        }
      });
    }
  });

  window.SosFauna = { colecao, criar, moeda, dataBr, mostrarMensagem, confirmar, popularSelects,
    validarCampo, mostrarErro, ligarLimpezaDeErro };
}());
