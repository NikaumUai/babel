"use strict";
// Every place where the Hebrew or Greek names Sheol, Hades, Gehenna or Tartarus, in eleven Bibles.
// underworld-data.js holds the verses and underworld-chart.js the drawing. Both load on this page only.
const Underworld = (() => {
  const path = "/holy/translations/hell/every-place";
  const KINDS = ["Sheol", "Hades", "Gehenna", "Tartarus"];
  const HELL = ["helle", "hell", "inferno"];
  // db.history gives the year of the first publication. db.editions gives the year of the text in the archive.
  const FIRST = { Geneva1599: "geneva", DRC: "douay", KJV: "kjv", RV: "rv" };
  const FROM_LATIN = ["Wycliffe", "DRC"];
  const WEBSTER = "https://webstersdictionary1828.com/Dictionary/hell";
  const PRIBERAM = "https://dicionario.priberam.org/inferno";
  const DOUAY = "https://www.drbo.org/chapter/11002.htm";
  const SIRACH = "https://ebible.org/eng-kjv/SIR21.htm";
  const still = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
  const data = () => window.underworld;
  const places = () => data().places;
  const named = (word) => places().filter((p) => p.word === word);
  const bibles = () => [
    "VulgClementine",
    ...series().filter((ed) => data().editions.includes(ed)),
  ];
  const count = (ed) =>
    places().filter((p) => HELL.includes(p.read[ed][0])).length;
  const kind = (word) =>
    (pt && { Gehenna: "Geena", Tartarus: "Tártaro" }[word]) || word;
  const left = () => T("left out", "omitido");
  const called = (ed) =>
    ed === "VulgClementine"
      ? T("Clementine Vulgate", "Vulgata Clementina")
      : ed === "PorAlmeida1911"
        ? "Almeida"
        : E[ed][0];
  const small = (ed) =>
    ed === "VulgClementine"
      ? T("Vulgate", "Vulgata")
      : ed === "PorAlmeida1911"
        ? "Almeida"
        : compact(ed);
  const first = (ed) =>
    FIRST[ed] ? tr(db.history.find((e) => e.id === FIRST[ed]).date) : "";
  function printing(ed) {
    const year = E[ed][1];
    if (ed === "VulgClementine")
      return T(year + " edition", "edição de " + year);
    if (ed === "PorAlmeida1911")
      return T(year + " reprint", "reimpressão de " + year);
    return first(ed) ? T(" text of ", " texto de ") + year : year;
  }
  const dated = (ed) => first(ed) + (first(ed) && ",") + printing(ed);
  function reference(id) {
    const [book, c, v] = id.split(".");
    const name =
      book === "ps"
        ? T("Psalm", "Salmo")
        : tr(db["books-ot"][book] || db["books-nt"][book]);
    return `${name} ${c}:${v}`;
  }
  const printed = ([label, verse, start, end]) =>
    label ? verse.slice(start, end) : left();
  const source = (p) => [p.word, ...p.source];

  let selected = "song.8.6",
    hovered = null,
    row = 2,
    chart = null,
    front = 0,
    drawn = "",
    quiet = 0,
    height = 0,
    written = -Infinity,
    later,
    stop;
  const index = (id) => places().findIndex((p) => p.id === id);
  const shown = () => hovered ?? index(selected);

  function lead() {
    const n = (ed) => count(ed) || T("none", "nenhum");
    const all = T(
      `The Hebrew and Greek texts name Sheol, Hades, Gehenna or Tartarus in ${places().length} places.`,
      `Os textos hebraico e grego citam Sheol, Hades, Geena ou Tártaro em ${places().length} trechos.`,
    );
    return (
      all +
      " " +
      (seriesId === "pt"
        ? T(
            `The 1911 Almeida calls ${n("PorAlmeida1911")} of them “inferno”, Bíblia Livre ${n("PorBLivre")} and Bíblia NVA ${n("PorNVA")}. The word can also mean ${out(PRIBERAM, "the dwelling of the souls of the dead")}.`,
            `A Almeida de 1911 chama ${n("PorAlmeida1911")} deles de “inferno”, a Bíblia Livre ${n("PorBLivre")} e a Bíblia NVA ${n("PorNVA")}. A palavra também pode querer dizer ${out(PRIBERAM, "a habitação das almas dos mortos")}.`,
          )
        : T(
            `The King James calls ${n("KJV")} of them “hell”, the World English Bible ${n("WEB")}. The two Bibles made from the Latin have the most: Wycliffe ${n("Wycliffe")} and the Douay ${n("DRC")}, with more in other verses. “Hell” has also meant ${out(WEBSTER, "the place of all the dead")}.`,
            `A King James chama ${n("KJV")} deles de “hell” (inferno), a World English Bible ${n("WEB")}. As duas Bíblias feitas do latim têm mais: a de Wycliffe ${n("Wycliffe")} e a Douay ${n("DRC")}, fora os que trazem em outros versículos. “Hell” também já quis dizer ${out(WEBSTER, "o lugar de todos os mortos")}.`,
          ))
    );
  }

  // The words of one Bible as text: without JavaScript they are the chart, with it they stay for screen readers.
  function words(ed) {
    const found = new Map();
    for (const p of places()) {
      const word = p.read[ed][0] || left();
      if (!found.has(word)) found.set(word, new Map());
      found.get(word).set(p.word, (found.get(word).get(p.word) || 0) + 1);
    }
    const total = (kinds) => [...kinds.values()].reduce((a, b) => a + b);
    return [...found]
      .sort(([, a], [, b]) => total(b) - total(a))
      .map(
        ([word, kinds]) =>
          `<span lang="${E[ed][2]}">${word}</span> ${total(kinds)} (${[...kinds].map(([k, n]) => kind(k) + (kinds.size > 1 ? " " + n : "")).join(", ")})`,
      )
      .join(", ");
  }

  function rows() {
    return `<ol>
      <li class="bible"><div class="who"><strong>${T("Hebrew and Greek", "Hebraico e grego")}</strong></div>
        <span class="words">${KINDS.map((k) => `${kind(k)} ${named(k).length}`).join(", ")}</span></li>
      ${bibles()
        .map(
          (ed) => `<li class="bible" data-edition="${ed}"><div class="who">
          ${ed === "VulgClementine" ? "" : `<span class="total"><b class="hells">${count(ed)}</b> <i>${T("hells", "infernos")}</i></span>`}
          <strong class="full">${called(ed)}</strong><strong class="short" aria-hidden="true">${small(ed)}</strong>
          <span class="date">${first(ed) ? `${first(ed)}<span class="text">,${printing(ed)}</span>` : printing(ed)}</span>
          ${FROM_LATIN.includes(ed) ? `<span class="date">${T("from the Latin", "a partir do latim")}</span>` : ""}
        </div><span class="words">${words(ed)}</span></li>`,
        )
        .join("")}
    </ol>`;
  }

  function reader() {
    const step = (by, label, d) =>
      `<button type="button" class="step" data-step="${by}" aria-label="${label}"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="${d}"/></svg></button>`;
    return `<aside class="verse-panel" aria-label="${T("The chosen place", "O trecho escolhido")}">
      <div class="choice">
        ${BabelSelect.html("place", T("Choose a place", "Escolha um trecho"), selected, reference(selected))}
        ${step(-1, T("Previous place", "Trecho anterior"), "m10 4-4 4 4 4")}${step(1, T("Next place", "Próximo trecho"), "m6 4 4 4-4 4")}</div>
      <ul class="readings">${["source", ...bibles()]
        .map(
          (ed) =>
            `<li><button type="button" data-edition="${ed}" aria-pressed="false"><span>${ed === "source" ? "" : called(ed)}</span><b></b></button></li>`,
        )
        .join("")}</ul>
      <p class="origin"></p>
      <p class="verse" id="verse"></p>
      <a class="explore-link" id="references" href="/holy/connections">${T("Cross-references", "Referências cruzadas")} →</a>
      <p class="unseen" id="said" role="status"></p>
    </aside>`;
  }

  function notes() {
    const list = T(
      [
        'Sheol is the realm of the dead in Hebrew. Greek calls it Hades. Gehenna takes its name from the Valley of Hinnom. Hebrew verses that name the valley itself do not count. Tartarus appears once, inside a verb in 2 Peter 2:4. <a href="/holy">Sources for these words</a>.',
        "Every band has the same height. A word is as wide as the threads it holds, so its area follows its count.",
        "Wycliffe and the Douay were translated from the Latin, so the Latin comes first. Babel’s copy is an edition of 1946, not the text those translators had. The other Bibles follow the year of their first publication.",
        `“Hell” has also named the place of all the dead. ${out(WEBSTER, "Webster’s dictionary of 1828")} lists that sense and cites Sheol and Hades. ${out(DOUAY, "A note printed with the Douay")} says that “hell” in 1 Kings 2:6 is “the place and state of the dead”, not of damnation. One word for four does not prove a mistake.`,
        "Spellings and inflections of a word count together, such as <i>helle</i> and <i>hellis</i>, or <i>infernus</i> and <i>inferi</i>. Notes in the margin do not count.",
        "The 88 places stand in 86 verses. Psalm 49:14 and Hosea 13:14 use the word twice, marked a and b.",
        "The Greek is the SBL edition. Other Greek texts, such as the one behind the King James, also have Hades in 1 Corinthians 15:55. That verse is not among the 88. The 1911 Almeida has “inferno” there.",
        "Only Bibles archived in full are drawn. Babel has 25 of the 88 places in Tyndale and three in the 1681 and 1819 Almeida and in the 1828 Figueiredo.",
        `In the 66 books they share, the King James, Geneva, Revised Version, ASV and World English Bible have no “hell” outside the 88. Wycliffe and the Douay do. Books such as Sirach, which Protestant Bibles print apart as the Apocrypha or leave out, have more: see ${out(SIRACH, "Sirach 21:10 in the King James")}. Babel’s King James and Geneva files do not hold those books.`,
        `In 1 Kings 2:9 the archived Douay reads “grave”. ${out(DOUAY, "Another copy online")} reads “hell”.`,
      ],
      [
        'Sheol é o mundo dos mortos em hebraico. O grego o chama de Hades. Geena vem do nome do vale de Hinom. Os versículos hebraicos que citam o próprio vale não contam. Tártaro aparece uma vez, dentro de um verbo em 2 Pedro 2:4. <a href="/holy">Fontes sobre estas palavras</a>.',
        "Todas as faixas têm a mesma altura. A palavra tem a largura dos fios que reúne, então a área acompanha a contagem.",
        "A de Wycliffe e a Douay foram traduzidas do latim, por isso o latim vem primeiro. A cópia do Babel é uma edição de 1946, não o texto que esses tradutores tinham. As outras Bíblias seguem o ano da primeira publicação.",
        `“Hell” também já deu nome ao lugar de todos os mortos. O ${out(WEBSTER, "dicionário Webster de 1828")} registra esse sentido e cita Sheol e Hades. ${out(DOUAY, "Uma nota impressa com a Douay")} diz que “hell” em 1 Reis 2:6 é o lugar e o estado dos mortos, não o da condenação. Usar uma palavra para quatro não prova um erro.`,
        "Grafias e flexões de uma palavra contam juntas, como <i>helle</i> e <i>hellis</i>, ou <i>infernus</i> e <i>inferi</i>. As notas de margem não contam.",
        "Os 88 trechos estão em 86 versículos. Salmo 49:14 e Oseias 13:14 usam a palavra duas vezes, marcadas com a e b.",
        "O grego é o da edição da SBL. Outros textos gregos, como o que serviu à King James, também trazem Hades em 1 Coríntios 15:55. Esse versículo não está entre os 88. A Almeida de 1911 traz “inferno” ali.",
        "Só entram no desenho as Bíblias arquivadas por inteiro. O Babel tem 25 dos 88 trechos em Tyndale e três na Almeida de 1681 e 1819 e na Figueiredo de 1828.",
        `Nos 66 livros que têm em comum, a King James, a de Genebra, a Revised Version, a ASV e a World English Bible não trazem “hell” fora dos 88 trechos. A de Wycliffe e a Douay trazem. Livros como Eclesiástico, que as Bíblias protestantes imprimem à parte como apócrifos ou omitem, têm mais: veja ${out(SIRACH, "Eclesiástico 21:10 na King James")}. Os arquivos da King James e da de Genebra no Babel não têm esses livros.`,
        `Em 1 Reis 2:9, a Douay arquivada traz “grave”. ${out(DOUAY, "Outra cópia on-line")} traz “hell”.`,
      ],
    );
    return `<ul>${list.map((note) => `<li>${note}</li>`).join("")}</ul>`;
  }

  function table() {
    return `<div class="scroll" tabindex="0" role="region" aria-label="${T("All 88 places", "Os 88 trechos")}"><table class="every-place"><thead><tr>
      <th scope="col">${T("Place", "Trecho")}</th><th scope="col">${T("Source", "Original")}</th>
      ${bibles()
        .map((ed) => `<th scope="col">${called(ed)}</th>`)
        .join("")}</tr></thead><tbody>
      ${places()
        .map(
          (p) =>
            `<tr><th scope="row"><button type="button" class="link" data-place="${p.id}">${reference(p.id)}</button></th><td class="${p.word}">${kind(p.word)}</td>${bibles()
              .map(
                (ed) =>
                  `<td lang="${E[ed][2]}"${p.read[ed][0] ? "" : ` class="gone"`}>${printed(p.read[ed])}</td>`,
              )
              .join("")}</tr>`,
        )
        .join("")}</tbody></table></div>`;
  }

  function terms() {
    const free = T("Public domain", "Domínio público");
    const cc = (name, path) =>
      out("https://creativecommons.org/licenses/" + path, "CC " + name);
    const own = {
      SBLGNT: `${cc("BY 4.0", "by/4.0/")} · ${T("lemmas from MorphGNT", "lemas do MorphGNT")}, ${cc("BY-SA 3.0", "by-sa/3.0/")}`,
      Wycliffe: `${T("Wikisource contributors", "Colaboradores do Wikisource")}, ${cc("BY-SA 4.0", "by-sa/4.0/")}`,
      KJV: `© 2003–2023 CrossWire Bible Society, GPL · ${out("https://assets.cambridge.org/97805211/63347/copyright/9780521163347_copyright_info.pdf#page=1", T("Crown rights in the United Kingdom", "Direitos da Coroa no Reino Unido"))}`,
      PorAlmeida1911: T(
        "GPL, as marked by CrossWire",
        "GPL, segundo a CrossWire",
      ),
      PorBLivre: `© Diego Santos, Mario Sérgio e Marco Teles, ${cc("BY 3.0 Brasil", "by/3.0/br/")}`,
      PorNVA: cc("BY-SA 4.0", "by-sa/4.0/"),
    };
    return `<dl class="terms">${["WLC", "SBLGNT", ...bibles()]
      .map(
        (ed) =>
          `<div><dt>${editionLink(ed)}</dt><dd>${own[ed] || free}</dd></div>`,
      )
      .join("")}</dl>
      <p>${T("Babel found the words and marked them. The verses are the text of these files.", "O Babel localizou as palavras e as marcou. Os versículos são o texto destes arquivos.")}</p>`;
  }

  function html() {
    const heading = `<div class="book-heading"><h1>${T("How many hells are in your Bible?", "Quantos infernos há na sua Bíblia?")}</h1>
      <a href="/holy">← ${T("Hell in three passages", "O inferno em três passagens")}</a></div>`;
    if (!data())
      return `<section class="block underworld">${heading}<p class="lead" id="waiting" role="status">${T("Loading the verses…", "Carregando os versículos…")}</p></section>`;
    return `<section class="block underworld">${heading}
      <p class="lead">${lead()}</p>
      <div class="choices"><div class="group" role="group" aria-label="${T("Editions", "Edições")}">
        ${Object.entries(db.series)
          .map(([id, s]) => btn("series:" + id, tr(s.label), id === seriesId))
          .join("")}</div>
        <p class="small">${T("Compiled with AI assistance, not yet reviewed by a specialist.", "Levantamento feito com ajuda de IA, ainda sem revisão de especialista.")}</p></div>
      <div class="work"><figure>
        <figcaption>${T("Each thread follows the same verse from Bible to Bible. It does not mean that one Bible copied another.", "Cada fio acompanha o mesmo versículo de uma Bíblia a outra. Não quer dizer que uma copiou a outra.")}</figcaption>
        <div id="strands"${height ? ` style="min-height:${height}px"` : ""}>${rows()}</div>
      </figure>${reader()}</div>
      <details><summary>${T("Reading the chart", "Como ler o gráfico")}</summary>${notes()}</details>
      <details><summary>${T("All 88 places", "Os 88 trechos")}</summary>${table()}</details>
      <details><summary>${T("Editions and terms of use", "Edições e termos de uso")}</summary>${terms()}</details>
    </section>`;
  }

  function draw() {
    const box = $("#strands"),
      nodes = [...box.querySelectorAll(".bible")];
    const list = nodes.map((node) => {
      const ed = node.dataset.edition;
      return ed
        ? {
            node,
            word: (p) => p.read[ed][0] || "",
            label: (word) => word || left(),
          }
        : {
            node,
            source: true,
            word: (p) => p.word,
            name: kind,
            label: (word) =>
              ({
                Sheol: "שאול",
                Hades: "ᾅδης",
                Gehenna: "γέεννα",
                Tartarus: "ταρταρόω",
              })[word],
          };
    });
    box.classList.add("drawn");
    chart = Strands.draw(places(), list, box.clientWidth);
    height = chart.height;
    show();
  }

  function show() {
    const p = places()[shown()],
      nodes = [...document.querySelectorAll(".bible")],
      ed = nodes[row].dataset.edition;
    if (chart) Strands.mark(chart, shown(), row, reference(p.id));
    nodes.forEach((node, i) => node.classList.toggle("current", i === row));
    const field = $("#place");
    field.dataset.picked = p.id;
    if (field.getAttribute("aria-expanded") !== "true") field.value = reference(p.id);
    for (const button of document.querySelectorAll(".readings button")) {
      const own = button.dataset.edition === (ed || "source"),
        cell = p.read[button.dataset.edition];
      const [name, word] = button.children;
      button.setAttribute("aria-pressed", own);
      if (!cell) name.textContent = kind(p.word);
      word.textContent = printed(cell || source(p));
      word.className = p.word + (cell && !cell[0] ? " gone" : "");
      word.lang = cell
        ? E[button.dataset.edition][2]
        : p.word === "Sheol"
          ? "he"
          : "grc";
    }
    const [label, text, start, end, other] = ed ? p.read[ed] : source(p),
      code = ed || (p.word === "Sheol" ? "WLC" : "SBLGNT"),
      verse = $("#verse");
    $(".origin").innerHTML =
      out(sourceURL(code), ed ? `${called(ed)} · ${dated(ed)}` : E[code][0]) +
      (other ? ` <span>${other}</span>` : "");
    verse.lang = E[code][2];
    verse.dir = code === "WLC" ? "rtl" : "ltr";
    verse.replaceChildren(label ? text.slice(0, start) : text);
    if (label) {
      const mark = document.createElement("mark");
      mark.className = p.word;
      mark.textContent = text.slice(start, end);
      verse.append(mark, text.slice(end));
      // The panel is low on a phone. Keep the marked word in view.
      verse.scrollTop =
        mark.offsetTop - (verse.clientHeight - mark.offsetHeight) / 2;
    }
    const [book, c, v] = p.id.split(".");
    $("#references").href = Site.map(book, c, parseInt(v));
    const thread = $("#thread");
    if (!thread) return;
    thread.setAttribute("aria-valuenow", shown() + 1);
    thread.setAttribute(
      "aria-valuetext",
      `${reference(p.id)}, ${kind(p.word)}. ` +
        bibles()
          .map((b) => `${called(b)}: ${p.read[b][0] || left()}`)
          .join(". "),
    );
  }

  function choose(i, say) {
    const all = places();
    selected = all[(i + all.length) % all.length].id;
    hovered = null;
    show();
    if (say) {
      const word = $(".readings [aria-pressed=true]");
      $("#said").textContent =
        `${reference(selected)}. ${word.textContent}`;
    }
    if (!Site.local) address();
  }

  // Safari refuses more than 100 address changes in 10 seconds, and a held key asks for more.
  function address() {
    clearTimeout(later);
    const wait = written + 150 - performance.now();
    if (wait > 0) {
      later = setTimeout(address, wait);
      return;
    }
    written = performance.now();
    const url = new URL(location.href);
    url.searchParams.set("place", selected);
    history.replaceState(history.state, "", url);
    Site.remember?.();
  }

  // Scrolling moves the reading from the first translation to the last.
  function follow() {
    if (hovered !== null || performance.now() < quiet) return;
    const box = $("#strands").getBoundingClientRect(),
      hidden = innerWidth > 1120 ? 0 : $(".verse-panel").offsetHeight;
    const part = Math.min(
      1,
      Math.max(0, -box.top / Math.max(1, box.height - innerHeight + hidden)),
    );
    const next = 2 + Math.round(part * (chart.rows.length - 3));
    if (next === row) return;
    row = next;
    show();
  }

  // One front runs down through the threads and waits at the edge of the screen for the reader.
  function pour(signal) {
    const box = $("#strands"),
      list = box.querySelector("ol");
    let last = 0,
      frame = 0;
    const paint = (now) => {
      frame = 0;
      if (signal.aborted) return;
      const top = box.getBoundingClientRect().top,
        goal = still() ? height : Math.min(height, innerHeight - top);
      const step = last ? Math.min(50, now - last) * 0.75 : 0;
      front = still()
        ? height
        : Math.max(front, Math.min(goal, Math.max(front, -top) + step));
      last = now;
      const all = front >= height;
      list.style.clipPath = all
        ? ""
        : `inset(0 -40px ${height - front}px -40px)`;
      box.dataset.poured = all ? "all" : front < goal ? "" : "seen";
      if (front < goal) frame = requestAnimationFrame(paint);
      else last = 0;
    };
    const wake = () => {
      if (front < height || !box.dataset.poured)
        frame ||= requestAnimationFrame(paint);
    };
    if (still()) paint(0);
    else wake();
    return wake;
  }

  function start(signal) {
    const box = $("#strands");
    box.insertAdjacentHTML(
      "beforeend",
      `<div id="thread" role="slider" tabindex="0" aria-label="${T("Follow one place through the Bibles", "Acompanhe um trecho pelas Bíblias")}" aria-valuemin="1" aria-valuemax="${places().length}"></div>`,
    );
    draw();
    const wake = pour(signal);
    follow();
    const thread = $("#thread");
    const at = (e) => {
      const area = thread.getBoundingClientRect();
      const found = Strands.hit(
        chart,
        e.clientX - area.left,
        e.clientY - area.top,
      );
      return found.far > 40 ? null : found;
    };
    const leave = () => {
      if (hovered === null) return;
      hovered = null;
      show();
      follow();
    };
    let touch = null;
    const listen = (target, names, act, options) =>
      names
        .split(" ")
        .forEach((name) =>
          target.addEventListener(name, act, { signal, ...options }),
        );
    listen(thread, "pointerdown", (e) => {
      touch = e.pointerType === "touch" ? [e.clientX, e.clientY] : null;
    });
    listen(thread, "pointermove", (e) => {
      // A finger that moves down is scrolling the page. One that moves across is reading threads.
      if (
        touch &&
        Math.abs(e.clientX - touch[0]) < 6 + Math.abs(e.clientY - touch[1])
      )
        return;
      const found = at(e);
      if (!found) return leave();
      if (found.place === hovered && found.row === row) return;
      ({ place: hovered, row } = found);
      show();
    });
    listen(thread, "pointerup", (e) => {
      if (touch && hovered !== null) choose(hovered);
      if (e.pointerType === "touch") quiet = performance.now() + 400;
    });
    listen(thread, "pointerleave pointercancel", leave);
    listen(thread, "click", (e) => {
      const found = at(e);
      if (!found) return;
      row = found.row;
      choose(found.place);
    });
    listen(thread, "keydown", (e) => {
      const last = places().length - 1,
        by = {
          ArrowRight: 1,
          ArrowUp: 1,
          ArrowLeft: -1,
          ArrowDown: -1,
          PageUp: 10,
          PageDown: -10,
          Home: -last,
          End: last,
        }[e.key];
      if (!by || e.metaKey || e.ctrlKey || e.altKey) return;
      e.preventDefault();
      choose(Math.min(last, Math.max(0, shown() + by)));
    });
    BabelSelect.bind("place", T, id => choose(index(id), true),
      Object.fromEntries(places().map(p => [p.id, reference(p.id)])),
      { aliases: id => [id, kind(places()[index(id)].word)].join("|") },
    );
    listen($(".underworld"), "click", (e) => {
      const button = e.target.closest("button");
      if (button?.dataset.step)
        choose(index(selected) + Number(button.dataset.step), true);
      if (button?.dataset.place) {
        choose(index(button.dataset.place), true);
        $(".work").scrollIntoView({ behavior: still() ? "auto" : "smooth" });
      }
      if (button?.dataset.edition) read(button.dataset.edition);
    });
    listen(
      window,
      "scroll",
      () => {
        wake();
        follow();
      },
      { passive: true },
    );
    let width = box.clientWidth;
    const resize = () => {
      if (signal.aborted) return;
      if (box.clientWidth !== width) {
        width = box.clientWidth;
        const part = front / height;
        draw();
        front = part * height;
      }
      wake();
      follow();
    };
    const watch = new ResizeObserver(() => requestAnimationFrame(resize));
    watch.observe(document.documentElement);
    watch.observe(box);
    signal.addEventListener("abort", () => watch.disconnect());
  }

  // Choosing a Bible in the list scrolls to its band.
  function read(ed) {
    const nodes = [...document.querySelectorAll(".bible")];
    row = nodes.findIndex((node) => (node.dataset.edition || "source") === ed);
    show();
    const { y, height: tall } = chart.rows[row];
    const top =
      $("#strands").getBoundingClientRect().top +
      scrollY +
      y -
      (innerHeight - tall) / 2;
    quiet = performance.now() + 1200;
    scrollTo({
      top: Math.max(Math.min(scrollY, 40), top),
      behavior: still() ? "auto" : "smooth",
    });
  }

  const FONTS = [
    ["640 60px Source", "hell"],
    ["600 13px Inter", "88"],
    ['640 60px "Babel Manuscripts"', "שאול"],
    ['640 60px "Babel Manuscripts"', "γέεννα"],
    ['640 60px "Babel Manuscripts"', "ᾅ"],
  ];
  async function bind() {
    stop?.abort();
    clearTimeout(later);
    chart = null;
    hovered = null;
    if (!$(".underworld")) return;
    stop = new AbortController();
    const { signal } = stop;
    // The page brings both files with it. A link from another page brings neither.
    const files = [];
    if (!data()) files.push("underworld-data");
    if (typeof Strands === "undefined") files.push("underworld-chart");
    try {
      if (files.length) {
        await Promise.all(files.map(ConnectionMap.load));
        if (signal.aborted) return;
        $(".underworld").outerHTML = Site.resources(html());
      }
    } catch {
      if (signal.aborted) return;
      // With the verses here and no drawing, the list of words stays. The panel needs the drawing.
      const waiting = $("#waiting");
      $(".verse-panel")?.remove();
      // An unknown action renders the page again, and that asks for the files again.
      (waiting || $(".underworld figcaption")).innerHTML =
        (waiting
          ? T("The verses did not load. ", "Os versículos não carregaram. ")
          : T("The chart did not load. ", "O gráfico não carregou. ")) +
        `<button type="button" class="link" data-act="underworld">${T("Try again", "Tentar de novo")}</button>`;
      return;
    }
    // Reset before show() reads the row. The series have different lengths.
    if (drawn !== seriesId) {
      front = 0;
      row = 2;
      quiet = 0;
      drawn = seriesId;
    }
    const asked = Site.params().get("place");
    if (index(asked) >= 0) selected = asked;
    show();
    // The width of a letter is known only when its font is here.
    if (!FONTS.every(([font, text]) => document.fonts.check(font, text)))
      await Promise.allSettled(
        FONTS.map(([font, text]) => document.fonts.load(font, text)),
      );
    if (!signal.aborted) start(signal);
  }
  return { path, html, bind };
})();
