const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const base = process.env.BABEL_URL || "http://localhost:8787/";
const origin = "https://babel.ac";
fs.mkdirSync("raw/review", { recursive: true });
(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  try {
    const errors = [];
    const page = await browser.newPage({
      javaScriptEnabled: false,
      viewport: { width: 1250, height: 840 },
    });
    page.setDefaultTimeout(15000);
    const urls = [
      ["/", "Constitution"],
      ["/constitution", "Brazil"],
      ["/constitution/origins", "Carthage"],
      ["/constitution/brazil", "housing"],
      ["/constitution/correlation", "Pearson"],
      ["/constitution/scenarios", "2076"],
      ["/constitution/compare", "Brazil"],
      ["/constitution/quiz", "provision"],
      ["/constitution/method", "provisions"],
      ["/holy", "Gehenna"],
      ["/holy/bible", "How the Bible took shape"],
      ["/holy/translations/christ", "Christ"],
      ["/holy/translations/hell/every-place", "Matthew 16:18"],
      ["/holy/books/catholic/dan", "Daniel"],
      ["/holy/authors/rom", "Paul"],
      ["/holy/books/dispute", "4Q196"],
      ["/holy/books/contradictions", "Leviticus 18:22"],
      ["/holy/books/contradictions/abortion", "Exodus 21:22"],
      ["/holy/books/contradictions/contraception", "Genesis 38:8"],
      ["/holy/books/contradictions/premarital-sex", "1 Corinthians 7:8"],
      ["/holy/religions", "Qafzeh"],
      ["/holy/religions/orthodox", "Constantinople"],
      ["/holy/religions/restoration", "Joseph Smith"],
      ["/holy/church/chart/central", "Pope Leo XIV"],
      ["/holy/church/chart/east-ukrainian", "Saint Josaphat"],
      ["/holy/church/person/bbarmar", "Paróquia Imaculada Conceição"],
      ["/holy/church/history/pope", "pope"],
      [
        "/holy/church/person/local-joao_paulo_ferreira_ielo",
        "João Paulo Ferreira Ielo",
      ],
      ["/holy/church/see/1534", "São João da Boa Vista"],
      ["/holy/church/changes", "Appointment"],
      ["/holy/church/coverage", "Parish coverage"],
      ["/holy/manuscripts/psalm-110", "Psalm"],
      ["/holy/connections/gen", "Genesis"],
      ["/holy/interpret/john/1/1", "In the beginning"],
      ["/holy/homily/history", "Amen"],
      ["/holy/prayers/rosary", "Rosary"],
    ];
    const titles = new Set(),
      descriptions = new Set();
    for (const [path, text] of urls) {
      const res = await page.goto(new URL(path, base).href, {
        waitUntil: "domcontentloaded",
      });
      assert.equal(res.status(), 200, path);
      assert.equal(new URL(res.url()).pathname, path);
      assert.equal(
        await page.locator("link[rel=canonical]").getAttribute("href"),
        origin + path,
      );
      const title = await page.title();
      if (path === "/") {
        assert.equal(title, "Babel — How key texts evolve");
        assert.equal(await page.locator("main h1").textContent(), title);
        assert.equal(
          await page
            .locator('meta[name="twitter:title"]')
            .getAttribute("content"),
          title,
        );
      }
      const description = await page
        .locator("meta[name=description]")
        .getAttribute("content");
      assert.equal(
        await page.locator('meta[property="og:title"]').getAttribute("content"),
        title,
      );
      assert.equal(
        await page
          .locator('meta[property="og:description"]')
          .getAttribute("content"),
        description,
      );
      assert.equal(
        await page.locator('meta[property="og:url"]').getAttribute("content"),
        origin + path,
      );
      assert(
        (await page.locator("main").textContent())
          .toLowerCase()
          .includes(text.toLowerCase()),
        path,
      );
      assert.equal(await page.locator('a[href^="/#"]').count(), 0);
      if (["/constitution/compare", "/constitution/correlation"].includes(path)) {
        assert.equal(await page.inputValue("#scope"), "Include verified texts");
      }
      if (path === "/holy/books/dispute") {
        assert.equal(await page.locator(".canon-case").count(), 3);
        assert.match(
          await page.locator("#prayer-for-the-dead").innerText(),
          /Westminster/,
        );
        assert.match(await page.locator("#saints").innerText(), /Jeremiah/);
        assert.match(await page.locator("#angels").innerText(), /Raphael/);
      }
      if (path === "/holy/church/chart/central") {
        const note = page.locator("#organization .branch-record");
        assert.equal(await note.isVisible(), false);
        await page.locator("#organization > details > summary").click();
        await note.locator("summary").click();
        assert(await note.locator("a").first().isVisible());
      }
      titles.add(title);
      descriptions.add(description);
    }
    assert.equal(titles.size, urls.length);
    assert.equal(descriptions.size, urls.length);
    for (const [from, to] of [
      ["/bible", "/holy"],
      ["/bible/", "/holy"],
      ["/bible.html", "/holy"],
      ["/bible/origins", "/holy/bible"],
      ["/bible/church/chart/dtoro", "/holy/church/chart/dtoro"],
      ["/bible/manuscripts/psalm-110", "/holy/manuscripts/psalm-110"],
      ["/bible/connections/matt", "/holy/connections/matt"],
      ["/bible/homily/texts", "/holy/homily/history"],
    ]) {
      const query = "?lang=pt&chapter=4&verse=4&to=deut";
      const r = await page.request.get(new URL(from + query, base).href, {
        maxRedirects: 0,
      });
      assert.equal(r.status(), 301, from);
      assert.equal(
        new URL(r.headers().location, base).href,
        new URL(to + query, base).href,
        from,
      );
    }
    await page.close();
    console.log("Direct HTML and metadata passed with JavaScript disabled");
    for (const [width, lang, colorScheme] of [
      [1280, "en", "light"],
      [375, "pt", "dark"],
    ]) {
      const p = await browser.newPage({
        viewport: { width, height: 900 },
        locale: lang,
        colorScheme,
      });
      p.setDefaultTimeout(12000);
      p.on("pageerror", (e) => errors.push(e.message));
      p.on("response", (r) => {
        if (r.status() >= 400 && r.url().startsWith(base)) errors.push(r.url());
      });
      const go = (path) =>
        p.goto(new URL(path, base).href, { waitUntil: "domcontentloaded" });
      const check = async (path) => {
        await p.waitForFunction(
          ({ path, origin }) =>
            location.pathname === path &&
            document.querySelector("link[rel=canonical]").href === origin + path,
          { path, origin },
        );
        assert.equal(new URL(p.url()).hash, "");
        assert.equal(
          await p.title(),
          await p.locator('meta[property="og:title"]').getAttribute("content"),
        );
      };
      const shot = async (n) => {
        await p.evaluate(() => document.fonts.ready);
        await p.screenshot({ path: "raw/review/" + n + width + ".png" });
        assert(
          await p.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth + 1,
          ),
          n,
        );
      };
      await go("/books/catholic/dan?editions=pt");
      await check("/holy/books/catholic/dan");
      assert.equal(new URL(p.url()).searchParams.get("editions"), "pt");
      await go("/");
      await go("/#origins");
      await check("/holy/bible");
      await go("/#books/catholic/dan");
      await check("/holy/books/catholic/dan");
      await p.click(".book-writer");
      await check("/holy/authors/dan");
      await p.goBack();
      await check("/holy/books/catholic/dan");
      await p.goForward();
      await check("/holy/authors/dan");
      await p.reload();
      await check("/holy/authors/dan");
      const dispute = "/holy/books/dispute";
      await p.click('.section-switch a[href$="dispute?book=dan"]');
      await check(dispute);
      await p.waitForSelector("#canon-dan[open]");
      assert(
        await p
          .locator("#canon-dan")
          .evaluate((el) => el.getBoundingClientRect().top < innerHeight),
      );
      await p.reload();
      await check(dispute);
      await p.waitForSelector("#canon-dan[open]");
      await p.click('#canon-dan a[href^="/holy/books/"]');
      await check("/holy/books/catholic/dan");
      await p.click('.section-switch a[href$="dispute?book=dan"]');
      await check(dispute);
      await p.click(".section-switch a[aria-current]");
      await check(dispute);
      assert.equal(new URL(p.url()).searchParams.get("book"), null);
      assert.equal(await p.locator(".canon-book").count(), 9);
      assert.equal(await p.locator(".canon-history li").count(), 11);
      assert.deepEqual(
        await p.locator(".canon-shelf strong").allTextContents(),
        ["73", "66"],
      );
      assert.deepEqual(
        await p
          .locator(".canon-spines")
          .evaluateAll((rows) =>
            rows.map(
              (row) => row.querySelectorAll("span:not(.canon-gap) i").length,
            ),
          ),
        [73, 66],
      );
      assert.equal(
        await p.locator(".section-switch a[aria-current]").textContent(),
        lang === "en" ? "Dispute" : "Disputa",
      );
      await shot("dispute");
      await p.click('.canon-intro a[href="#doctrine"]');
      assert.equal(new URL(p.url()).hash, "#doctrine");
      await p.waitForFunction(
        () =>
          Math.abs(
            document.getElementById("doctrine").getBoundingClientRect().top,
          ) < 40,
      );
      await shot("doctrine");
      assert.deepEqual(
        await p
          .locator(".canon-case p a")
          .evaluateAll((links) => links.map((a) => a.pathname)),
        ["/bible/2maccabees/12", "/bible/2maccabees/15", "/bible/tobit/12"],
      );
      assert.match(
        await p.locator("#angels h4").innerText(),
        lang === "en" ? /worship angels/ : /adorar os anjos/,
      );
      await p.click("#prayer-for-the-dead .citations summary");
      assert(
        await p
          .locator('#prayer-for-the-dead a[href$="/wcf.html"]')
          .isVisible(),
      );
      await p.goBack();
      await check(dispute);
      await p.click("#canon-2macc > summary");
      await p.click("#canon-2macc .citations summary");
      assert(
        await p.locator('#canon-2macc a[href$="/2maccabees/12"]').isVisible(),
      );
      await p.click('#canon-2macc a[href^="/holy/authors/"]');
      await check("/holy/authors/2macc");
      await p.goBack();
      await check(dispute);
      if (width <= 800) {
        await p.click(".canon-skip");
        assert.equal(new URL(p.url()).hash, "#canon-history");
        await p.waitForFunction(
          () =>
            document.getElementById("canon-history").getBoundingClientRect()
              .top < 40,
        );
      }
      const topics = "/holy/books/contradictions";
      await p.click('.section-switch a[href$="/contradictions"]');
      await check(topics);
      await shot("topics");
      assert.equal(await p.locator(".topic-list a").count(), 28);
      assert.equal(await p.locator(".testament").count(), 2);
      const chooser = async () => {
        if (width <= 820) await p.click("#topic-toggle");
      };
      await chooser();
      await p.fill(
        ".topic-tools input",
        lang === "pt" ? "contracepcao" : "contraception",
      );
      assert.equal(await p.locator(".topic-list a:visible").count(), 1);
      await p.click('.topic-list a[href$="/contraception"]');
      await check(topics + "/contraception");
      await chooser();
      await p.fill(".topic-tools input", "");
      await p.selectOption(".topic-tools select", "change");
      assert(await p.locator('.topic-list a[href$="/divorce"]').isVisible());
      assert(
        !(await p.locator('.topic-list a[href$="/abortion"]').isVisible()),
      );
      await p.click('.topic-list a[href$="/divorce"]');
      await check(topics + "/divorce");
      await chooser();
      assert.equal(await p.inputValue(".topic-tools select"), "change");
      await p.selectOption(".topic-tools select", "");
      await p.click('.topic-list a[href$="/abortion"]');
      await check(topics + "/abortion");
      await p.goBack();
      await check(topics + "/divorce");
      await p.reload();
      await check(topics + "/divorce");
      await go("/holy/church");
      await p.waitForSelector(".org-pope");
      assert.equal(
        await p.locator("main h1").textContent(),
        lang === "en" ? "The Catholic Church" : "A Igreja Católica",
      );
      assert.deepEqual(
        await p.locator(".church-page .reading-tabs a").allTextContents(),
        lang === "en"
          ? ["Org Chart", "Career changes", "History", "Coverage"]
          : ["Organograma", "Carreiras", "História", "Cobertura"],
      );
      await shot("newchart");
      await go("/#church/person/local-joao_paulo_ferreira_ielo");
      await check("/holy/church/person/local-joao_paulo_ferreira_ielo");
      await p.waitForSelector(".path-target");
      await go("/#connections/gen/1/1/john");
      await check("/holy/connections/gen");
      assert.equal(new URL(p.url()).searchParams.get("to"), "john");
      await go("/bible/church/history/pope#change-infallibility");
      assert.equal(new URL(p.url()).pathname, "/holy/church/history/pope");
      assert.equal(new URL(p.url()).hash, "#change-infallibility");
      await p.waitForFunction(
        () =>
          document
            .getElementById("change-infallibility")
            .getBoundingClientRect().top < innerHeight,
      );
      await p.click("#pages-link");
      await check("/pages");
      await p.waitForSelector("#find-page");
      await shot("directory");
      await p.fill("#find-page", "Joao Paulo Ferreira Ielo");
      await shot("directoryfound");
      await p.click(
        '.page-list a[href="/holy/church/person/local-joao_paulo_ferreira_ielo"]',
      );
      await check("/holy/church/person/local-joao_paulo_ferreira_ielo");
      await go("/");
      await p.evaluate(() =>
        Promise.all(Array.from(document.images, (img) => img.decode())),
      );
      await p.waitForSelector(".volume img");
      assert.equal(
        await p.locator('.volume[href="/holy"] span').textContent(),
        lang === "en" ? "Holy" : "Sagrado",
      );
      await shot("sitehome");
      await p.click('a[href="/constitution"]');
      await check("/constitution");
      await shot("constitutional");
      await p.click(".opening");
      await check("/constitution/origins");
      await shot("first");
      await p.click(".back");
      await p.fill("#country-search", "brasil");
      await p.click('.country-list a[href="/constitution/brazil"]');
      await check("/constitution/brazil");
      await shot("constitution-brazil");
      await p.goBack();
      await check("/constitution");
      await p.waitForFunction(
        () =>
          document.querySelectorAll(".country-list li:not([hidden])").length ===
          1,
      );
      await p.goForward();
      await check("/constitution/brazil");
      await p.click("#event-order");
      assert.equal(await p.locator("time").first().innerText(), "1824");
      await p.click("#event-order");
      assert.equal(await p.locator("time").first().innerText(), "2026");
      await p.click(".brand");
      await check("/");
      await p.click('a[href="/holy"]');
      await check("/holy");
      await p.waitForFunction(
        (expected) =>
          document.documentElement.lang === expected &&
          typeof Site !== "undefined",
        lang === "pt" ? "pt-BR" : "en",
      );
      await p.waitForSelector(".diagram .chart svg path", { state: "attached" });
      await p.waitForSelector(".diagram .chart .node");
      await shot("holy");
      await p.click('a[href="/holy/translations/god"]');
      await check("/holy/translations/god");
      await p.click('a[href="/holy/manuscripts/psalm-110"]');
      await check("/holy/manuscripts/psalm-110");
      await p.evaluate(() =>
        Promise.all(
          [...document.querySelectorAll(".fragment img")].map((x) =>
            x.decode(),
          ),
        ),
      );
      await shot("deep");
      await p.close();
      console.log(
        "Clean URLs, legacy links, browser history and anchors passed",
        width,
      );
    }
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
})();
