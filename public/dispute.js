"use strict";

const CanonDispute = (() => {
  const research = () => db["canon-dispute"];
  const includes = (key) =>
    Object.hasOwn(research().books, key) ||
    Object.hasOwn(research().passages, key);
  // Expanding a record changes the view of one comparison, not its canonical URL.
  const path = (key) => "books/dispute" + (includes(key) ? "?book=" + key : "");
  function link(key) {
    if (!includes(key)) return "";
    const label = Object.hasOwn(research().books, key)
      ? T(
          "Why is this book disputed?",
          "Por que há uma disputa sobre este livro?",
        )
      : T("Which passages differ?", "Quais trechos mudam?");
    return `<a class="explore-link" href="/holy/${path(key)}">${label} →</a>`;
  }

  function comparison() {
    const sets = db.collections.sets;
    const ids = (code) => sets[code].groups.flatMap((group) => group.books);
    const shared = ids("protestant").filter((key) =>
      Object.hasOwn(db["books-ot"], key),
    ).length;
    const band = (name, count) =>
      `<span class="${name}" style="flex:${count}">${"<i></i>".repeat(count)}</span>`;
    const shelf = (code, label) => {
      const keys = ids(code);
      const nt = keys.filter((key) =>
        Object.hasOwn(db["books-nt"], key),
      ).length;
      const ot = keys.length - nt;
      return `<div class="canon-shelf">
        <div><a href="/holy/books/${code}">${label}</a><span>${ot} ${T("Old Testament", "Antigo Testamento")} + ${nt} ${T("New Testament", "Novo Testamento")} = <strong>${keys.length}</strong></span></div>
        <div class="canon-spines" aria-hidden="true">
          ${band("canon-shared", shared)}
          ${band(ot === shared ? "canon-gap" : "canon-seven", Object.keys(research().books).length)}
          ${band("canon-new", nt)}
        </div></div>`;
    };
    return `<figure class="canon-figure">
      ${shelf("catholic", T("Catholic", "Católica"))}
      ${shelf("protestant", T("Protestant", "Protestante"))}
      <figcaption>${T("The seven books Catholics call deuterocanonical", "Os sete livros que os católicos chamam de deuterocanônicos")}</figcaption>
    </figure>`;
  }

  function group(items, active) {
    return Object.entries(items)
      .map(([key, item]) => {
        const dates = item.setting && db["book-dates"][key];
        const copy =
          dates &&
          db["book-evidence"].events.find(
            (e) => e.kind === "copy" && e.books.includes(key),
          );
        const sources = [
          ...item.sources,
          ...(dates?.sources || []),
          ...(copy?.sources || []),
        ];
        const unique = [
          ...new Map(sources.map((s) => [s.url.split("?bk=")[0], s])).values(),
        ];
        const summary = dates
          ? `<span>${tr(item.setting)}</span><span>${item.circa ? "c. " + years([item.circa]) : years(dates.range)}</span>`
          : `<span>${tr(item.heading)}</span>`;
        return `<details class="canon-book" id="canon-${key}" ${active === key ? "open" : ""}>
        <summary class="${dates ? "canon-dated" : ""}"><strong>${tr(db["books-ot"][key])}</strong>${summary}${arrow}</summary>
        ${dates ? `<p>${tr(dates)}</p><h4>${tr(item.heading)}</h4>` : ""}
        <p>${tr(item)}</p>
        ${copy ? `<p>${tr(copy)}</p>` : ""}
        <div class="canon-links">
          ${research()
            .doctrine.cases.filter((item) => item.book === key)
            .map((item) => `<a href="#${item.id}">${tr(item.heading)} ↓</a>`)
            .join("")}
          <a href="/holy/books/catholic/${key}">${T("Book timeline", "Cronologia")} →</a>
          <a href="/holy/authors/${key}">${T("Authorship", "Autoria")} →</a>
        </div>
        ${citations({ sources: unique })}
      </details>`;
      })
      .join("");
  }

  function milestone(event) {
    const date = (event.approx ? "c. " : "") + years([event.year, event.end]);
    return `<li><span class="canon-date">${date}</span>
      <div><h4>${tr(event.heading)}</h4><p>${tr(event)}</p>${citations(event)}</div></li>`;
  }

  function teaching(item) {
    return `<section class="canon-case" id="${item.id}">
      <h4>${tr(item.heading)}</h4>
      <p>${out(item.passage.url, tr(item.passage))} ${tr(item)}</p>
      <dl>
        ${item.views.map((view) => `<div><dt>${tr(view.heading)}</dt><dd>${tr(view)}</dd></div>`).join("")}
      </dl>
      ${citations(item)}
    </section>`;
  }

  function html() {
    const { overview, books, passages, doctrine, events } = research();
    const requested = Site.params().get("book");
    const key = includes(requested) ? requested : null;
    return `<section class="block canon">
      <h1>${T("Books and authors", "Livros e autores")}</h1>
      ${subviews(true, key)}
      <div class="canon-grid canon-intro">
        <div><h2>${tr(overview.heading)}</h2><p>${tr(overview)}</p>${citations(overview)}</div>
        <div>
          ${comparison()}
          <a class="canon-doctrine-link" href="#doctrine">${tr(doctrine.heading)} ↓</a>
        </div>
        <a class="canon-skip" href="#canon-history">${T("Jump to the history", "Ir para a história")} ↓</a>
      </div>
      <div class="canon-grid canon-body">
        <div>
          <h3>${T("Seven disputed books", "Sete livros em disputa")}</h3>
          <p>${T("Most were written before Jesus was born. Wisdom could fall on either side of his birth. The date for Baruch covers chapters 1–5, and later editing is possible.", "A maioria foi escrita antes do nascimento de Jesus. Sabedoria pode ser anterior ou posterior a ele. A data de Baruc vale para os capítulos 1–5, com possíveis revisões posteriores.")}</p>
          <div class="canon-dated canon-labels"><span>${T("Book", "Livro")}</span><span>${T("Setting or voice", "Época ou voz")}</span><span>${T("Est. writing date", "Redação estimada")}</span></div>
          ${group(books, key)}
          <h3>${T("Two longer versions", "Duas versões mais longas")}</h3>
          <p>${T("Both lists include these books. The Catholic versions contain additional passages preserved in Greek.", "As duas listas incluem estes livros. As versões católicas trazem trechos adicionais preservados em grego.")}</p>
          ${group(passages, key)}
          <h3 id="doctrine">${tr(doctrine.heading)}</h3>
          <p>${tr(doctrine)}</p>
          ${citations(doctrine)}
          ${doctrine.cases.map(teaching).join("")}
        </div>
        <div>
          <h3 id="canon-history">${T("How the lists diverged", "Como as listas se diferenciaram")}</h3>
          <ol class="canon-history">${events.map(milestone).join("")}</ol>
        </div>
      </div>
    </section>`;
  }
  return { html, path, link };
})();
