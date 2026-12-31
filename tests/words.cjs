// The word pages for Romans, Galatians and Ephesians, in both languages, both themes and at phone width.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const base = process.env.BABEL_URL || "https://babel.ac";

(async () => {
  const browser = await chromium.launch(process.env.CI ? { channel: "chrome" } : {});
  try {
    for (const width of [1280, 375])
      for (const [language, theme] of [
        ["en", "light"],
        ["pt", "dark"],
      ]) {
        const p = await browser.newPage({
          viewport: { width, height: 800 },
          locale: language === "pt" ? "pt-BR" : "en-US",
          colorScheme: theme,
        });
        p.setDefaultTimeout(8000);
        const errors = [];
        p.on("pageerror", (e) => errors.push(String(e)));
        await p.goto(new URL("/holy/manuscripts/romans?chapter=5&verse=1", base).href);
        const chosen = p.locator('.words-line [aria-pressed="true"]');
        await chosen.waitFor();
        // Romans 5:1 opens on its disputed word and names the copies.
        assert.match(await chosen.textContent(), /ἔχομεν/);
        assert.match(await p.locator("#words-panel").textContent(), /εχωμεν[\s\S]*Sinaiticus[\s\S]*Vaticanus/);
        assert.match(await p.locator("#words-panel").textContent(), language === "pt" ? /Disputada/ : /Disputed/);
        assert.match(await p.locator("main").textContent(), language === "pt" ? /Nenhuma pessoa que lê grego conferiu/ : /No person who reads Greek has checked/);
        assert.match(await p.locator('main a[href*="template=reading.md"]').getAttribute("href"), /^https:\/\/github\.com\/Tokens4Humanity\/babel\/issues\/new/);
        const first = p.locator(".words-line button").first();
        await first.click();
        assert.match(await p.locator("#words-panel h2").textContent(), /Δικαιωθέντες/);
        assert.equal(await first.getAttribute("aria-pressed"), "true");
        // Moving between verses keeps the address, across the end of a chapter too.
        await p.click("#words-back");
        await p.waitForFunction(() => location.search === "?chapter=4&verse=25");
        await p.click("#words-next");
        await p.waitForFunction(() => location.search === "?chapter=5&verse=1");
        assert.equal(await p.locator(".words-pick select").count(), 0);
        await p.fill("#words-chapter", "16");
        await p.press("#words-chapter", "Enter");
        assert.equal(await p.getAttribute("#words-chapter", "aria-expanded"), "false");
        await p.waitForFunction(() => location.search === "?chapter=16&verse=1");
        await p.goBack();
        await p.waitForFunction(() => document.querySelector("#words-chapter").value === "5");
        // Romans 1:27 has no disputed word, and its slipped King James matches are not shown.
        await p.goto(new URL("/holy/manuscripts/romans?chapter=1&verse=27", base).href);
        await chosen.waitFor();
        assert.equal(await p.locator('.words-line [class*="disputed"]').count(), 0);
        assert.match(await p.locator("#words-panel").textContent(), language === "pt" ? /King James, texto de 1769 não mostrada/ : /King James, 1769 text not shown/);
        // Galatians opens on 2:20, where the Berean match slipped.
        await p.goto(new URL("/holy/manuscripts/galatians", base).href);
        await chosen.waitFor();
        assert.match(await p.locator("#words-panel").textContent(), language === "pt" ? /Berean, 2022 não mostrada/ : /Berean, 2022 not shown/);
        await p.goto(new URL("/holy/manuscripts/ephesians", base).href);
        await p.locator(".words-divided a").first().click();
        await chosen.waitFor();
        assert.equal(await p.locator('.tabs a[aria-current="page"]').textContent(), language === "pt" ? "Efésios" : "Ephesians");
        assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), "Page is wider than the screen");
        assert.deepEqual(errors, []);
        await p.close();
      }
    // Every verse of the three letters renders.
    const p = await browser.newPage();
    let verses = 0;
    for (const letter of ["romans", "galatians", "ephesians"]) {
      await p.goto(new URL("/holy/manuscripts/" + letter, base).href);
      await p.locator(".words-line").waitFor();
      const lengths = await p.evaluate((l) => window.wordsIndex.letters[l].lengths, letter);
      for (const [i, n] of lengths.entries())
        for (let verse = 1; verse <= n; verse++) {
          await p.evaluate(([c, v]) => {
            Site.write(`${location.pathname}?chapter=${c}&verse=${v}`);
            Words.bind();
          }, [i + 1, verse]);
          const text = await p.locator("#words-body").textContent();
          assert(text.length > 40 && !/undefined|NaN|\[object/.test(text), `${letter} ${i + 1}:${verse}`);
          verses++;
        }
    }
    console.log("PASS word pages ·", verses, "verses");
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
