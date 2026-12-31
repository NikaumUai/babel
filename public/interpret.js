"use strict";
const Interpret = (() => {
  const fold = (s) =>
    s
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9]+/g, " ")
      .trim();
  const book = (k) => db["books-ot"][k] || db["books-nt"][k];
  const link = (ref) => Site.verse(ref);
  const label = (s, lang = pt ? "pt" : "en") => {
    const [k, c, v] = s.split(".");
    return book(k)[lang] + " " + c + ":" + v;
  };
  function html() {
    const hint = T("Matthew 2:15 or a phrase", "Mateus 2,15 ou uma frase");
    return `<section class="block interpret"><h1>${T("Bible cross-references", "Referências cruzadas")}</h1>
${subviews(false)}
<input type="search" placeholder="${hint}" aria-label="${hint}" id="quote-search" disabled>
<div id="found" aria-live="polite"></div>
<div class="part-links">${db.interpretations.cases.map((x) => `<a href="${link(x.refs[0])}">${label(x.refs[0])}${x.name ? " · " + tr(x.name) : ""}</a>`).join("")}</div>
<div id="reading">${T("Loading…", "Carregando…")}</div></section>`;
  }

  async function bind() {
    const field = $("#quote-search"),
      reading = $("#reading"),
      found = $("#found"),
      ed = pt ? "PorBLivre" : "KJV";
    try {
      await Promise.all([
        ConnectionMap.load("verse-index"),
        ConnectionMap.load("reader-" + ed),
      ]);
    } catch {
      reading.textContent = T(
        "Could not load this edition.",
        "Não foi possível carregar esta edição.",
      );
      return;
    }
    if (!field.isConnected) return;
    const { order, starts, bookStart, chapters } = window.verseIndex;
    const lines = window["reader" + ed];
    const refAt = (ch, n) =>
      [
        order[chapters[ch]],
        ch - bookStart[chapters[ch]] + 1,
        n - starts[ch] + 1,
      ].join(".");
    function coord(s) {
      const [k, c, v] = s.split("."),
        b = order.indexOf(k),
        ch = bookStart[b] + Number(c) - 1,
        n = starts[ch] + Number(v) - 1;
      return b >= 0 &&
        chapters[ch] === b &&
        n >= starts[ch] &&
        n < (starts[ch + 1] ?? lines.length) &&
        refAt(ch, n) === s
        ? n
        : -1;
    }
    const req = Site.parts().slice(1).join(".") || Site.params().get("verse");
    const ref = req || "matt.2.15";
    const index = coord(ref);
    field.disabled = false;
    const names = order.map((k) => [k, fold(book(k).en), fold(book(k).pt)]);
    let corpus;
    field.oninput = () => {
      const typed = field.value,
        q = fold(typed);
      found.replaceChildren();
      if (!q) return;
      const result = (s, n) => {
        const a = document.createElement("a");
        a.href = link(s);
        a.textContent = label(s) + " · " + lines[n].slice(0, 125);
        a.onclick = () => {
          field.value = "";
          found.replaceChildren();
        };
        found.append(a);
      };
      const m = typed.match(/^\s*(.+?)\s*(\d+)\s*[:,.]\s*(\d+)\s*$/);
      if (m) {
        const b = names.findIndex((ns) => ns.includes(fold(m[1])));
        const s = [order[b], +m[2], +m[3]].join(".");
        if (coord(s) >= 0) result(s, coord(s));
      } else {
        corpus ??= lines.map(fold);
        let ch = 0;
        for (let n = 0; n < lines.length; n++) {
          if (!corpus[n].includes(q)) continue;
          while (starts[ch + 1] <= n) ch++;
          if (found.children.length === 12) {
            found.append(
              T(
                "More matches. Add words to narrow the results.",
                "Mais resultados. Digite mais palavras para refinar.",
              ),
            );
            break;
          }
          result(refAt(ch, n), n);
        }
      }
      if (!found.children.length)
        found.textContent = T(
          "No match in this edition.",
          "Nenhum resultado nesta edição.",
        );
    };
    field.onkeydown = (e) => {
      if (e.key === "Enter") found.querySelector("a")?.click();
      if (e.key === "Escape") found.replaceChildren();
    };
    if (index < 0) {
      reading.textContent = T(
        "Unknown verse. Try a reference above.",
        "Versículo desconhecido. Tente uma referência acima.",
      );
      return;
    }
    reading.innerHTML = article(ref, ed);
    reading.querySelector("blockquote").textContent =
      lines[index] ||
      T("No separate verse here.", "Sem versículo separado aqui.");
    // The offline page keeps its route in history.state, which a fragment would drop.
    for (const a of reading.querySelectorAll('a[href^="#"]'))
      a.onclick = (e) => {
        e.preventDefault();
        document.getElementById(a.hash.slice(1)).scrollIntoView();
      };
  }
  function article(ref, ed, line = "") {
    const item = db.interpretations.cases.find((x) => x.refs.includes(ref));
    const other = item?.refs.find((k) => k !== ref);
    const passage = `<article><h2>${label(ref)}</h2><blockquote>${line}</blockquote>
<p>${out(sourceURL(ed), pt ? "Bíblia Livre" : "King James Version")}</p>
<div class="part-links">${other ? `<a href="${link(other)}">${T("Compare", "Compare com")} ${label(other)}</a>` : ""}<a href="${Site.map(...ref.split("."), other?.split(".")[0]).replaceAll("&", "&amp;")}">${T("Cross-references", "Referências cruzadas")}</a><a href="/holy/authors/${ref.split(".")[0]}">${T("Authorship", "Autoria")}</a></div></article>`;
    if (item && !item.thread) return passage + study(item);
    return `${passage}
<section><h2>${T("Interpretations", "Interpretações")}</h2>
${
  item
    ? `<div id="answers">${item.answers.map((a) => `<article><p>${tr(a)}</p></article>`).join("")}</div>
<details class="citations"><summary>${T("Sources", "Fontes")}</summary><p>${T("Adapted from Biblical Hermeneutics. Net votes on 25 Dec 2026.", "Adaptações de Biblical Hermeneutics. Votos líquidos em 25 dez. 2026.")}</p>
<ol>${item.answers.map((a) => `<li>${out(a.url, a.name)} · +${a.score} · ${out("https://creativecommons.org/licenses/by-sa/" + a.license.slice(-3) + "/", a.license)}</li>`).join("")}</ol>
${out(item.thread, T("Discussion", "Debate"))}</details>`
    : `<p>${T("No answers reviewed here yet.", "Ainda não há respostas revisadas aqui.")}</p>${out("https://hermeneutics.stackexchange.com/search?q=" + encodeURIComponent(label(ref, "en")), T("Search Biblical Hermeneutics", "Pesquisar no Biblical Hermeneutics"))}`
}</section>`;
  }
  function study(item) {
    const verses = (s) => (pt ? s.replaceAll(":", ",") : s);
    const table = (g) =>
      `<table><caption>${tr(g.title)}</caption><thead><tr><td></td>${g.columns.map((c) => `<th scope="col">${tr(c.name)} <small>${verses(c.verses)}</small></th>`).join("")}</tr></thead>
<tbody>${item.rows.map((r, i) => `<tr><th scope="row">${tr(r)}</th>${g.columns.map((c) => `<td>${tr(c.cells[i])}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
    const links = (sources) => sources.map((s) => out(s.url, tr(s.title))).join(" · ");
    const turn = (t) =>
      `<li><p class="voice"><strong>${tr(t.who)}</strong>${t.when ? " · " + tr(t.when) : ""}</p>
<h4>${tr(t.claim)}</h4>
${t.setting ? `<p class="setting"><b>${T("The problem of the day:", "O problema da época:")}</b> ${tr(t.setting)} <small>${links(t.setting.sources)}</small></p>` : ""}
<details><summary>${T("Follow the reasoning", "Siga o raciocínio")}</summary><ol>${t.path.map((s) => `<li>${tr(s)}</li>`).join("")}</ol>
${t.word ? `<p class="cite"><a href="#lost-word">${T("See the Greek word for “lost”", "Veja a palavra grega para “perdido”")} ↑</a></p>` : ""}
<p class="cite">${links(t.sources)}</p>
${t.note ? `<p class="note"><b>${T("Our note:", "Nota do guia:")}</b> ${tr(t.note)}</p>` : ""}</details></li>`;
    const dispute = (d, i) =>
      `<section class="dispute" id="question-${i + 1}"><h3>${i + 1}. ${tr(d.question)}</h3>
${d.intro.map((s) => `<p>${tr(s)}</p>`).join("")}
<h4>${T("Words to know", "Palavras para conhecer")}</h4>
<dl class="terms">${d.terms.map((w) => `<div><dt>${tr(w.term)}</dt><dd>${tr(w.meaning)}</dd></div>`).join("")}</dl>
<h4>${T("Read in the Bible", "Leia na Bíblia")}</h4>
<div class="part-links">${d.read.map((ref) => `<a href="${link(ref)}">${verses(label(ref))}</a>`).join("")}</div>
<h4>${T("The voices", "As vozes")}</h4>
<ol class="turns">${d.turns.map(turn).join("")}</ol>
<div class="review"><h4>${T("In short", "Em resumo")}</h4><p>${tr(d.rest)}</p>
<h4>${T("To think about", "Para pensar")}</h4><ul>${d.ask.map((q) => `<li>${tr(q)}</li>`).join("")}</ul></div></section>`;
    const parts = [
      ["story", T("The story", "A história")],
      ["world", T("The world of the story", "O mundo da história")],
      ["compare", T("Four losses side by side", "Quatro perdas lado a lado")],
      ["lost-word", T("The word “lost”", "A palavra “perdido”")],
    ];
    const heading = (n) => `<h2 id="${parts[n][0]}">${parts[n][1]}</h2>`;
    return `<section class="study"><h2>${tr(item.question)}</h2><p>${tr(item.lead)}</p>
<div class="contents" role="navigation" aria-label="${T("In this guide", "Neste guia")}"><ul>${parts.map(([id, name]) => `<li><a href="#${id}">${name}</a></li>`).join("")}</ul>
<ol>${item.debate.map((d, i) => `<li><a href="#question-${i + 1}">${tr(d.question)}</a></li>`).join("")}</ol></div>
${heading(0)}
${item.story.map((s) => `<p>${tr(s)}</p>`).join("")}
${heading(1)}
${item.world.map((w) => `<p>${tr(w)} <small>${links(w.sources)}</small></p>`).join("")}
${heading(2)}
<p>${tr(item.compare)}</p>
<div class="study-groups">${item.groups.map(table).join("")}</div>
${heading(3)}
${item.word.text.map((w) => `<p>${tr(w)}</p>`).join("")}
<p class="cite">${links(item.word.sources)}</p>
<h2>${T("Four questions", "Quatro perguntas")}</h2>
<p>${T("Each voice gives its answer in one line. Open the reasoning when you want to see how the author got there. Comments from this guide are labeled “Our note”.", "Cada voz dá sua resposta em uma linha. Abra o raciocínio quando quiser ver como o autor chegou até ela. Os comentários deste guia aparecem como “Nota do guia”.")}</p>
${item.debate.map(dispute).join("")}
<h2>${T("Join the discussion", "Entre na discussão")}</h2>
<p>${T("Readers discuss this passage on Biblical Hermeneutics, a forum where anyone can answer. The answers there are open to debate, so check the reasons each one gives.", "Leitores discutem esta passagem no Biblical Hermeneutics, um fórum em inglês onde qualquer pessoa pode responder. As respostas ali estão abertas ao debate, então confira as razões que cada uma apresenta.")}</p>
<ul class="discussions">${item.discussions.map((s) => `<li>${out(s.url, tr(s.title))}</li>`).join("")}</ul></section>`;
  }
  return { html, bind, article };
})();
