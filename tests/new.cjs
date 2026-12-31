const pageURL = require("./path.cjs");
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const { pathToFileURL } = require("node:url");
const home =
  process.env.BABEL_URL ||
  pathToFileURL(process.cwd() + "/public/holy.html").href;
(async () => {
  const b = await chromium.launch({ channel: "chrome" });
  require("node:fs").mkdirSync("raw/review", { recursive: true });
  try {
    for (const [width, lang] of [
      [1280, "en"],
      [375, "pt"],
      [320, "en"],
      [800, "pt"],
      [1240, "pt"],
    ]) {
      const p = await b.newPage({ viewport: { width, height: 880 } });
      const errors = [];
      p.setDefaultTimeout(7500);
      p.on("pageerror", (e) => errors.push(e.message));
      const shot = async (n) => {
        await p.evaluate(() => document.fonts.ready);
        assert.deepEqual(errors, []);
        await p.screenshot({ path: "raw/review/" + n + width + ".png" });
        assert(
          await p.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth,
          ),
          n + width,
        );
      };
      await p.goto(pageURL(home, "/holy/homily", lang));
      await p.waitForSelector(".ritual");
      await shot("homily");
      assert.equal(await p.locator(".rite-current [data-speech]").count(), 88);
      assert.equal(await p.locator(".ritual").count(), 37);
      assert.equal(await p.locator(".rite-earlier [data-speech]").count(), 45);
      const bread = p.locator('[data-speech="rite-32-lines-0"]');
      const wine = p.locator('[data-speech="rite-32-lines-1"]');
      assert.match(await bread.textContent(), /given up for you\.$/);
      assert.match(
        await wine.textContent(),
        /eternal covenant.*Do this in memory of me\.$/,
      );
      await bread.evaluate((e) => e.scrollIntoView({ block: "center" }));
      await shot("consecration");
      await p
        .locator(".rite-meta details:not(.citations) summary")
        .nth(1)
        .click();
      await shot("prior");
      if (process.env.LIVE_SPEECH && width === 1280) {
        for (const key of [
          "rite-3-lines-0",
          "rite-4-lines-1",
          "rite-40-lines-0",
        ]) {
          const line = p.locator('[data-speech="' + key + '"]');
          await line.click();
          await p.waitForFunction(
            () =>
              document.querySelector("#speech-status").textContent ===
              "Playing",
            null,
            { timeout: 35000 },
          );
          await shot("play-" + key);
          await p.waitForFunction(
            () => !document.querySelector("#speech-status").textContent,
            null,
            { timeout: 15000 },
          );
        }
      }
      const tab = async (key) =>
        p.locator('.reading-tabs [href="/holy/homily/' + key + '"]').click();
      await tab("history");
      await p.waitForSelector(".rite-change");
      assert.equal(await p.locator(".rite-change").count(), 18);
      await shot("history");
      await tab("preaching");
      await p.waitForSelector(".history-pair .history-record", {
        state: "attached",
      });
      assert.equal(await p.locator(".history-pair").count(), 8);
      assert.equal(await p.locator(".history-record").count(), 16);
      await shot("preaching");
      await p.locator('nav [href="/holy/connections"]').click();
      await p.locator('.section-switch [href="/holy/interpret"]').click();
      assert.deepEqual(
        await p
          .locator("nav a")
          .evaluateAll((links) => links.map((a) => a.getAttribute("href"))),
        [
          "/holy",
          "/holy/books",
          "/holy/manuscripts",
          "/holy/evidence",
          "/holy/connections",
          "/holy/religions",
          "/holy/church",
          "/holy/prayers",
          "/holy/homily",
          "/holy/sources",
        ],
      );
      await p.waitForSelector("#answers");
      await shot("readings");
      assert.equal(await p.locator("#minimum").count(), 0);
      await p.locator("#reading .citations summary").click();
      assert.equal(await p.locator("#answers article").count(), 3);
      await p.fill("#quote-search", lang === "pt" ? "Joao 1,1" : "John 1:1");
      await p.locator("#found a").click();
      await p.waitForFunction(
        () => Site.path() === "/holy/interpret/john/1/1",
      );
      await p.waitForSelector('a[href*="questions/13375"]', {
        state: "attached",
      });
      assert.equal(await p.locator("#answers article").count(), 2);
      await p.fill("#quote-search", lang === "pt" ? "Lucas 15,11" : "Luke 15:11");
      await p.locator("#found a").click();
      await p.waitForFunction(
        () => Site.path() === "/holy/interpret/luke/15/11",
      );
      await p.waitForSelector(".study");
      assert.equal(await p.locator(".study table").count(), 2);
      assert.equal(await p.locator(".dispute").count(), 4);
      assert.equal(await p.locator(".turns > li").count(), 30);
      assert.equal(await p.locator(".turns .setting").count(), 23);
      assert.equal(await p.locator(".turns .note").count(), 8);
      for (const a of await p.locator(".contents a").all())
        assert.equal(await p.locator(await a.getAttribute("href")).count(), 1);
      assert.equal(await p.locator(".contents a").count(), 8);
      await p.locator('.contents a[href="#question-4"]').click();
      await p.waitForFunction(() => {
        const y = document.querySelector("#question-4").getBoundingClientRect().top;
        return y >= 0 && y < 200;
      });
      const word = p.locator('.cite a[href="#lost-word"]');
      assert.equal(await word.count(), 1);
      await p.locator(".turns details").filter({ has: word }).locator("summary").click();
      await word.click();
      await p.waitForFunction(() => {
        const y = document.querySelector("#lost-word").getBoundingClientRect().top;
        return y >= 0 && y < 200;
      });
      assert.equal(await p.locator(".turns > li").count(), 30);
      await p.locator(".turns summary").first().click();
      assert(await p.locator(".turns .cite a").first().isVisible());
      assert.equal(
        await p.locator('#reading .discussions a[href*="stackexchange.com"]').count(),
        3,
      );
      await shot("two-sons");
      await p.fill("#quote-search", lang === "pt" ? "Mateus 4,1" : "Matthew 4:1");
      await p.locator("#found a").click();
      await p.waitForFunction(
        () => Site.path() === "/holy/interpret/matt/4/1",
      );
      await p.waitForSelector("#spoken-word");
      assert.equal(await p.locator(".study table").count(), 2);
      assert.equal(await p.locator(".dispute").count(), 4);
      assert.equal(await p.locator(".turns > li").count(), 29);
      assert.equal(await p.locator(".turns .setting").count(), 14);
      assert.equal(await p.locator(".turns .note").count(), 13);
      assert.equal(await p.locator('.cite a[href="#spoken-word"]').count(), 3);
      assert.equal(await p.locator(".contents a").count(), 8);
      for (const a of await p.locator(".contents a").all())
        assert.equal(await p.locator(await a.getAttribute("href")).count(), 1);
      await shot("desert");
      await p.fill(
        "#quote-search",
        lang === "pt" ? "no princípio" : "in the beginning God created",
      );
      await shot("phrase");
      await p.locator("#found a").first().click();
      await p.waitForFunction(() => Site.path() === "/holy/interpret/gen/1/1");
      await p.locator('nav [href="/holy/books"]').click();
      await p.locator('.section-switch [href^="/holy/authors/"]').click();
      await p.waitForSelector("#author-detail");
      await shot("author");
      assert.equal(await p.locator(".author-list a").count(), 73);
      await p.fill("#find-author", lang === "pt" ? "romanos" : "romans");
      await p.locator('.author-list a[href="/holy/authors/rom"]').click();
      await p.waitForFunction(() => Site.path() === "/holy/authors/rom");
      await p.waitForSelector(
        '.author-list a[aria-current][href="/holy/authors/rom"]',
      );
      await shot("romans");
      await p.locator('nav [href="/holy/connections"]').click();
      await p.waitForSelector("#xref-until");
      await p.selectOption("#xref-level", "2");
      await p.selectOption("#xref-until", "-500");
      assert(
        Number((await p.locator(".arc-count").innerText()).split(/\s/)[0]) < 40,
      );
      await p.selectOption("#xref-until", "-1");
      await p.selectOption("#xref-level", "3");
      await p.waitForSelector(".arc-count");
      assert.match(await p.locator(".arc-count").innerText(), /^3\D/);
      await p.reload();
      await p.waitForSelector(".arc-count");
      assert.equal(await p.locator("#xref-level").inputValue(), "3");
      assert.deepEqual(errors, []);
      await p.close();
      console.log(width, lang, "passed");
    }
  } finally {
    await b.close();
  }
})();
