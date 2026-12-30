"use strict";

// One verse of Romans, Galatians or Ephesians, word by word: what the early copies agree on, and what a translation keeps.
const Words = (() => {
  const letters = {
    romans: ["Romans", "Romanos"],
    galatians: ["Galatians", "Gálatas"],
    ephesians: ["Ephesians", "Efésios"],
  };
  const bibles = [
    ["King James, 1769 text", "King James, texto de 1769"],
    ["Young, 1862", "Young, 1862"],
    ["Berean, 2022", "Berean, 2022"],
    ["Almeida, 1911", "Almeida, 1911"],
  ];
  const editions = [
    [1, "the Greek behind the King James", "o grego por trás da King James"],
    [2, "the Byzantine edition of 2018", "a edição bizantina de 2018"],
    [4, "Westcott and Hort, 1881", "Westcott e Hort, 1881"],
  ];
  const known = (key) => Object.hasOwn(letters, key);
  const path = (key) => "/holy/manuscripts/" + key;
  const facts = () => window.wordsIndex;
  const current = () => Site.parts()[1];
  const name = (key) => T(...letters[key]);
  const number = (n, digits = 1) =>
    n.toLocaleString(T("en-US", "pt-BR"), { maximumFractionDigits: digits });
  const states = () => [
    T("Secure", "Seguras"),
    T("Open", "Abertas"),
    T("Disputed", "Disputadas"),
    T("Too few copies", "Poucas cópias"),
  ];
  const keys = ["secure", "open", "disputed", "few"];
  const hidden = (i) => number(facts().hidden[i]);
  const esc = (s) =>
    String(s)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll('"', "&quot;");
  const gloss = (text) =>
    !text
      ? ""
      : text === "~"
        ? T("(another form of the same word)", "(outra forma da mesma palavra)")
        : `“${esc(text)}”`;
  let data, chosen;

  function place(key) {
    const q = Site.params();
    const lengths = facts().letters[key].lengths;
    const start = { romans: [5, 1], galatians: [2, 20], ephesians: [1, 1] }[key];
    const chapter = Number(q.get("chapter")) || start[0];
    if (!lengths[chapter - 1]) return start;
    const verse = Number(q.get("verse")) || (q.has("chapter") ? 1 : start[1]);
    return [chapter, verse > lengths[chapter - 1] ? 1 : verse];
  }
  const link = (key, chapter, verse) =>
    `${path(key)}?chapter=${chapter}&verse=${verse}`;

  const report = "https://github.com/Tokens4Humanity/babel/issues/new?template=reading.md";

  function tabs(active) {
    return Object.keys(letters)
      .map((key) => tabLink(path(key), "words", name(key), key === active))
      .join("");
  }

  function divided(key) {
    return facts()
      .letters[key].divided.map((row) => {
        const [chapter, verse, , greek, reading, en, br, baseEn, baseBr, votes, of] = row;
        const added = reading.startsWith("+");
        const label = T(en, br),
          base = T(baseEn, baseBr);
        const words = !reading
          ? T("leave this word out", "omitem esta palavra")
          : added
            ? T("add after it", "acrescentam depois dela")
            : T("have", "trazem");
        const shown = reading
          ? ` <span lang="grc">${reading.replace("+", "")}</span> ${gloss(label)}`
          : "";
        return `<li><a href="${link(key, chapter, verse)}">${name(key)} ${chapter}:${verse}</a>
          <span><span lang="grc">${greek}</span> ${gloss(base)}</span>
          <span>${T(`${votes} of ${of} early copies`, `${votes} de ${of} cópias antigas`)} ${words}${shown}</span></li>`;
      })
      .join("");
  }

  function html() {
    const key = current(),
      f = facts(),
      own = f.letters[key];
    const range = (r, d = 1) =>
      `${number(r[0], d)}% (${number(r[1], d)} ${T("to", "a")} ${number(r[2], d)})`;
    return `<section class="block words-page">
      <h1>${T(`How secure is each word of ${name(key)}?`, `Quão segura é cada palavra de ${name(key)}?`)}</h1>
      <p class="lead">${T(
        `The early Greek copies agree on about ${number(own.shares.secure[0], 0)} of every 100 words. They split over about ${number(own.shares.disputed[0], 0)} in a way that can change the meaning.`,
        `As cópias gregas antigas concordam em cerca de ${number(own.shares.secure[0], 0)} de cada 100 palavras. Em cerca de ${number(own.shares.disputed[0], 0)}, elas se dividem de um modo que pode mudar o sentido.`,
      )}</p>
      <p>${T(
        "If you preach, teach, translate or argue from a single word, look it up first. You will see which copies support it, and which other Greek words a Bible translates the same way.",
        "Se você prega, ensina, traduz ou argumenta a partir de uma só palavra, consulte-a antes. Você verá que cópias a apoiam e que outras palavras gregas uma Bíblia traduz do mesmo jeito.",
      )}</p>
      <p class="small">${T(
        `No person who reads Greek has checked these labels yet. If one looks wrong, <a href="${report}" target="_blank" rel="noopener">report it on GitHub</a> with the verse and the word.`,
        `Nenhuma pessoa que lê grego conferiu estas legendas ainda. Se alguma parecer errada, <a href="${report}" target="_blank" rel="noopener">avise no GitHub</a>, com o versículo e a palavra.`,
      )}</p>
      <div class="words-pick">
        <label>${T("Chapter", "Capítulo")} <select id="words-chapter">${own.lengths.map((_, i) => `<option>${i + 1}</option>`).join("")}</select></label>
        <label>${T("Verse", "Versículo")} <select id="words-verse"></select></label>
        <a id="words-back" href="${path(key)}">← ${T("Previous", "Anterior")}</a>
        <a id="words-next" href="${path(key)}">${T("Next", "Próximo")} →</a>
      </div>
      <div id="words-body" aria-busy="true">${T("Choose a verse to see its words.", "Escolha um versículo para ver as palavras.")}</div>
      <h2>${T(`Where the early copies of ${name(key)} are most divided`, `Onde as cópias antigas de ${name(key)} mais divergem`)}</h2>
      <ul class="words-divided">${divided(key)}</ul>
      <h2>${T(`All ${number(own.words)} words of ${name(key)}`, `As ${number(own.words)} palavras de ${name(key)}`)}</h2>
      <table class="words-shares"><thead><tr><th>${T("Early copies, to AD 900", "Cópias antigas, até 900 DC")}</th><th>${T("Share of words", "Parcela das palavras")}</th></tr></thead><tbody>
        <tr><td><b class="words-key secure">${states()[0]}</b> ${T("No two independent early copies share a different reading.", "Nenhuma leitura diferente aparece em duas cópias antigas independentes.")}</td><td>${range(own.shares.secure)}</td></tr>
        <tr><td><b class="words-key open">${states()[1]}</b> ${T("They differ in spelling, order, a small word or a shade.", "Diferem na grafia, na ordem, em uma palavra pequena ou em um matiz.")}</td><td>${range(own.shares.open)}</td></tr>
        <tr><td><b class="words-key disputed">${states()[2]}</b> ${T("They differ in a word that can change the meaning.", "Diferem em uma palavra que pode mudar o sentido.")}</td><td>${range(own.shares.disputed)}</td></tr>
      </tbody></table>
      <p class="small">${T(
        `If one early copy alone is enough to raise a doubt, ${number(own.strict.secure)}% of the words are secure and ${number(own.strict.disputed)}% are disputed. Most of those doubts rest on a single copy.`,
        `Se uma única cópia antiga basta para levantar dúvida, ${number(own.strict.secure)}% das palavras são seguras e ${number(own.strict.disputed)}% são disputadas. A maioria dessas dúvidas se apoia em uma só cópia.`,
      )}</p>
      <h2>${T("Did copying or translation change the text more?", "O que mudou mais o texto, a cópia ou a tradução?")}</h2>
      <p>${T(
        `Translation, by about ten times. Measured against the oldest manuscript instead of the modern edition, by between four and five times. A typical Greek copy from the 12th century or later differs from the modern edition in ${range(f.copy)} of its nouns, verbs, adjectives and adverbs. In a typical translation, a careful reader could not tell which Greek word stood there for about ${range(f.translation)}. If the error of our program differs from one Bible to another, the range widens to ${number(f.wide[0], 0)}% to ${number(f.wide[1], 0)}%.`,
        `A tradução, cerca de dez vezes mais. Se a régua for o manuscrito mais antigo, e não a edição moderna, de quatro a cinco vezes mais. Uma cópia grega típica do século XII ou posterior difere da edição moderna em ${range(f.copy)} dos substantivos, verbos, adjetivos e advérbios. Em uma tradução típica, um leitor atento não saberia dizer que palavra grega estava ali em cerca de ${range(f.translation)} dos casos. Se o erro do nosso programa varia de uma Bíblia para outra, a faixa vai de ${number(f.wide[0], 0)}% a ${number(f.wide[1], 0)}%.`,
      )}</p>
      <p>${T(
        `A blurred word is not a mistake. Greek has two words for “know” and English has one. When the Berean Bible uses a word that the King James lacks, the two Bibles rest on different Greek only ${number(f.bibles[0])}% of the time.`,
        `Uma distinção perdida não é um erro. O grego tem dois verbos para “saber” e o inglês tem um. Quando a Berean Bible usa uma palavra que falta na King James, só em ${number(f.bibles[0])}% dos casos as duas partem de um grego diferente.`,
      )}</p>
      <details class="words-notes"><summary>${T("How to read this page, its limits and its sources", "Como ler esta página, limites e fontes")}</summary>
      <p>${T(
        "The Greek in large type is the SBL Greek New Testament of 2010. It serves as a ruler, not as the original. Copies count by their first hand. Letters supplied by an editor count as lost. Codex Augiensis and Codex Boernerianus share a source, so they count as one copy. A word needs three early copies before it is rated. The edition leaves out Romans 16:25–27, so those verses are missing here.",
        "O grego em letras grandes é o SBL Greek New Testament de 2010. Ele serve de régua, não de original. Vale a primeira mão de cada cópia. Letras supridas por editores contam como perdidas. O Codex Augiensis e o Codex Boernerianus têm uma fonte comum e contam como uma só cópia. Uma palavra precisa de três cópias antigas para ser avaliada. A edição omite Romanos 16:25–27, e por isso esses versículos faltam aqui.",
      )}</p>
      <p>${T(
        "“Secure” means that the early copies agree. It does not mean that the word is true, or that nothing changed before the oldest copy, from about AD 200. These are three letters of the Christian New Testament. The result does not carry over to the Hebrew Bible, the Quran or any other scripture.",
        "“Segura” quer dizer que as cópias antigas concordam. Não quer dizer que a palavra seja verdadeira, nem que nada mudou antes da cópia mais antiga, de cerca de 200 DC. São três cartas do Novo Testamento cristão. O resultado não vale para a Bíblia hebraica, o Alcorão ou outra escritura.",
      )}</p>
      <p>${T(
        "A program compared the copies and the translations, so some words are sorted wrongly. 200 of its decisions were reread one by one, and 63 disputes between words that sounded alike. The verdicts are published. No person did this rereading, and no person who reads Greek has checked it yet. English and Portuguese labels are aids, not translations. Portuguese labels appear only where one was written for this site.",
        "Um programa comparou as cópias e as traduções, e por isso algumas palavras estão mal classificadas. 200 decisões foram relidas, uma a uma, além de 63 disputas entre palavras que soavam iguais. Os vereditos estão publicados. Nenhuma pessoa fez essa releitura, e nenhuma pessoa que lê grego a conferiu ainda. As legendas em inglês e português ajudam, mas não são traduções. As legendas em português só aparecem onde foram escritas para este site.",
      )}</p>
      <p>${T(
        `Each translation was matched to the Greek word by word in files made by others, and those matches sometimes slip to a neighbouring word. We hide the match where it looks wrong. That is whole verses in ${hidden(0)} of 734 for the King James, ${hidden(1)} for Young and ${hidden(2)} for the Berean. Almeida was matched by computer, and in the 81 verses we read one by one only 34 were fully right, so it appears only as a whole verse. We read the same 81 in all four, among them the first of each chapter and many of the best known. Elsewhere, compare a surprising match with the verse itself.`,
        `Cada tradução foi ligada ao grego, palavra por palavra, em arquivos feitos por terceiros, e a ligação às vezes escorrega para a palavra vizinha. Escondemos a ligação onde ela parece errada. Isso atinge versículos inteiros em ${hidden(0)} de 734 na King James, ${hidden(1)} em Young e ${hidden(2)} na Berean. A Almeida foi ligada por computador, e só 34 dos 81 versículos que lemos, um a um, estavam certos por inteiro. Por isso ela aparece só como versículo inteiro. Lemos os mesmos 81 nas quatro, entre eles o primeiro de cada capítulo e muitos dos mais conhecidos. Nos demais, compare uma ligação estranha com o próprio versículo.`,
      )}</p>
      <p>${T(
        "The pages compare words. They do not cover punctuation or accents, so they are silent on where the sentence ends in Romans 9:5 and on whether Junia in Romans 16:7 is a woman’s name. Copies made for reading in church often open a passage with a word such as “brothers”.",
        "As páginas comparam palavras. Não cobrem pontuação nem acentos, e por isso nada dizem sobre onde a frase termina em Romanos 9:5 nem sobre se Júnia, em Romanos 16:7, é nome de mulher. Cópias feitas para leitura na igreja costumam abrir o trecho com uma palavra como “irmãos”.",
      )}</p>
      ${refs([
        {
          url: "https://github.com/Tokens4Humanity/babel/blob/main/docs/HOW-TEXTS-CHANGED.md",
          title: T("Method, tests, data and what failed", "Método, testes, dados e o que falhou"),
        },
        {
          url: "https://edata.bham.ac.uk/1111/",
          title: "International Greek New Testament Project · Romans · CC BY 4.0",
        },
        {
          url: "https://sblgnt.com/",
          title: "SBL Greek New Testament · CC BY 4.0",
        },
        {
          url: "https://github.com/Clear-Bible/Alignments",
          title: "Clear Bible Alignments · CC BY 4.0",
        },
        {
          url: "https://github.com/Clear-Bible/macula-greek",
          title: "MACULA Greek · CC BY 4.0",
        },
        {
          url: "https://ebible.org/Scriptures/details.php?id=eng-kjv2006",
          title: "King James Version, Strong’s numbers · eBible.org",
        },
      ])}</details>
    </section>`;
  }

  const roman = (n) =>
    ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"][n];
  const ordinal = (n) => n + (["th", "st", "nd", "rd"][n > 3 ? 0 : n] || "th");
  function century(c) {
    const a = Math.floor(c),
      b = Math.ceil(c);
    return T(
      a === b ? ordinal(a) : ordinal(a) + "–" + ordinal(b),
      a === b ? roman(a) : roman(a) + "–" + roman(b),
    );
  }
  function copies(marks) {
    if (!marks) return "—";
    return [...marks]
      .map((m) => {
        const code = m.charCodeAt(0);
        const [id, title, date] = data.copies[code < 91 ? code - 65 : code - 71];
        return `<span class="words-copy" title="${T("century", "século")} ${century(date)}">${title || id} <small>${century(date)}</small></span>`;
      })
      .join(" ");
  }
  const share = (n, of) =>
    of ? `${n} ${T("of", "de")} ${of}` : "—";

  function panel(word) {
    const [greek, head, state, have, [kept, later], readings, renderings] = word;
    const swapped = readings.filter((r) => r[0] < 2).map((r) => r[5]).join("");
    const base = [...have].filter((m) => !swapped.includes(m)).join("");
    const say = [
      readings.some((r) => r[5])
        ? T("A few early copies differ, each in its own way. No two share a different reading.", "Algumas cópias antigas diferem, cada uma a seu modo. Nenhuma leitura diferente aparece em duas.")
        : T("The early copies agree on this word.", "As cópias antigas concordam nesta palavra."),
      T("The early copies differ here, but the sense stays close.", "As cópias antigas diferem aqui, mas o sentido fica próximo."),
      T("The early copies differ here in a way that can change the meaning.", "As cópias antigas diferem aqui de um modo que pode mudar o sentido."),
      T("Fewer than three early copies preserve this word.", "Menos de três cópias antigas preservam esta palavra."),
    ][state];
    const row = (what, r) => {
      const label =
        r[0] === 0 && r[4] === 1
          ? T("(another spelling)", "(outra grafia)")
          : r[0] === 0 && r[4] === 2
            ? T("(same word, in another place)", "(mesma palavra, em outra posição)")
            : gloss(T(r[2], r[3]));
      const printed = editions.filter(([bit]) => r[7] & bit).map((e) => T(e[1], e[2]));
      return `<tr><td>${what}${label ? ` <span class="small">${label}</span>` : ""}${printed.length ? `<span class="small words-printed">${T("Also in: ", "Também em: ")}${printed.join("; ")}</span>` : ""}</td><td>${copies(r[5])}</td><td data-label="${T("Later copies: ", "Cópias posteriores: ")}">${share(r[6], later)}</td></tr>`;
    };
    const table = `<table class="words-readings"><thead><tr><th>${T("Reading", "Leitura")}</th><th>${T("Early copies, by century", "Cópias antigas, por século")}</th><th>${T("Later copies", "Cópias posteriores")}</th></tr></thead><tbody>
      <tr><td><span lang="grc">${greek}</span></td><td>${copies(base)}</td><td data-label="${T("Later copies: ", "Cópias posteriores: ")}">${share(kept, later)}</td></tr>
      ${readings
        .map((r) =>
          row(
            r[0] === 1
              ? `<em>${T("leaves the word out", "omite a palavra")}</em>`
              : (r[0] === 2 ? T("adds after it ", "acrescenta depois dela ") : "") + `<span lang="grc">${r[1]}</span>`,
            r,
          ),
        )
        .join("")}</tbody></table>`;
    const alike = readings.some((r) => r[8] && r[4] === 6 && r[5].length > 1);
    const order = [0, 1, 2];
    const lines = order
      .map((i) => {
        const r = renderings[i];
        if (r === 2) return "";
        if (r === 1)
          return `<li><strong>${T(...bibles[i])}</strong> ${T("not shown, because the word match looks wrong here", "não mostrada, porque a ligação entre as palavras parece errada aqui")}</li>`;
        if (!r)
          return `<li><strong>${T(...bibles[i])}</strong> ${T("no matching word found", "nenhuma palavra correspondente encontrada")}</li>`;
        if (typeof r === "string") return `<li><strong>${T(...bibles[i])}</strong> “${esc(r)}”</li>`;
        return `<li><strong>${T(...bibles[i])}</strong> “${esc(r[0])}”. ${T("Behind", "Por trás de")} “${esc(r[1])}” ${T("elsewhere in this New Testament", "em outros trechos deste Novo Testamento")}: ${r[2]
          .map(([l, n]) => `<span lang="grc">${l}</span> ${number(n)}×`)
          .join(", ")}</li>`;
      })
      .join("");
    return `<h2><span lang="grc">${greek}</span> <small>${T("from", "de")} <span lang="grc">${head}</span></small> <b class="words-key ${keys[state]}">${[T("Secure", "Segura"), T("Open", "Aberta"), T("Disputed", "Disputada"), T("Too few copies", "Poucas cópias")][state]}</b></h2>
      <p>${say}${alike ? " " + T("The two forms sounded alike in later Greek, so some copies may only be misspelled.", "As duas formas soavam iguais no grego tardio, e por isso algumas cópias podem ter só um erro de grafia.") : ""}</p><div class="words-scroll">${table}</div>
      <h3>${T("In translation", "Na tradução")}</h3>${lines ? `<ul class="words-bibles">${lines}</ul>` : `<p>${T("Greek articles are not matched to the translations.", "Os artigos gregos não são ligados às traduções.")}</p>`}`;
  }

  function show(chapter, verse) {
    const body = document.querySelector("#words-body");
    const [texts, words] = data.chapters[chapter]?.[verse] || [];
    body.removeAttribute("aria-busy");
    if (!words) {
      body.textContent = T(
        "The Greek edition leaves out this verse or numbers it differently.",
        "A edição grega omite este versículo ou o numera de outra forma.",
      );
      return;
    }
    if (chosen === undefined || !words[chosen]) {
      // Open the word with the most early copies on another reading.
      const weight = (w) => w[2] === 3 ? -1 : w[2] * 100 + Math.max(0, ...w[5].map((r) => r[5].length));
      chosen = words.reduce((best, w, i) => (weight(w) > weight(words[best]) ? i : best), 0);
    }
    const version = 0;
    const counts = [0, 1, 2, 3].map((s) => words.filter((w) => w[2] === s).length);
    body.innerHTML = `<p class="verse words-verse">${esc(pt ? texts[1] : texts[0])} <span class="small">${T("King James", "Almeida, 1911")}</span></p>
      ${pt ? '<p class="small">Sob cada palavra grega está a tradução da King James, em inglês. A Almeida aparece só como versículo inteiro.</p>' : ""}
      <p class="words-legend">${counts
        .map((n, s) => (n ? `<span><b class="words-key ${keys[s]}">${states()[s]}</b> ${n}</span>` : ""))
        .join("")}</p>
      <div class="words-line" role="group" aria-label="${T("Greek words", "Palavras gregas")}">${words
        .map((w, i) => {
          const r = w[6][version];
          return `<button data-word="${i}" class="${keys[w[2]]}" aria-pressed="${i === chosen}"><span lang="grc">${w[0]}</span><small>${typeof r === "number" ? "·" : esc(typeof r === "string" ? r : r[0])}</small><span class="words-say">${[T("Secure", "Segura"), T("Open", "Aberta"), T("Disputed", "Disputada"), T("Too few copies", "Poucas cópias")][w[2]]}</span></button>`;
        })
        .join("")}</div>
      <div id="words-panel" class="words-panel" aria-live="polite">${panel(words[chosen])}</div>`;
    body.querySelector(".words-line").onclick = (e) => {
      const button = e.target.closest("[data-word]");
      if (!button) return;
      chosen = Number(button.dataset.word);
      for (const b of body.querySelectorAll("[data-word]"))
        b.setAttribute("aria-pressed", b === button);
      body.querySelector("#words-panel").innerHTML = panel(words[chosen]);
    };
  }

  function bind() {
    const key = current();
    const lengths = facts().letters[key].lengths;
    const [chapter, verse] = place(key);
    const chapters = document.querySelector("#words-chapter"),
      verses = document.querySelector("#words-verse");
    chapters.value = chapter;
    verses.innerHTML = Array.from({ length: lengths[chapter - 1] }, (_, i) => `<option>${i + 1}</option>`).join("");
    verses.value = verse;
    chosen = undefined;
    const go = (c, v) => {
      Site.write(link(key, c, v));
      bind();
    };
    chapters.onchange = () => go(Number(chapters.value), 1);
    verses.onchange = () => go(chapter, Number(verses.value));
    const back = document.querySelector("#words-back"),
      next = document.querySelector("#words-next");
    const before = verse > 1 ? [chapter, verse - 1] : chapter > 1 ? [chapter - 1, lengths[chapter - 2]] : null;
    const after = verse < lengths[chapter - 1] ? [chapter, verse + 1] : lengths[chapter] ? [chapter + 1, 1] : null;
    for (const [a, to] of [
      [back, before],
      [next, after],
    ]) {
      a.hidden = !to;
      if (!to) continue;
      a.href = link(key, ...to);
      a.onclick = (e) => {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
        e.preventDefault();
        go(...to);
      };
    }
    const variable = "words" + letters[key][0];
    const ready = () => {
      if (current() !== key || !document.querySelector("#words-body")) return;
      data = window[variable];
      show(...place(key));
    };
    if (window[variable]) return ready();
    ConnectionMap.load("words-" + key).then(ready, () => {
      document.querySelector("#words-body").textContent = T(
        "The word list did not load. Check your connection and reload the page.",
        "A lista de palavras não carregou. Verifique a conexão e recarregue a página.",
      );
    });
  }
  return { known, tabs, html, bind, path, letters };
})();
