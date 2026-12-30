# How much did a text change by copying, and how much by translation?

**Translation blurred about ten times as many words as centuries of copying changed.** A typical Greek copy from the 12th century or later differs from the modern edition in 1.4% of its nouns, verbs, adjectives and adverbs (95% range 1.2% to 1.7%). In a typical translation, a careful reader cannot tell which Greek word stood there for about 18.5% of them (14.6% to 24.7%). Measured against the oldest manuscript instead of the modern edition, copies differ in 4.1%, and the ratio falls to between four and five. This holds for Paul's letters to the Romans, Galatians and Ephesians.

**Who can use it.** Anyone whose argument rests on one word: a preacher, a teacher, a student, a translator, a journalist checking a claim.

**What they would do differently.** Look the word up first, on the pages for [Romans](https://babel.ac/holy/manuscripts/romans), [Galatians](https://babel.ac/holy/manuscripts/galatians) and [Ephesians](https://babel.ac/holy/manuscripts/ephesians). If it is secure, stop worrying about the manuscripts and ask what the translation hides. If it is disputed, say so, and name the copies on each side.

![A typical Greek copy of any century differs in one to two percent of content words. Eight translations range from 21 to 44 percent as sorted by the program. After rereading, the typical translation is 18.5 percent.](how-texts-changed.svg)

## Which words are secure

We compared the copies made to the end of the 9th century. A word is **secure** if no two independent early copies share a different reading. It is **open** if they differ in spelling, order, a small word or a shade. It is **disputed** if they differ in a way that can change the meaning. A phrase that the same copies leave out counts as one dispute, so its little words are disputed too.

| Letter | Words | Secure | Open | Disputed |
| --- | --- | --- | --- | --- |
| Romans | 7,055 | 89.5% (88.4 to 90.5) | 7.1% | 3.4% (2.7 to 4.2) |
| Galatians | 2,226 | 85.0% (83.1 to 86.8) | 10.8% | 4.2% (3.2 to 5.5) |
| Ephesians | 2,416 | 86.8% (85.3 to 88.3) | 9.3% | 3.9% (3.1 to 4.8) |
| All three | 11,697 | 88.1% (87.3 to 88.8) | 8.3% | 3.7% (3.2 to 4.2) |

About two verses in three have no disputed word. If a single early copy is enough to raise a doubt, only 64.1% of the words are secure and 18.3% are disputed. Those extra doubts rest on a single copy each. Codex Claromontanus is related to Augiensis and Boernerianus. If the three count as one copy, 3.0% of the words are disputed.

The dispute matters most where a word carries the argument. In Romans 5:1 the early copies split between "we have peace" and "let us have peace". In Romans 10:17 they split between the word of Christ and the word of God. In Ephesians 5:9 they split between the fruit of light and the fruit of the Spirit. The pages list the twelve most divided words of each letter.

Westcott and Hort wrote in 1881 that at least seven eighths of the words of the New Testament were beyond doubt ([quoted by M. Heide, 2009, page 65](https://sacrascripta.reviste.ubbcluj.ro/publicatii/sacra_scripta/2009/1/martin%20heide.pdf)). Our 88% is close, though it rests on another definition.

## Copying

We used 309 witnesses, including fragments and commentaries. The figures by century use those that preserve half of a letter or more.

| Century | Copies | Content words not kept, typical copy |
| --- | --- | --- |
| 2nd to 5th | 5 | 1.2% (1.0 to 2.9) |
| 6th | 1 | 2.0% |
| 9th | 15 | 1.5% (1.2 to 1.6) |
| 10th | 21 | 1.6% (1.1 to 1.7) |
| 11th | 31 | 1.3% (1.0 to 1.6) |
| 12th | 42 | 1.3% (1.2 to 1.5) |
| 13th | 43 | 1.4% (1.2 to 1.6) |
| 14th | 49 | 1.5% (1.3 to 1.8) |
| 15th | 28 | 1.6% (1.2 to 1.8) |
| 16th to 17th | 15 | 1.8% (1.4 to 2.6) |

**Changes did not pile up.** From the 9th to the 17th century the share moves by −0.04 points per century (−0.17 to +0.07). One likely reason is that most later copies share one common form of the text, so they do not add up a long chain of errors.

In every 100 words of a typical 12th-century copy, about 0.6 differ in spelling, 0.6 in order, 0.7 in an article, 0.8 in a connective, 1.3 in a shade and 1.7 in meaning.

## Translation

We gave each translation to a careful reader, played by a program. The reader knows how that translator rendered every Greek word in every other chapter of the New Testament. It then picks the likeliest Greek word for the rendering in front of it. If it picks another word, the distinction did not survive.

**A blurred word is not a mistake.** Greek has two words for "know" and English has one. A faithful translation can still hide the difference.

| Translation | Greek word recovered | Near | Different | Missing |
| --- | --- | --- | --- | --- |
| Young, 1862 | 78.7% | 12.7% | 7.8% | 0.9% |
| Van Dyck, Arabic, 1865 | 73.8% | 11.2% | 7.2% | 7.8% |
| King James, 1611, in the text of 1769 | 73.4% | 15.2% | 8.9% | 2.6% |
| Reina-Valera, Spanish, 1909 | 72.5% | 12.2% | 9.7% | 5.6% |
| Berean, 2022 | 68.0% | 15.1% | 15.6% | 1.4% |
| New Arabic, 2012 | 65.7% | 14.6% | 17.0% | 2.8% |
| Revised, Hindi, 2019 | 61.1% | 17.6% | 18.6% | 2.7% |
| Contemporary, Hausa, 2020 | 55.9% | 19.5% | 18.2% | 6.4% |

The program alone puts the typical loss at 29.8%. That is too high. We reread 100 of its losses one by one. 49 were clear blurs, 13 were fine shades, 3 came from a different Greek text and 35 were errors of the tool. Counting the first two groups gives 18.5%. Counting only clear blurs gives 14.6%.

No person did this rereading. The verdicts are in [reread-translations.tsv](../research/how-texts-changed/reread-translations.tsv) and wait for a reader of Greek. Three things make the figure less certain than its range suggests.

- **The program errs more in some Bibles.** The losses were real in 22 of 27 cases for the King James, 18 of 28 for the Berean, 15 of 26 for the Reina-Valera and 7 of 19 for Young. If Bibles may differ, the range widens to 12% to 26%, or 8 to 19 times the copying figure. No Arabic, Hindi or Hausa loss was reread.
- **Only losses were reread.** We never checked the words that the program counted as kept. Some of those are blurred too, so the true figure may be higher.
- **Some matches between Greek and translation have slipped to a neighbouring word.** Part of the 35 tool errors comes from this, not from the reader. A test for such slips flags 218 of 5,872 verses across the eight translations. Without them the program finds 27.9% instead of 29.8%, and 18.2% after rereading instead of 18.5%.

Translations rarely drop a word. Young leaves out 0.9% and the Berean 1.4%, against 0.7% in a typical copy. The gap comes from merging Greek words.

The Vulgate keeps 75% and the Gothic 77% of the words they cover. Their files cover 73% and 60% of the three letters, so they stand apart. The Armenian and Old Church Slavonic files have no text for these letters.

### Which distinctions survive

We chose 29 distinctions before looking. 100% means a reader can always tell the two apart. 50% is a coin toss. These figures use the whole New Testament. Almeida was matched to the Greek by computer, so its column is less reliable than the others.

| Greek | King James | Young | Berean | Almeida 1911 |
| --- | --- | --- | --- | --- |
| Gehenna and Hades (γέεννα, ᾅδης) | 50% | 100% | 100% | 61% |
| Temple precinct and sanctuary (ἱερόν, ναός) | 50% | 98% | 62% | 50% |
| Two words for "word" (λόγος, ῥῆμα) | 50% | 90% | 64% | 62% |
| Two words for "other" (ἕτερος, ἄλλος) | 55% | 55% | 54% | 56% |
| Two words for "love" (ἀγαπάω, φιλέω) | 63% | 70% | 60% | 66% |
| Two words for "know" (οἶδα, γινώσκω) | 63% | 76% | 67% | 73% |
| "You", one person or several | 99% | 99% | 58% | 85% |
| Law and commandment (νόμος, ἐντολή) | 100% | 99% | 96% | 95% |

Early Greek copies wrote one word of a pair for the other in about 0.5% of places, 214 of 40,535. More than half of those are God and Lord (θεός, κύριος).

## A second method with no guessing reader

When two English Bibles differ, how often do they translate different Greek? We took every content word of the Berean New Testament, 56,158 words. For 36% of them, the King James has no matching word in the same verse. Only **4.4%** of those (4.0% to 4.9%) sit where the two Greek texts differ. For Young it is 4.3%.

The King James Greek also has 1,167 extra content words. If every one of them counted, the share would still be under 10%. Most of the difference between these Bibles comes from English. This method matches words by their first letters, and English has changed since 1611, so the 36% is rough.

## Attempts to break the result

| Test | Copies | Translations |
| --- | --- | --- |
| Main figure, before rereading | 1.4% | 29.8% |
| Only words where four printed Greek editions agree | 0.8% | 29.1% |
| Byzantine text as the ruler | 1.3% | |
| Oldest manuscript, P46, as the ruler | 4.1% | |
| Without the most changed tenth of copies | 1.4% | |
| One copy from each close group | 1.6% | |
| Without commentaries and lectionaries | 1.2% | |
| Unknown forms all counted as lost | 1.8% | |
| All thirteen modern translations | | 38.9% |
| Without verses where the word match slipped | | 27.9% |
| Less the share of proper names the reader misses | | 23.3% |
| Words with no other example, all kept or all lost | | 26.6% or 38.5% |

- **The ranges stay apart from the 12th century on, before rereading.** The most changed copy of that age loses 7.2%. The least changed translation, Young, loses 21.3%. After rereading they can meet: the 19 cases read for Young suggest a loss of about 8%. One 11th-century copy with a commentary, 1993, loses 25.4%.
- **The reader works.** Given Greek spelling instead of a translation, it recovers 99.2%. Given shuffled renderings, it recovers 0.3% to 1.9%.
- **The comparison of copies works.** We planted 5,491 changes. It found 2,744 of 2,745 dropped, added and swapped words, 912 of 913 moved words and 887 of 913 pairs that traded places.
- **Two teams read the same manuscripts alike.** For Codex Sinaiticus, two independent transcriptions differ in 33 of 11,643 words.
- **Copies reread one by one.** Of 100 differences, 32 were a missing word, 32 another word, 24 a slip inside the same word, 10 an error of the tool and 2 the edge of a reading.

## What failed or changed from the plan

The [plan](../research/how-texts-changed/PLAN.md) was committed before any result. These parts changed.

- We added a quality gate for translations after seeing the data. The reader must recover 80% of proper names, and the file must link 90% of words and cover 90% of the text. French, Bengali, Assamese and Almeida failed it. In the Russian file the words do not line up with the Greek. All thirteen are in [results.json](../research/how-texts-changed/results.json).
- The correction from rereading was not planned. It lowers the translation figure and makes the ratio smaller, from 21 to 13. We say "about ten".
- The first sample of copy differences exposed a bug that counted swapped neighbours as missing words. We fixed it and drew a new sample.
- A last check found that verses a scribe skipped whole had been treated as damage. They now count as left out. The copying figure rose from 1.48% to 1.55% at that point. The clearest case is Romans 16:24, which Codex Sinaiticus, Vaticanus and Alexandrinus lack.
- We looked up 184 rare Greek forms one by one. They are in [forms.tsv](../research/how-texts-changed/forms.tsv).
- The reader's one setting was chosen on the Gospels and Acts. Other settings and two other readers came within two points.
- The test without commentaries was added later.
- A second check of the first version found wrong labels at well-known verses, and we changed the rules after seeing the results. A reading that sounds like the edition's word but is another dictionary word now counts as spelling, except for pronouns. This lowered the copying figure from 1.55% to 1.46%, which favours our conclusion. It also cleared Romans 1:27, where an old spelling of "males" had been read as another verb.
- We then read the 63 remaining disputes between words that sounded alike, one by one. 27 cannot change the sense in their sentence. 26 of those words are now open. Ephesians 4:28 stays disputed because of another reading. The verdicts are in [sound-alikes.tsv](../research/how-texts-changed/sound-alikes.tsv). Little words inside a phrase that was left out now share its label.
- Another round of the same check found more mistakes, all fixed.
  - Notes in the margin of some copies had been read as text. In Ephesians 5:14 one note names a "hidden book of Jeremiah".
  - An added "not" had been graded as a shade. It now counts as a change of meaning, as in Romans 4:19, where eight early copies say that Abraham did not consider his body.
  - One word written with a space had been read as two, and two words written without one had been read as another word. Early copies have no spaces, so the letters now decide. One pair is left alone: in Romans 2:17 the same sounds can mean "behold" or "but if". Romans 6:9 and Romans 12:5 were affected.
  - Fourteen misspelled forms were in no word list and had been counted as disputes.
- These steps moved the number of disputed words from 416 to 404, 378, 443 and now 429, or from 3.6% to 3.7% of the total. The copying figure is now 1.445%, shown as 1.4%.
- The formatting of the plan changed after it was committed: the pairs of Greek words now stand in code marks. Its words did not change.

**Why one "not" is an exception.** Without accents, Greek οὐ ("not") and οὗ ("whose", "whom") are the same two letters. The program reads οὐκ and οὐχ as "not" everywhere. It reads the short form as "not" too, with three exceptions: after a preposition, as in "through whom"; before a vowel, where "not" would take its longer form; and in Ephesians 2:5. There the copies add "by whose grace you have been saved", and no rule about the neighbouring letters can tell that from "not by grace". We checked every place where a copy adds or swaps in this word, 137 in all.

**The labels were read again.** We read every reading that can change the sense of a disputed word, and every label that says "not", "no", "nor" or "still", in English and Portuguese. The verdicts are in [label-check.tsv](../research/how-texts-changed/label-check.tsv). A label now appears only when the Greek form has one meaning or when it was written by hand for this study. Otherwise the page shows the Greek alone. No person who reads Greek has done this check.

## Limits

- **The word matches shown on the pages can be wrong.** They come from files made by others. We hide them where our test or our reading finds a slip: whole verses in 10 of 734 for the King James, 27 for Young and 51 for the Berean. Almeida was matched by computer. Only 34 of the 81 verses we read were fully right, so the pages show it only as a whole verse. We read those 81 verses in all four translations, the opening verse of every chapter and page among them. The test had missed 3 of the 16 shifted verses found by reading. The results are in [alignment-check.tsv](../research/how-texts-changed/alignment-check.tsv).
- **No person who reads Greek has checked the labels on the pages.** If one looks wrong, [report it](https://github.com/Tokens4Humanity/babel/issues/new?template=reading.md) with the verse and the word.
- **The biggest weakness of the main figure is the program that plays the reader.** A third of its losses were its own errors. The correction rests on 100 cases from four Bibles. No person who reads Greek has checked those verdicts yet.
- The surviving copies are not a random sample. Editors also chose divergent copies on purpose, which should make copying look worse than it was.
- The record begins about AD 200. We cannot see changes made before the oldest copy.
- The modern edition is a ruler, not the original.
- Our ruler leaves out Romans 16:25–27, the closing doxology, so we could not grade it. Early copies place it after chapter 14, after chapter 16 or in both. P46 has it after chapter 15.
- Punctuation and accents are not covered. The study is silent on where the sentence ends in Romans 9:5 and on whether Junia in Romans 16:7 is a woman's name.
- Copies made for reading in church often open a passage with a word such as "brothers". Such words count as additions.
- Verse boundaries differ between copies, and some misspellings equal another real word. Both can be graded wrongly.
- These are three letters of the Christian New Testament. The result says nothing about the Hebrew Bible, the Quran or any other scripture, or about whether a text is true.

## Earlier work

- The International Greek New Testament Project transcribed the manuscripts. This study would not exist without that work.
- [P. J. Gurry, "The Number of Variants in the Greek New Testament"](https://doi.org/10.1017/S0028688515000314), *New Testament Studies* 62 (2016), estimates how many variants exist. He warns that the number reflects how often scribes copied more than how badly.
- G. R. Lanier, "Quantifying New Testament Textual Variants", *New Testament Studies* 64 (2018), refines how to count them.
- The [Institute for New Testament Textual Research](https://www.uni-muenster.de/INTF/) in Münster weighs readings for the Editio Critica Maior. For a decision on one passage, use such an edition.

A brief search found no study that puts copying and translation on one scale by matching words.

## Reproduce

```sh
python3 scripts/text_change.py report   # rebuilds results.json and the chart offline, about 10 seconds
python3 tests/text_change.py            # checks the tables, known variants and the site data
```

To start from the sources, run `fetch`, `collate`, `translate`, `tables`, `verify`, `report` and `page` in that order. The download takes about 550 MB. The script needs numpy and git. The King James file has no fixed version. The one used here was built on 25 December 2026 and has the SHA-256 checksum `66d1480f2ce891547d0006cde812eafca759876d74d928b161770475a1e2e56e`. `fetch` warns if it has changed. The sample for rereading was drawn before the last fixes, so `sample` will not return the same rows.

## Sources and terms

| Source | Use | Terms |
| --- | --- | --- |
| International Greek New Testament Project, University of Birmingham: [Romans](https://edata.bham.ac.uk/1111/), [Galatians](https://edata.bham.ac.uk/1107/), [Ephesians](https://edata.bham.ac.uk/1109/) | Copies | CC BY 4.0 |
| [SBL Greek New Testament](https://sblgnt.com/) through [MACULA Greek](https://github.com/Clear-Bible/macula-greek) | Reference text, dictionary forms, glosses | CC BY 4.0 |
| Louw-Nida meaning groups in MACULA, from the UBS MARBLE project | Grading near words | Used with permission by MACULA. The codes are not republished here |
| [Clear Bible Alignments](https://github.com/Clear-Bible/Alignments) | Translations matched to Greek | CC BY 4.0, New Arabic CC BY-SA 4.0 |
| [King James with Strong's numbers](https://ebible.org/Scriptures/details.php?id=eng-kjv2006) | King James, in the text of 1769 | Public domain outside the United Kingdom |
| [PROIEL Treebank](https://github.com/proiel/proiel-treebank), Haug and Jøhndal 2008 | Vulgate and Gothic | CC BY-NC-SA 3.0. Only counts are published |
| [CNTR transcriptions](https://github.com/Center-for-New-Testament-Restoration/transcriptions), Alan Bunning | Second transcriptions, two printed texts | CC BY-SA 4.0 |
| [Byzantine text](https://github.com/byztxt/byzantine-majority-text), Robinson and Pierpont 2018 | Second ruler | Public domain |
| [STEPBible TAGNT](https://github.com/STEPBible/STEPBible-Data), Tyndale House | List of Greek forms | CC BY 4.0 |

Dates of manuscripts follow the English Wikipedia lists of New Testament papyri, uncials, minuscules and lectionaries, with two corrections. The derived tables in [research/how-texts-changed](../research/how-texts-changed/) and the word lists on the site are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), because some of their sources ask for it.
