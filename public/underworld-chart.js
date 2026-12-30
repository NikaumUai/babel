"use strict";
// The drawing of /holy/translations/hell/every-place. Only that page loads this file.
// Every Bible is one band of the same height. A word is as wide as the threads it holds,
// so its area follows its count. The letters are cut out of the threads.
const Strands = (() => {
  const KINDS = ["Sheol", "Hades", "Gehenna", "Tartarus"];
  // Left to right: words for a grave, then the source names, then the words for one hell.
  const ORDER = [
    "",
    "mors",
    "deeth",
    "death",
    "pit",
    "sepulchro",
    "sepulcro",
    "sepultura",
    "graue",
    "grave",
    "mundo dos mortos",
    "Sheol",
    "Hades",
    "infernus",
    "helle",
    "hell",
    "inferno",
    "fogo eterno",
    "gehenna",
    "Gehenna",
    "tartarus",
    "Tartarus",
    "Tártaro",
  ];
  const INK = 0.86; // the painted share of one thread
  const sizes = {
    wide: {
      left: 146,
      river: 74,
      gap: 28,
      line: 17,
      name: 13,
      least: 21,
      low: 16,
      head: 27,
      row: 16,
    },
    narrow: {
      left: 57,
      river: 56,
      gap: 18,
      line: 12,
      name: 11,
      least: 30,
      low: 20,
      head: 42,
      row: 13,
    },
  };
  const REACH = 112; // the longest line of a word that stands beside its threads
  const pen = document.createElement("canvas").getContext("2d");
  const round = (n) => Math.round(n * 100) / 100;
  function node(name, attributes, ...children) {
    const e = document.createElementNS("http://www.w3.org/2000/svg", name);
    for (const key in attributes) e.setAttribute(key, attributes[key]);
    e.append(...children);
    return e;
  }
  function measure(
    text,
    size,
    weight,
    family = '"Babel Manuscripts", Source, Georgia, serif',
  ) {
    pen.font = `${weight} ${size}px ${family}`;
    const m = pen.measureText(text);
    return {
      width: m.actualBoundingBoxLeft + m.actualBoundingBoxRight,
      left: m.actualBoundingBoxLeft,
      top: m.actualBoundingBoxAscent,
      bottom: m.actualBoundingBoxDescent,
      step: m.width,
    };
  }

  // Letters keep one height. They widen or narrow to the count and change weight to match.
  // A word too long for its threads gets smaller letters instead of a taller band.
  function fit(text, width, size) {
    const natural = width / measure(text, size, 640).width;
    const weight = Math.round(
      natural < 1
        ? 640 + (1 - Math.max(natural, 0.5)) * 360
        : 640 - (Math.min(natural, 2.8) - 1) * 67,
    );
    if (natural < 0.5)
      size *= Math.min(1, width / (measure(text, size, weight).width * 0.5));
    const ink = measure(text, size, weight);
    return { size, weight, stretch: width / ink.width, ...ink };
  }
  function across(text, width, band) {
    // Hebrew and Greek letters differ in height from Latin ones at the same font size.
    const scale = /[a-z]/i.test(text)
      ? 1
      : Math.min(1.5, (band * 0.7) / measure(text, band, 640).top);
    const type = fit(text, width, band * scale);
    return { ...type, legible: type.size / scale };
  }
  // Between four and fifteen threads, letters can be larger when the word runs upwards.
  function upwards(text, width, band) {
    const ink = measure(text, width, 640);
    const type = fit(
      text,
      band * 0.92,
      (width * width * 0.86) / (ink.top + ink.bottom),
    );
    return { ...type, legible: type.size, turned: true };
  }

  function groups(places, row, before) {
    const found = new Map();
    places.forEach((p, i) => {
      const key = row.word(p);
      if (!found.has(key)) found.set(key, []);
      found.get(key).push(i);
    });
    const order = row.source ? KINDS : ORDER;
    const kind = (i) => KINDS.indexOf(places[i].word);
    return [...found]
      .sort(([a], [b]) => order.indexOf(a) - order.indexOf(b))
      .map(([key, ids]) => ({
        key,
        text: row.label(key),
        kinds: KINDS.filter((k) => ids.some((i) => places[i].word === k)),
        ids: ids.sort(
          (a, b) =>
            kind(a) - kind(b) || (before ? before[a] - before[b] : a - b),
        ),
      }));
  }

  // A word on one, two or three threads stands beside them.
  function beside(text, count, size) {
    const lines = [[]];
    let length = 0;
    for (const word of [
      ...text.split(" "),
      ...(count ? [String(count)] : []),
    ]) {
      const width = measure(word + " ", size.name + 1, 600).step;
      if (length && length + width > REACH) {
        lines.push([]);
        length = 0;
      }
      lines.at(-1).push(word);
      length += width;
    }
    return lines;
  }

  function layout(places, list, width) {
    const size =
      sizes[matchMedia("(max-width: 700px)").matches ? "narrow" : "wide"];
    const stacked = size === sizes.narrow;
    const number = (key) =>
      measure(key, size.name, 600, "Inter, sans-serif").step;
    const tall = (unit) => Math.min(104, Math.max(58, unit * 18));
    const shape = (row, g, unit) => {
      const width = g.ids.length * unit,
        band = tall(unit);
      const name = row.source
        ? number(row.name(g.key) + (stacked ? "" : " " + g.ids.length))
        : 0;
      let type = across(g.text, width, band);
      if (type.legible < size.least && width < band * 0.75) {
        const other = upwards(g.text, width, band);
        if (other.legible > type.legible) type = other;
      }
      if (type.legible >= (type.turned ? 11 : size.low))
        return { ...g, width, type, box: Math.max(width, name) };
      const lines = beside(g.text, !row.source && g.ids.length, size);
      return {
        ...g,
        width,
        lines,
        box: Math.max(width + 2 + lines.length * size.line, name),
      };
    };
    const space = (g) => (g.lines ? size.gap / (stacked ? 3 : 2) : size.gap);
    const last = (g) => (g.lines ? 0 : size.gap);
    const span = (shapes) =>
      shapes.reduce(
        (sum, g, i) =>
          sum + g.box + (i < shapes.length - 1 ? space(g) : last(g)),
        0,
      );
    const words = list.map((row) => groups(places, row));
    const fits = (unit) =>
      list.every(
        (row, i) =>
          span(words[i].map((g) => shape(row, g, unit))) <= width - size.left,
      );
    // One thread width for the whole chart: the largest that leaves room for every word of every Bible.
    let unit = Math.min(9, (width - size.left) / places.length);
    while (unit > 0.5 && !fits(unit)) unit -= 0.2;
    while (unit < 9 && fits(unit + 0.03)) unit += 0.03;
    const band = tall(unit);
    let y = 0,
      before = null;
    const rows = list.map((row) => {
      const shapes = groups(places, row, before).map((g) =>
        shape(row, g, unit),
      );
      let x = size.left + (width - size.left - span(shapes)) / 2;
      const at = [];
      for (const g of shapes) {
        g.x = stacked && !g.lines ? x + (g.box - g.width) / 2 : x;
        g.ids.forEach((id, k) => (at[id] = g.x + k * unit));
        x += g.box + space(g);
      }
      const river = row.source ? size.head : size.river;
      const laid = {
        ...row,
        shapes,
        at,
        before,
        river,
        y,
        height: river + band,
      };
      y += laid.height;
      before = at;
      return laid;
    });
    return { places, rows, unit, band, size, width, height: y };
  }

  // A thread is thinner on its way between two Bibles than inside a word.
  function strand(a, b, width, height) {
    const slim = width * 0.42,
      half = height / 2;
    return `M${a},0C${round(a + slim)},${half} ${round(b + slim)},${half} ${b},${height}h${width}C${round(b + width - slim)},${half} ${round(a + width - slim)},${half} ${round(a + width)},0Z`;
  }

  function letters(g, row, band) {
    const { size, weight, stretch, left, top, bottom, turned } = g.type;
    const style = `font-size:${round(size)}px;font-weight:${weight}`;
    const place = turned
      ? `translate(${round(g.x + (g.width + top - bottom) / 2)},${round(row.height - band * 0.04)}) rotate(-90)`
      : `translate(${round(g.x)},${round(row.river + band * 0.745)})`;
    const set = (text, x) =>
      node(
        "text",
        {
          x: round(x),
          style,
          transform: `${place} scale(${round(stretch * 1000) / 1000},1)`,
        },
        text,
      );
    if (!/[\u0590-\u05ff]/.test(g.text)) return [set(g.text, left)];
    // WebKit reverses Hebrew inside a clip path, so each letter gets its own place.
    let x = left;
    return [...g.text].reverse().map((letter) => {
      const text = set(letter, x);
      x += measure(letter, size, weight).step;
      return text;
    });
  }

  function word(chart, row, g, index) {
    const { unit, band, size, places } = chart;
    const bottom = row.height,
      width = round(unit * INK);
    const bars = (kind) =>
      node("path", {
        class: kind,
        d: g.ids
          .filter((i) => places[i].word === kind)
          .map(
            (i) =>
              `M${round(row.at[i] + (unit - width) / 2)},${row.river}h${width}V${bottom}h${-width}z`,
          )
          .join(""),
      });
    const out = node("g", {
      class: "word",
      "data-word": g.key,
      "data-count": g.ids.length,
    });
    out.append(
      node(
        "g",
        { class: "veil" + (g.lines ? " full" : "") + (g.key ? "" : " gone") },
        ...g.kinds.map(bars),
      ),
    );
    if (g.lines) {
      g.lines.forEach((line, k) =>
        out.append(
          node(
            "text",
            {
              class: "beside " + (g.kinds.length > 1 ? "" : g.kinds[0]),
              transform: `translate(${round(g.x + g.width + 2 + (k + 0.76) * size.line)},${bottom}) rotate(-90)`,
              "font-size": size.name + 1,
            },
            ...line.map((part, i) =>
              node(
                "tspan",
                part === String(g.ids.length) ? { class: "count" } : {},
                (i ? " " : "") + part,
              ),
            ),
          ),
        ),
      );
      if (row.source) names(out, row, g, size);
      return out;
    }
    const id = `cut-${index}-${g.ids[0]}`;
    out.append(
      node("clipPath", { id }, ...letters(g, row, band)),
      node("g", { "clip-path": `url(#${id})` }, ...g.kinds.map(bars)),
    );
    if (row.source) names(out, row, g, size);
    else
      out.append(
        node(
          "text",
          {
            class: "count",
            x: round(g.x + g.width + 3),
            y: round(row.river + size.name * 0.78),
            "font-size": size.name,
          },
          g.ids.length,
        ),
      );
    return out;
  }

  // The four names stand above the first band. On a phone they do not fit in one line,
  // so the count goes below the name and the last name, on a single thread, goes higher.
  function names(out, row, g, size) {
    const last = g.key === KINDS.at(-1),
      stacked = size === sizes.narrow;
    const line = (text, up, anchor, x) =>
      out.append(
        node(
          "text",
          {
            class: "name " + g.key,
            "font-size": size.name,
            "text-anchor": anchor,
            x: round(x),
            y: row.river - 8 - up * size.row,
          },
          text,
        ),
      );
    const name = row.name(g.key),
      count = g.ids.length;
    if (!stacked) return line(`${name} ${count}`, 0, "start", g.x);
    const middle = g.x + (g.lines && !last ? g.box : g.width) / 2;
    line(
      name,
      last ? 2 : 1,
      last ? "end" : "middle",
      last ? g.x + g.box : middle,
    );
    line(count, 0, "middle", middle);
  }

  function draw(places, list, width) {
    const chart = layout(places, list, width);
    chart.rows.forEach((row, index) => {
      const w = round(chart.unit * INK),
        inset = (chart.unit - w) / 2;
      const art = node("svg", {
        width,
        height: row.height,
        "aria-hidden": "true",
      });
      if (row.before)
        for (const kind of KINDS)
          art.append(
            node("path", {
              class: "flow " + kind,
              d: places
                .map((p, i) =>
                  p.word === kind
                    ? strand(
                        round(row.before[i] + inset),
                        round(row.at[i] + inset),
                        w,
                        row.river,
                      )
                    : "",
                )
                .join(""),
            }),
          );
      art.append(...row.shapes.map((g) => word(chart, row, g, index)));
      row.over = node("g", { class: "chosen" });
      art.append(row.over);
      row.node.style.height = row.height + "px";
      row.node.style.setProperty("--river", row.river + "px");
      row.node.style.setProperty("--band", chart.band + "px");
      row.node.querySelector("svg")?.remove();
      row.node.append(art);
    });
    return chart;
  }

  // The chosen thread runs in ink through every Bible. Its verse is named above the Bible being read.
  function mark(chart, place, current, name) {
    const { rows, unit, band, size, width } = chart;
    const label = Math.max(1, current);
    rows.forEach((row, index) => {
      const x = round(row.at[place] + unit / 2),
        from = row.before && round(row.before[place] + unit / 2),
        half = row.river / 2;
      const d =
        (row.before
          ? `M${from},0C${from},${half} ${x},${half} ${x},${row.river}`
          : `M${x},${row.river}`) + `V${row.height}`;
      row.over.replaceChildren(
        node("path", { d, class: "halo" }),
        node("path", { d, class: "thread" }),
      );
      if (index === current)
        row.over.append(
          node("circle", {
            cx: x,
            cy: row.river + band / 2,
            r: size === sizes.wide ? 6 : 5,
          }),
        );
      if (index !== label) return;
      const wide = measure(name, size.name, 600, "Inter, sans-serif").step + 18;
      const left = Math.min(
        Math.max(size.left, (from + x) / 2 - wide / 2),
        width - wide,
      );
      row.over.append(
        node("rect", {
          x: round(left),
          y: half - 12,
          width: round(wide),
          height: 24,
          rx: 12,
        }),
        node(
          "text",
          {
            x: round(left + 9),
            y: half + size.name * 0.36,
            "font-size": size.name,
          },
          name,
        ),
      );
    });
  }

  // The thread nearest to a point, inside a word or in the curve between two Bibles.
  function hit({ rows, places, unit }, x, y) {
    let index = rows.findIndex((row) => y < row.y + row.height);
    if (index < 0) index = rows.length - 1;
    const row = rows[index];
    let across = (i) => row.at[i];
    const depth = (y - row.y) / row.river;
    if (row.before && depth < 1) {
      let low = 0,
        high = 1;
      for (let n = 0; n < 16; n++) {
        const t = (low + high) / 2;
        if (1.5 * (1 - t) * t + t ** 3 < depth) low = t;
        else high = t;
      }
      const part = low * low * (3 - 2 * low);
      across = (i) => row.before[i] + (row.at[i] - row.before[i]) * part;
      if (depth < 0.5) index--;
    }
    let place = 0,
      far = Infinity;
    places.forEach((_, i) => {
      const distance = Math.abs(across(i) + unit / 2 - x);
      if (distance < far) [far, place] = [distance, i];
    });
    return { place, row: index, far };
  }
  return { draw, mark, hit };
})();
