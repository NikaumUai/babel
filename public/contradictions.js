"use strict";

const Contradictions = (() => {
  const root = "/holy/books/contradictions";
  const first = "homosexuality";
  const path = (id) => (id === first ? root : root + "/" + id);
  const findings = () => ({
    different: T("No direct reversal", "Sem revogação direta"),
    indirect: T("No direct ruling", "Sem regra direta"),
    change: T("Change in practice", "Mudança de prática"),
    scope: T("Different scope", "Alcance diferente"),
    tension: T("In tension", "Em tensão"),
    continuity: T("Continuity", "Continuidade"),
  });
  const groups = () => ({
    family: T("Sex and relationships", "Sexo e relacionamentos"),
    life: T("Life and violence", "Vida e violência"),
    community: T("Identity and community", "Identidade e comunidade"),
    money: T("Work and money", "Trabalho e dinheiro"),
    practice: T("Religious practice", "Práticas religiosas"),
  });
  function chooser(key) {
    const all = Object.entries(db.contradictions);
    const placeholder = T("Find a topic", "Buscar um tema");
    const categories = Object.entries(groups())
      .map(
        ([code, title]) =>
          `<div class="topic-group"><h3>${title}</h3>
      ${all
        .filter(([, row]) => row.group === code)
        .map(
          ([id, row]) =>
            `<a href="${path(id)}" data-kind="${row.finding}" ${id === key ? 'aria-current="page"' : ""}>${tr(row.topic)}</a>`,
        )
        .join("")}</div>`,
      )
      .join("");
    return `<aside class="topic-chooser">
      <button id="topic-toggle" aria-expanded="false" aria-controls="topic-index">${T("Browse topics", "Escolher tema")} ${arrow}</button>
      <div id="topic-index">
        <div class="topic-tools" hidden>
          <input type="search" aria-label="${placeholder}" placeholder="${placeholder}">
          <select aria-label="${T("Filter by comparison", "Filtrar por comparação")}">
            <option value="">${T("All comparisons", "Todas as comparações")}</option>
            ${Object.entries(findings())
              .map(
                ([kind, label]) => `<option value="${kind}">${label}</option>`,
              )
              .join("")}
          </select>
        </div>
        <div class="topic-list">${categories}<p hidden role="status">${T("No matching topics.", "Nenhum tema encontrado.")}</p></div>
      </div>
    </aside>`;
  }

  function passage(key, record) {
    const label =
      key === "old"
        ? T("Old Testament", "Antigo Testamento")
        : T("New Testament", "Novo Testamento");
    const links = record.verses.map((address) => {
      const [id, chapter, verses] = address.split(".");
      const book = db["books-" + (key === "old" ? "ot" : "nt")][id];
      const url = book.url.replace(/\/0$/, "/" + chapter);
      return out(url, tr(book) + " " + chapter + T(":", ",") + verses);
    });
    return `<div class="testament ${key}"><h3>${label}</h3><p>${tr(record)}</p><div class="verse-links">${links.join("")}</div></div>`;
  }

  function html() {
    const key = Site.parts()[2] || first;
    const record = db.contradictions[key],
      office = record.church;
    return `<section class="block contradictions">
      <h1>${T("Books and authors", "Livros e autores")}</h1>
      ${subviews(true)}
      <div class="topic-layout">
        ${chooser(key)}
        <article class="topic-case">
          <h2>${tr(record.topic)}</h2>
          <p class="topic-question">${tr(record.question)}</p>
          <div class="testaments">
            ${passage("old", record.old)}
            ${passage("new", record.new)}
          </div>
          <div class="topic-verdict">
            <h3>${findings()[record.finding]}</h3>
            <p>${tr(record.reading)}</p>
            ${record.sources ? citations(record) : ""}
          </div>
          ${
            office
              ? `<div class="topic-teaching"><h3>${T("Later Catholic teaching", "Ensino católico posterior")}</h3><p>${tr(office)}</p>
            ${out(office.url, T("Catechism", "Catecismo") + " §" + office.paragraphs)}</div>`
              : ""
          }
          <details class="topic-method">
            <summary>${T("How to read this comparison", "Como interpretar a comparação")}</summary>
            <p>${T("Babel summarizes the Catholic New American Bible, Revised Edition (NABRE). Links open the source chapters in English. Verse numbering can differ in other editions.", "O Babel resume a edição católica New American Bible, Revised Edition (NABRE). Os links abrem os capítulos em inglês. A numeração dos versículos pode mudar em outras edições.")}</p>
            <p>${T("A direct contradiction would require opposing answers to the same question under the same conditions. We compare the action, audience and setting. A story may describe an action without approving it. A later text can leave an earlier rule unmentioned.", "Uma contradição direta exigiria respostas opostas à mesma questão nas mesmas condições. Comparamos a ação, o público e o contexto. Um relato pode descrever uma ação sem aprová-la. Um texto posterior pode simplesmente não mencionar uma regra anterior.")}</p>
            <p>${T("The conclusion is Babel’s reading of these passages. A Catechism entry identifies a later Catholic position. Other traditions and scholars may read the texts differently.", "A conclusão é a leitura do Babel sobre essas passagens. Uma referência ao Catecismo identifica uma posição católica posterior. Outras tradições e pesquisadores podem interpretar os textos de outra forma.")}</p>
          </details>
        </article>
      </div>
    </section>`;
  }

  function bind(prior) {
    const chooser = $(".topic-chooser");
    const tools = chooser.querySelector(".topic-tools"),
      search = tools.querySelector("input"),
      filter = tools.querySelector("select");
    tools.hidden = false;
    if (prior) {
      search.value = prior.term;
      filter.value = prior.kind;
    }
    const toggle = $("#topic-toggle");
    chooser.classList.add("ready");
    toggle.onclick = () => {
      const open = toggle.getAttribute("aria-expanded") !== "true";
      toggle.setAttribute("aria-expanded", open);
      if (open) showActive();
    };
    const fold = (val) =>
      val
        .toLowerCase()
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .trim();
    function update() {
      let total = 0;
      const term = fold(search.value);
      for (const group of chooser.querySelectorAll(".topic-group")) {
        let matched = 0;
        for (const link of group.querySelectorAll("a")) {
          link.hidden =
            !fold(link.textContent).includes(term) ||
            !!(filter.value && filter.value !== link.dataset.kind);
          if (!link.hidden) matched++;
        }
        group.hidden = !matched;
        total += matched;
      }
      chooser.querySelector('[role="status"]').hidden = !!total;
    }
    search.oninput = filter.onchange = update;
    const current = chooser.querySelector("a[aria-current]");
    const list = chooser.querySelector(".topic-list");
    function showActive() {
      if (
        current.offsetTop + current.offsetHeight > list.clientHeight ||
        current.offsetTop < list.scrollTop
      )
        list.scrollTop = current.offsetTop - list.clientHeight / 2;
    }
    update();
    if (current.hidden) {
      // A language switch or browser history can restore a topic outside the last search.
      search.value = filter.value = "";
      update();
    }
    showActive();
  }
  function state() {
    if (!$(".topic-chooser.ready")) return null;
    return {
      term: $(".topic-tools input").value,
      kind: $(".topic-tools select").value,
    };
  }
  return { html, bind, path, state };
})();
