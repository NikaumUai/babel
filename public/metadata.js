"use strict";
// Shared by the HTML build and in-browser navigation. Keep the public English
// metadata stable when the reader changes interface language or filters.
const sections = {
  "/": [
    "Babel — How key texts evolve",
    "Compare constitutional amendments across countries and trace the history of sacred texts, religious traditions and institutions.",
  ],
  "/constitution": [
    "Constitutional history by country",
    "Find constitutional changes by country, examine the origins of written constitutions and compare the legal effects of individual amendments.",
  ],
  "/constitution/compare": [
    "Compare two constitutions",
    "Match coded provisions in two national constitutions. Flip through seven dimensions and check shared rights, differences and article references.",
  ],
  "/constitution/scenarios": [
    "Fifty years of constitutional change",
    "Chart social protections and constitutional word counts from 2026 to 2076 under historical trends. Test past amendment rates against observed changes.",
  ],
  "/constitution/quiz": [
    "Which constitution is it?",
    "Match each constitutional provision to a country and check the article reference. Play with random pairs or choose two countries.",
  ],
  "/constitution/correlation": [
    "Correlation between constitutional features",
    "Compare seven constitutional dimensions with HDI and tax revenue as a percentage of GDP. Change the year or weights and inspect the underlying provisions.",
  ],
  "/constitution/method": [
    "How Babel scores constitutional provisions",
    "Review the coding rules for social protections, liberties, elections and other dimensions. Learn how coverage limits affect comparisons between countries.",
  ],
  "/constitution/origins": [
    "What was the first constitution?",
    "Compare Aristotle’s account of Carthage, San Marino’s statutes, the Instrument of Government and the signed US Constitution. Which dates count and why?",
  ],
  "/holy": [
    "Holy texts and religious traditions",
    "Compare Bible translations with ancient manuscripts, trace the origins of prayers, and explore the history of religious traditions and the Catholic Church.",
  ],
  "/holy/translations/hell/every-place": [
    "How many hells are in your Bible?",
    "Follow the 88 places where the Hebrew and Greek name Sheol, Hades, Gehenna or Tartarus through eleven Bibles, from the Latin Vulgate to modern English and Portuguese.",
  ],
  "/holy/books": [
    "Books of the Bible and their dates",
    "Compare the Torah, Tanakh, Protestant and Catholic collections. Follow the evidence for when each book was written, copied and included.",
  ],
  "/holy/books/dispute": [
    "Why do Catholic Bibles have 73 books and most Protestant Bibles 66?",
    "Compare the seven disputed books and the longer versions of Esther and Daniel. See how Catholics and Protestants read passages on prayer for the dead, saints and angels.",
  ],
  "/holy/authors": [
    "Who wrote the books of the Bible?",
    "Compare traditional authorship with textual clues and scholarly proposals for 73 biblical books, with sources for each assessment.",
  ],
  "/holy/evidence": [
    "Historical evidence for Jesus",
    "Compare Paul, Josephus and Tacitus, examine early manuscript images and distinguish the name Jesus from the title Christ.",
  ],
  "/holy/bible": [
    "How the Bible took shape",
    "Follow the transmission of biblical texts from early Hebrew records to printed Bibles and modern translations through dated comparisons.",
  ],
  "/holy/sources": [
    "Sources for biblical manuscript research",
    "Find editions, transcriptions, verse references, archives and scholarly sources behind Babel’s comparisons of ancient texts.",
  ],
  "/holy/manuscripts": [
    "Biblical manuscripts and the ending of Mark",
    "Examine Mark 16 in Codex Sinaiticus. Compare the ending with the Textus Receptus and inspect the Greek transcription against the manuscript.",
  ],
  "/holy/manuscripts/psalm-110": [
    "Psalm 110 in Hebrew and Greek",
    "Compare the divine name and the two lords in Psalm 110 using images of the Aleppo Codex and Codex Sinaiticus.",
  ],
  "/holy/manuscripts/romans": [
    "How secure is each word of Romans?",
    "Choose a verse of Romans to see which Greek words the earliest copies agree on, which they dispute, and which distinctions a translation blurs.",
  ],
  "/holy/manuscripts/galatians": [
    "How secure is each word of Galatians?",
    "Choose a verse of Galatians to see where the earliest Greek copies agree or differ, word by word, with the manuscripts behind each reading.",
  ],
  "/holy/manuscripts/ephesians": [
    "How secure is each word of Ephesians?",
    "Choose a verse of Ephesians to compare the earliest Greek copies word by word and find the other Greek words behind the same English word.",
  ],
  "/holy/connections": [
    "Bible cross-references by chapter and verse",
    "Explore the connections between 1,189 chapters. Read paired passages and distinguish documented quotations from editorial associations.",
  ],
  "/holy/interpret": [
    "Bible verse search and interpretations",
    "Find a biblical passage by reference or phrase and compare published interpretations, cited sources and related verses.",
  ],
  "/holy/homily": [
    "Spoken words of the Roman Mass",
    "Follow the priest, deacon and congregation through recurring prayers and responses of the Roman Rite. Listen to the spoken parts and compare earlier wording.",
  ],
  "/holy/homily/preaching": [
    "Origins and history of the homily",
    "Who explained the reading? Compare synagogue accounts, early Christian preaching and later rules for the homily.",
  ],
  "/holy/homily/history": [
    "How the words of the Mass changed",
    "Compare earlier and later words and speakers in the Roman Mass, from the first Amen to the dismissal. Hear each version and check the sources.",
  ],
  "/holy/homily/1844": [
    "Mass responses in the 1844 server’s manual",
    "Compare Gahan’s 1844 instructions for altar servers with modern spoken responses in the Roman Rite.",
  ],
  "/holy/prayers": [
    "The Lord’s Prayer and the history of Christian prayers",
    "Compare Matthew and Luke, trace the ending of the Lord’s Prayer and explore the origins and revisions of ten prayers and creeds.",
  ],
  "/holy/religions": [
    "A family tree of world religions",
    "Trace the branches of world religions. Each dot on a selected path links a tradition or event with a date, historical context and sources.",
  ],
  "/holy/church": [
    "The Catholic Church · Org Chart",
    "Trace Catholic offices from the pope through dioceses and parishes. Find clergy by name or place and inspect their documented career records.",
  ],
  "/holy/church/coverage": [
    "Catholic parish directory coverage and missing clergy records",
    "Check which Catholic jurisdictions list named parish clergy, see unresolved directory lookups and inspect the sources for each parish.",
  ],
  "/holy/church/changes": [
    "Career changes in the Catholic Church",
    "Search announcements of appointments, resignations, transfers and other changes in Church offices by person, place and year.",
  ],
  "/holy/church/history": [
    "History of Catholic Church governance",
    "Compare earlier and later records of leadership, councils, papal authority, missions and participation in Catholic institutions.",
  ],
  "/holy/church/world": [
    "World index of Catholic dioceses",
    "Find dioceses and other Catholic jurisdictions by region, name or country and explore the geographic groups and sources.",
  ],
  "/holy/church/east": [
    "Eastern Catholic Churches",
    "Compare the traditions, governance and historical records of Eastern Catholic Churches in communion with Rome.",
  ],
  "/holy/church/pope": [
    "The pope and the governance of the Church",
    "Explore the roles of the pope, Curia, Synod of Bishops and College of Cardinals, with links to institutional sources.",
  ],
  "/holy/church/counsel": [
    "Advisory bodies of the Catholic Church",
    "How do the College of Cardinals and the Synod of Bishops advise the pope? Compare their functions and sources.",
  ],
  "/holy/church/curia": [
    "Roman Curia offices and leadership",
    "Explore the functions and leadership of the Roman Curia. Find dicasteries, tribunals and other offices by name.",
  ],
  "/holy/church/diocese/atl": [
    "Archdiocese of Atlanta",
    "Browse pastors, parishes and Church offices in the Archdiocese of Atlanta and check the local sources for each record.",
  ],
  "/holy/church/diocese/sj": [
    "Diocese of São João da Boa Vista",
    "Find priests and parishes of São João da Boa Vista in Brazil, including Mogi Guaçu, and inspect local clergy records.",
  ],
  "/pages": [
    "Babel page directory",
    "Browse all research pages by subject, including constitutional histories, manuscript comparisons, biblical books, prayers, Church jurisdictions and clergy records.",
  ],
};
const seeNames = new Set(),
  multipleSees = new Set();
for (const [, name] of window.BABEL["church-atlas"].rows) {
  if (seeNames.has(name)) multipleSees.add(name);
  seeNames.add(name);
}
function metadata(model) {
  const path = Site.path(),
    [section, key, id, sub] = Site.parts();
  const book = (k) => db["books-ot"][k] || db["books-nt"][k];
  const finish = (title, desc) => ({
    title: path === "/" ? title : title + " | Babel",
    description: desc.replace(/\s+/g, " ").trim(),
    url: Site.origin + path,
  });
  if (Object.hasOwn(sections, path)) return finish(...sections[path]);
  if (section === "constitution") {
    const row = window.Constitutions?.[key];
    if (row) {
      const years = row.start + "–" + row.end;
      const topic = row.events.length
        ? "Constitutional events"
        : "Constitutional records";
      return finish(
        row.en + " · Constitutional history",
        topic +
          " for " +
          row.en +
          " (" +
          years +
          "). Review the available sources and gaps in coverage.",
      );
    }
  }
  if (section === "religions") {
    const row = db.lineages.find((r) => r.id === key);
    if (row)
      return finish(
        row.name.en + " · " + row.date.en,
        row.name.en + " · " + row.stage.en + " " + row.today.en,
      );
  }
  if (section === "translations" && Object.hasOwn(texts(), key)) {
    const [label, question, desc] = texts()[key];
    return finish(label + " in Bible translations", question + " " + desc);
  }
  if (section === "manuscripts") {
    const w = db.witnesses.find((w) => w.id === key);
    if (w)
      return finish(
        w.ref.en + " · " + w.title.en,
        "Compare " +
          w.ref.en +
          " in " +
          w.earlyName.en +
          " and " +
          w.lateName.en +
          ". Read the Greek alongside the manuscript image and inspect the textual variant.",
      );
  }
  if (section === "prayers") {
    const p = [...db["prayers-liturgy"], ...db["prayers-devotion"]].find(
      (p) => p.id === key,
    );
    if (p) return finish(p.name.en + " · Origins and revisions", p.origin.en);
  }
  if (section === "books" && key === "contradictions") {
    const row = db.contradictions[id || "homosexuality"];
    if (row) return finish(
      row.topic.en + " · Biblical contradictions",
      row.question.en + " " + row.reading.en,
    );
    return;
  }
  if (section === "books") {
    const collection = db.collections.sets[key],
      joined = db.collections.joined[id];
    if (!collection) return;
    if (!id)
      return finish(collection.en + " · Book timeline", collection.about.en);
    const item = sub ? book(sub) : joined || book(id);
    if (item)
      return finish(
        item.en + " in the " + collection.en,
        "Explore " +
          item.en +
          " in the " +
          collection.en +
          ". " +
          (item.about?.en ||
            "Compare the dates and sources for " +
              joined.parts.map((k) => book(k).en).join(", ") +
              "."),
      );
  }
  if (section === "authors" && book(key))
    return finish(
      "Who wrote " + book(key).en + "?",
      book(key).en + " · " + db.authors[key].assessment.en,
    );
  if (section === "connections" && book(key))
    return finish(
      book(key).en + " cross-references",
      "Trace links between " +
        book(key).en +
        " and other biblical books. Compare the verses and check the evidence for quotations.",
    );
  if (section === "interpret" && book(key)) {
    const ref = book(key).en + " " + id + ":" + sub;
    const item = db.interpretations.cases.find((x) =>
      x.refs.includes([key, id, sub].join(".")),
    );
    if (item)
      return finish(
        ref + " · Text and interpretations",
        item.question
          ? item.question.en +
              " Read " +
              ref +
              " and follow four disputes over forgiveness, the lost coin and the elder son, from Tertullian to today."
          : "Read " + ref + " and compare interpretations. " + item.answers[0].en,
      );
  }
  if (section !== "church") return;
  if (key === "history") {
    const topics = {
      bishops: "Local bishops",
      pope: "Papal authority",
      east: "Eastern and Western churches",
      missions: "Missions and empire",
      participation: "Participation in Church governance",
    };
    const record = db["church-history"].find((x) => x.topic === id);
    if (record)
      return finish(
        topics[id] + " · Church history",
        record.title.en +
          " Compare dated records on " +
          topics[id].toLowerCase() +
          " and follow the primary sources.",
      );
  }
  if (key === "parish") {
    const p = db["church-parishes"].find((p) => p.id === id);
    if (p)
      return finish(
        p.name + " · " + p.city,
        "Find the clergy and diocesan connections of " +
          p.name +
          " in " +
          p.city +
          ". Consult the parish directory and its sources.",
      );
  }
  if (key === "see") {
    const a = db["church-atlas"],
      row = a.rows[id];
    if (row) {
      const [area, group] = a.groups[row[0]];
      return finish(
        row[1] + " · " + (multipleSees.has(row[1]) ? group : area),
        "Find " +
          row[1] +
          " in the Catholic geographic index for " +
          group +
          ", " +
          area +
          ". Check related jurisdictions and the source record.",
      );
    }
  }
  if (key === "person") {
    const p = model?.people.get(id);
    if (p) {
      const role = p.role + (p.local ? ", " + p.place : "");
      return finish(
        p.name + " · " + role,
        "Explore the career records, Church offices and sources for " +
          p.name +
          ", " +
          role +
          ".",
      );
    }
  }
  if (key === "chart") {
    const g = model?.groups.get(id);
    if (g) {
      const sameName = g.parent?.children.some(
        (s) => s !== g && s.name === g.name,
      );
      const place = [
        ...new Set(
          [
            g.name,
            g.parish?.city || (sameName && g.people[0]?.name),
            g.parent?.name,
            g.parent?.parent?.name,
          ].filter(Boolean),
        ),
      ].join(" · ");
      return finish(
        place + " · Catholic directory",
        "Explore " +
          place +
          " in the Church organization chart and follow the linked offices, people and source records.",
      );
    }
  }
}
function updateMetadata(model) {
  const info = metadata(model);
  if (!info) return;
  document.title = info.title;
  document.querySelector('link[rel="canonical"]').href = info.url;
  for (const tag of document.querySelectorAll("meta[data-page]"))
    tag.content = info[tag.dataset.page];
}
