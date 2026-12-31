"use strict";
// Shared searchable Select for countries, dates and scripture references.
const BabelSelect = (() => {
  const fold = (s) =>
    s
      .normalize("NFD")
      .replace(/\p{M}/gu, "")
      .toLowerCase()
      .replace(/[^a-z0-9]/g, "");
  function html(id, label, k, text, icon = "") {
    return `<div class="type-picker"><label for="${id}">${label}</label><div class="type-field">${icon}<input autocomplete="off" spellcheck="false" id="${id}" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="${id}-options" data-picked="${k}" value="${text}"><i></i></div><div class="suggestions" id="${id}-options" role="listbox" hidden></div></div>`;
  }
  function bind(id, T, choose, choices, {exclude = () => false, icon = () => "", aliases = () => ""} = {}) {
    const input = document.getElementById(id),
      list = document.getElementById(id + "-options");
    const options = Object.entries(choices).map(([k, text]) => ({
      k, text, search: [text, ...aliases(k).split("|")].filter(Boolean).map(fold),
    }));
    const reset = () => {
      input.value = choices[input.dataset.picked];
      list.hidden = true;
      input.setAttribute("aria-expanded", false);
      input.removeAttribute("aria-activedescendant");
    };
    let active = 0,
      shown = [];
    function highlight(j) {
      if (!shown.length) return;
      list.children[active]?.setAttribute("aria-selected", "false");
      active = (j + shown.length) % shown.length;
      const node = list.children[active];
      node.setAttribute("aria-selected", "true");
      input.setAttribute("aria-activedescendant", node.id);
      if (node.offsetTop < list.scrollTop) list.scrollTop = node.offsetTop;
      if (
        node.offsetTop + node.offsetHeight >
        list.scrollTop + list.clientHeight
      )
        list.scrollTop = node.offsetTop + node.offsetHeight - list.clientHeight;
    }
    function show(query) {
      const q = fold(query),
        rank = (o) =>
          o.search.includes(q)
            ? 0
            : o.search.some((s) => s.startsWith(q))
              ? 1
              : 2;
      shown = options
        .filter((o) => !exclude(o.k) && o.search.some((s) => s.includes(q)))
        .sort((a, b) => rank(a) - rank(b));
      list.innerHTML =
        shown
          .map(
            ({ k, text }, i) =>
              `<div role="option" id="${id}-${i}" data-index="${i}">${icon(k)}${text}</div>`,
          )
          .join("") || `<div>${T("No results", "Sem resultados")}</div>`;
      list.hidden = false;
      input.setAttribute("aria-expanded", true);
      input.removeAttribute("aria-activedescendant");
      list.classList.toggle(
        "upward",
        input.getBoundingClientRect().bottom > innerHeight - 230 &&
          input.getBoundingClientRect().top > 260,
      );
      list.scrollTop = 0;
      highlight(
        q
          ? 0
          : Math.max(
              0,
              shown.findIndex((o) => o.k === input.dataset.picked),
            ),
      );
    }
    function commit(i) {
      if (!shown[i]) return;
      const k = shown[i].k;
      input.dataset.picked = k;
      reset();
      input.blur();
      choose(k);
    }
    input.onfocus = () => {
      input.select();
      show("");
    };
    input.onclick = () => {
      if (list.hidden) {
        input.select();
        show("");
      }
    };
    input.oninput = () => show(input.value);
    input.onblur = reset;
    input.onkeydown = (e) => {
      if (e.key === "Escape") {
        reset();
        input.blur();
        return;
      }
      if (e.key === "Enter" && !list.hidden) {
        e.preventDefault();
        commit(active);
      }
      if (["ArrowDown", "ArrowUp"].includes(e.key)) {
        e.preventDefault();
        if (list.hidden) show("");
        else highlight(active + (e.key === "ArrowDown" ? 1 : -1));
      }
    };
    list.onmousedown = (e) => e.preventDefault();
    list.onclick = (e) => {
      const el = e.target.closest("[data-index]");
      if (el) commit(+el.dataset.index);
    };
  }
  return { fold, html, bind };
})();
