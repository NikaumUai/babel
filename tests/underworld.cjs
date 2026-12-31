// The page that follows 88 places through eleven Bibles, in a real browser.
// Expected numbers were counted by hand in tests/underworld.py. They are not read from the data file.
// BABEL_URL tests a server, including the first HTML without JavaScript. BROWSER=webkit changes the engine.
const pageURL = require("./path.cjs");
const playwright = require("playwright");
const assert = require("node:assert/strict");
const { pathToFileURL } = require("node:url");
const home =
  (process.env.BABEL_URL && new URL("/holy", process.env.BABEL_URL).href) ||
  pathToFileURL(process.cwd() + "/public/holy.html").href;
const path = "/holy/translations/hell/every-place";
const engine = process.env.BROWSER || "chromium";
const HELLS = {
  en: {
    Wycliffe: 87,
    Geneva1599: 42,
    DRC: 85,
    KJV: 54,
    RV: 28,
    ASV: 13,
    WEB: 0,
  },
  pt: { PorAlmeida1911: 54, PorBLivre: 13, PorNVA: 14 },
};
require("node:fs").mkdirSync("raw/review", { recursive: true });

(async () => {
  const browser = await playwright[engine].launch(
    engine === "chromium" ? { channel: "chrome" } : {},
  );
  const errors = [];
  const open = async (options, lang = "en", query = "") => {
    const context = await browser.newContext({ locale: lang, ...options });
    const p = await context.newPage();
    p.setDefaultTimeout(9000);
    p.on("pageerror", (e) => errors.push(e.message));
    p.go = async (to) => {
      await p.goto(pageURL(home, to, lang), { waitUntil: "domcontentloaded" });
      await p.waitForSelector("#strands.drawn");
    };
    if (query !== null) await p.go(path + query);
    return p;
  };
  const settle = (p) =>
    p.waitForFunction(() => document.querySelector("#strands").dataset.poured);
  const hells = (p) =>
    p.$$eval(".bible[data-edition]", (rows) =>
      Object.fromEntries(
        rows
          .filter((r) => r.querySelector(".hells"))
          .map((r) => [
            r.dataset.edition,
            Number(r.querySelector(".hells").textContent),
          ]),
      ),
    );
  const shot = async (p, name) => {
    await p.screenshot({ path: `raw/review/underworld-${name}.png` });
    assert(
      await p.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
      name + " scrolls sideways",
    );
  };
  // The painted bars of one word: where they start, how wide and how tall they are.
  const bands = (p) =>
    p.$$eval("#strands .word", (words) =>
      words.map((w) => {
        const box = w.querySelector(".veil").getBoundingClientRect();
        return {
          word: w.dataset.word,
          count: Number(w.dataset.count),
          label: [...w.querySelectorAll(":scope > text")]
            .map((t) => t.textContent)
            .join(" "),
          edition: w.closest(".bible").dataset.edition || "source",
          x: box.x,
          y: box.y,
          width: box.width,
          height: box.height,
        };
      }),
    );
  try {
    // A visitor arrives from the Hell chart and finds the count for each Bible.
    let p = await open({ viewport: { width: 1280, height: 900 } }, "en", null);
    await p.goto(pageURL(home, "/holy", "en"), {
      waitUntil: "domcontentloaded",
    });
    await p.click(`main a[href="${path}"]`);
    await p.waitForSelector("#strands.drawn");
    assert.equal(
      await p.locator("main h1").textContent(),
      "How many hells are in your Bible?",
    );
    assert.equal(await p.locator("nav a.on").textContent(), "Translations");
    assert.deepEqual(await hells(p), HELLS.en);
    assert.match(
      await p.locator("main").innerText(),
      /not yet reviewed by a specialist/,
    );
    assert.match(
      await p.locator("main").innerText(),
      /does not mean that one Bible copied another/,
    );
    // An older sense of the word stands beside the counts, with its source. It is not left for the notes.
    assert.match(
      await p.locator(".lead").innerText(),
      /“Hell” has also meant the place of all the dead/,
    );
    assert.equal(
      await p.locator('.lead a[href*="webstersdictionary1828"]').count(),
      1,
    );
    await shot(p, "desktop");

    // Size: every Bible holds the same 88 threads. A word is as wide as its count and no taller.
    let drawn = await bands(p);
    const rows = Map.groupBy(drawn, (b) => b.edition);
    assert.equal(rows.size, 9);
    for (const [edition, row] of rows)
      assert.equal(
        row.reduce((sum, b) => sum + b.count, 0),
        88,
        edition,
      );
    const wide = drawn.filter((b) => b.count > 9);
    const pitch = wide.map((b) => b.width / (b.count - 0.14));
    assert(
      Math.max(...pitch) / Math.min(...pitch) < 1.02,
      "width follows the count",
    );
    assert(
      Math.max(...drawn.map((b) => b.height)) -
        Math.min(...drawn.map((b) => b.height)) <
        1.5,
      "equal heights",
    );
    for (const b of drawn)
      assert(
        b.label.split(" ").includes(String(b.count)),
        b.word + " shows its count",
      );

    // Pointer: the 54 threads inside the King James "hell" are 54 different places, and each verse says hell.
    const king = p.locator('.bible[data-edition="KJV"]');
    await king.evaluate((e) => e.scrollIntoView({ block: "center" }));
    await settle(p);
    const hell = (await bands(p)).find(
      (b) => b.edition === "KJV" && b.word === "hell",
    );
    const seen = new Set();
    for (let i = 0; i < 54; i++) {
      await p.mouse.move(
        hell.x + ((i + 0.43) * hell.width) / 53.86,
        hell.y + hell.height / 2,
      );
      const [ref, word, edition] = await p.evaluate(() => [
        document.querySelector("#place").dataset.picked,
        document.querySelector("#verse mark").textContent,
        document.querySelector(".bible.current").dataset.edition,
      ]);
      assert.match(word, /^hell$/i);
      assert.equal(edition, "KJV");
      seen.add(ref);
    }
    assert.equal(seen.size, 54);
    // The thread keeps its place inside the curve between two Bibles, and leaving restores the choice.
    await p.mouse.move(hell.x + 3, hell.y + 10);
    const first = await p.getAttribute("#place", "data-picked");
    await p.mouse.move(5, 5);
    assert.notEqual(await p.getAttribute("#place", "data-picked"), first);
    await p.mouse.move(hell.x + 3, hell.y + 10);
    await p.mouse.down();
    await p.mouse.up();
    await p.mouse.move(5, 5);
    assert.equal(
      await p.getAttribute("#place", "data-picked"),
      first,
      "a click keeps the place",
    );
    if (!home.startsWith("file:"))
      assert.equal(new URL(p.url()).searchParams.get("place"), first);
    await shot(p, "chosen");

    // Keyboard and the text a screen reader gets.
    const slider = p.locator("#thread");
    await slider.focus();
    await p.keyboard.press("Home");
    assert.equal(await p.getAttribute("#place", "data-picked"), "gen.37.35");
    assert.match(
      await slider.getAttribute("aria-valuetext"),
      /^Genesis 37:35, Sheol\. .*Geneva: graue\. .*King James: grave\. .*World English: Sheol/,
    );
    await p.keyboard.press("ArrowRight");
    assert.equal(await p.getAttribute("#place", "data-picked"), "gen.42.38");
    await p.keyboard.press("End");
    assert.equal(await p.getAttribute("#place", "data-picked"), "2pet.2.4");
    assert.equal(await slider.getAttribute("aria-valuenow"), "88");
    await p.click('[data-step="1"]');
    assert.equal(
      await p.getAttribute("#place", "data-picked"),
      "gen.37.35",
      "the list goes round",
    );
    await p.click('.readings [data-edition="DRC"]');
    await p.waitForFunction(() =>
      /I will go down to my son into hell/.test(
        document.querySelector("#verse").textContent,
      ),
    );
    assert.equal(await p.locator("#verse mark").textContent(), "hell");
    assert.match(
      await king.locator(".words").textContent(),
      /hell 54 \(Sheol 31, Hades 10, Gehenna 12, Tartarus 1\)/,
    );
    assert.equal(
      await p.locator("#strands svg:not([aria-hidden=true])").count(),
      0,
    );
    await p.click("summary:has-text('All 88 places')");
    assert.equal(await p.locator(".every-place tbody tr").count(), 88);
    assert.equal(
      await p
        .locator(".every-place tbody tr", { hasText: "Matthew 16:18" })
        .locator("td")
        .allTextContents()
        .then((t) => t.join("|")),
      "Hades|inferi|helle|hell|hell|hell|Hades|Hades|Hades",
    );
    await p.click("summary:has-text('Editions and terms of use')");
    assert.match(
      await p.locator(".terms").innerText(),
      /Wycliffite Bible[\s\S]{0,60}CC BY-SA 4\.0/,
    );

    // Language and edition are separate choices. Both keep the place.
    assert.equal(await p.locator(".verse-panel select").count(), 0);
    await p.fill("#place", "Habakkuk 2:5");
    await p.press("#place", "Enter");
    assert.equal(await p.getAttribute("#place", "aria-expanded"), "false");
    await p.click('[data-act="pt"]');
    await p.waitForSelector("#strands.drawn");
    assert.equal(
      await p.locator("main h1").textContent(),
      "Quantos infernos há na sua Bíblia?",
    );
    assert.deepEqual(await hells(p), HELLS.en);
    assert.equal(await p.getAttribute("#place", "data-picked"), "hab.2.5");
    await p.click('[data-act="series:pt"]');
    await p.waitForSelector("#strands.drawn");
    assert.deepEqual(await hells(p), HELLS.pt);
    assert.equal(await p.getAttribute("#place", "data-picked"), "hab.2.5");
    // The NVA omits this clause. The page says so and marks nothing.
    await p.click('.readings [data-edition="PorNVA"]');
    await p.waitForFunction(() =>
      /Assim como o vinho/.test(document.querySelector("#verse").textContent),
    );
    assert.match(
      await p.locator('.readings [data-edition="PorNVA"]').innerText(),
      /omitido/,
    );
    assert.equal(await p.locator("#verse mark").count(), 0);
    assert.match(
      await p.locator("main").innerText(),
      /ainda sem revisão de especialista/,
    );
    await shot(p, "portuguese");
    if (!home.startsWith("file:")) {
      await p.reload({ waitUntil: "domcontentloaded" });
      await p.waitForSelector("#strands.drawn");
      assert.equal(
        await p.getAttribute("#place", "data-picked"),
        "hab.2.5",
        "the address keeps the place",
      );
      assert.deepEqual(await hells(p), HELLS.pt);
    }
    await p.context().close();

    // Touch: a tap reads the thread under the finger. Vertical scrolling stays with the page.
    p = await open({
      viewport: { width: 390, height: 844 },
      hasTouch: true,
      isMobile: engine !== "firefox",
      colorScheme: "dark",
    });
    assert.equal(
      await p
        .locator("#thread")
        .evaluate((e) => getComputedStyle(e).touchAction),
      "pan-y",
    );
    const grave = p.locator('.bible[data-edition="KJV"]');
    await grave.evaluate((e) => e.scrollIntoView({ block: "center" }));
    await settle(p);
    const target = (await bands(p)).find(
      (b) => b.edition === "KJV" && b.word === "grave",
    );
    await p.touchscreen.tap(
      target.x + target.width / 2,
      target.y + target.height / 2,
    );
    assert.equal(await p.locator("#verse mark").textContent(), "grave");
    assert(
      await p.locator(".verse-panel").evaluate((e) => {
        const box = e.getBoundingClientRect();
        return box.top > innerHeight / 2 && box.bottom <= innerHeight + 1;
      }),
      "the verse stays in view on a phone",
    );
    await shot(p, "phone");
    await p.context().close();

    // Reduced motion shows every thread at once.
    p = await open(
      { viewport: { width: 1280, height: 900 }, reducedMotion: "reduce" },
      "pt",
    );
    assert.equal(
      await p.locator("#strands").getAttribute("data-poured"),
      "all",
    );
    await p.context().close();

    // No sideways scroll, no word outside its chart, at any width, language or edition.
    p = await open({
      viewport: { width: 320, height: 720 },
      reducedMotion: "reduce",
    });
    for (const width of [320, 390, 600, 768, 1000, 1280, 1720])
      for (const [lang, series] of [
        ["en", "en"],
        ["pt", "en"],
        ["pt", "pt"],
      ]) {
        await p.setViewportSize({ width, height: 800 });
        await p.goto(pageURL(home, path + "?editions=" + series, lang), {
          waitUntil: "domcontentloaded",
        });
        await p.waitForSelector("#strands.drawn");
        assert.deepEqual(await hells(p), HELLS[series]);
        await shot(p, [width, lang, series].join("-"));
        const chart = await p.locator("#strands").boundingBox();
        for (const b of await bands(p))
          assert(
            b.x >= chart.x - 1 && b.x + b.width <= chart.x + chart.width + 1,
            `${b.word} at ${width}`,
          );
        const labels = await p.$$eval(".word > text, .chosen text", (all) =>
          all
            .map((t) => [t.textContent, t.getBoundingClientRect()])
            .map(([text, box]) => [text, box.left, box.right]),
        );
        for (const [text, from, to] of labels)
          assert(from >= 0 && to <= width, `${text} is cut at ${width}`);
      }
    // The drawing follows the window without a reload.
    await p.setViewportSize({ width: 390, height: 800 });
    await p.waitForFunction(
      () =>
        document.querySelector("#strands svg").getBoundingClientRect().right <=
        391,
    );
    await p.context().close();

    // A shared link opens its place. An unknown one falls back to the first view.
    p = await open(
      { viewport: { width: 1280, height: 900 } },
      "en",
      "?place=matt.16.18",
    );
    assert.equal(await p.getAttribute("#place", "data-picked"), "matt.16.18");
    // The Hebrew file numbers this verse 49:15. The page says so beside the link to it.
    await p.fill("#place", "Psalm 49:14b");
    await p.press("#place", "Enter");
    await p.click('.readings [data-edition="source"]');
    assert.match(
      await p.locator(".origin").textContent(),
      /Westminster Leningrad Codex.* 49:15$/,
    );
    // Safari refuses more than 100 address changes in 10 seconds. A held key moves faster than that.
    await p.locator("#thread").focus();
    for (let i = 0; i < 130; i++)
      await p.keyboard.press(i < 65 ? "ArrowLeft" : "ArrowRight");
    const rest = await p.getAttribute("#place", "data-picked");
    if (!home.startsWith("file:"))
      await p.waitForFunction(
        (id) => new URLSearchParams(location.search).get("place") === id,
        rest,
      );
    await p.go(path + "?place=nowhere");
    assert.equal(await p.getAttribute("#place", "data-picked"), "song.8.6");
    await p.context().close();

    // A row near the end of English editions does not exist in Portuguese.
    p = await open({ viewport: { width: 1366, height: 900 }, reducedMotion: "reduce" });
    await p.click('.readings [data-edition="WEB"]');
    await p.click('[data-act="series:pt"]');
    await p.waitForSelector("#strands.drawn");
    assert.deepEqual(await hells(p), HELLS.pt);
    assert.equal(await p.getAttribute("#place", "data-picked"), "song.8.6");
    assert.ok((await p.locator("#verse").innerText()).trim().length > 20);
    await p.context().close();

    // Either file can fail to arrive. The page says so and tries again. Only a server lets the test block a file.
    const errorsBefore = errors.length;
    for (const file of ["underworld-data", "underworld-chart"])
      for (const entry of home.startsWith("file:") ? [] : [path, "/holy"]) {
        p = await open({ viewport: { width: 1280, height: 900 } }, "en", null);
        let blocked = true;
        await p.route(`**/${file}.js`, (r) =>
          blocked ? r.abort() : r.continue(),
        );
        await p.goto(pageURL(home, entry, "en"), {
          waitUntil: "domcontentloaded",
        });
        if (entry !== path) await p.click(`main a[href="${path}"]`);
        await p.waitForSelector('[data-act="underworld"]');
        assert.equal(
          await p.locator(".verse-panel").count(),
          0,
          "no buttons that do nothing",
        );
        blocked = false;
        await p.click('[data-act="underworld"]');
        await p.waitForSelector("#strands.drawn");
        assert.deepEqual(await hells(p), HELLS.en);
        assert.equal(errors.length, errorsBefore, `${file} from ${entry}`);
        await p.context().close();
      }
    p = await open({ viewport: { width: 1280, height: 900 } });
    // Leaving while the page is open must not break the next one.
    await p.click('nav a[href="/holy/books"]');
    await p.waitForSelector(".books-top");
    await p.setViewportSize({ width: 900, height: 800 });
    await p.goBack();
    await p.waitForSelector("#strands.drawn");
    await p.context().close();

    if (process.env.BABEL_URL) {
      p = await open(
        { javaScriptEnabled: false, viewport: { width: 1280, height: 900 } },
        "en",
        null,
      );
      const answer = await p.goto(new URL(path, process.env.BABEL_URL).href);
      assert.equal(answer.status(), 200);
      const text = await p.locator("main").innerText();
      for (const words of [
        "King James",
        "hell 54 (Sheol 31, Hades 10, Gehenna 12, Tartarus 1)",
        "Matthew 16:18",
        "not yet reviewed by a specialist",
      ])
        assert((await p.locator("main").textContent()).includes(words), words);
      assert(!/Loading/.test(text));
      await shot(p, "without-script");
      await p.context().close();
    }
    assert.deepEqual(errors, []);
    console.log(
      "88 places, two languages, two series and seven widths passed in",
      engine,
    );
  } finally {
    await browser.close();
  }
})();
