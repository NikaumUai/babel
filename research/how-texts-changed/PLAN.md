# Plan, written before any result

Written 30 December 2026. The files had been downloaded and their layout inspected. No manuscript had been collated for this study and no translation scored. The commit that adds this file comes before the commit that adds results.

## Question

How much did a text change as people copied it, and how much in one act of translation? We measure both on one scale, for the same words.

Readers of a disputed passage today meet two answers: nothing changed, or everything did. They should be able to look up the word they care about.

## Text and data

Paul's letters to the Romans, Galatians and Ephesians, in the Christian tradition. Three letters because their Greek manuscripts are fully transcribed under an open license, from about 200 AD to print.

- **Copies.** International Greek New Testament Project (IGNTP), University of Birmingham eData 1111, 1107 and 1109. CC BY 4.0.
- **Reference.** SBL Greek New Testament (CC BY 4.0) with the MACULA dictionary forms, grammar and Louw-Nida meaning groups. It is a ruler, not the original. Two other rulers are tried: the Byzantine text of Robinson and Pierpont, and the oldest manuscript, P46.
- **Translations matched to the Greek word by word, by hand.** Clear Bible Alignments (CC BY 4.0): Young 1862, Berean 2022, Segond 1910, Reina-Valera 1909, Russian Synodal 1876, Van Dyck Arabic 1865, New Arabic 2012, Hindi, Bengali and Assamese 2019, Hausa 2020. Almeida 1911 is matched by transfer from Spanish, so it is reported apart. King James by Strong's numbers (eBible.org, 2006 file).
- **Ancient translations.** PROIEL Treebank: Latin Vulgate, Gothic, Armenian, Old Church Slavonic. Coverage of the letters is partial, so these are scored where they exist. The license is noncommercial, so only counts are published.
- **Early copies of the whole New Testament.** Center for New Testament Restoration (CNTR), to about 400 AD. CC BY-SA 4.0. Used as a second check.

## The scale

Take each word of the reference. Hold one witness only, a copy or a translation. Which Greek dictionary word would you say stood there?

| Grade | Meaning |
| --- | --- |
| Kept | The same dictionary word |
| Near | Another word of the same Louw-Nida subgroup, such as two words for "know" |
| Different | A word from another subgroup |
| Missing | Nothing there answers to the word |

For a copy we read the grade off the page. Spelling is levelled and a moved word is still kept. For a translation we play a careful reader. This reader knows how the translator rendered every Greek word in all other chapters of the New Testament, and picks the likeliest Greek word for the rendering in front of them. This favours translations. A real reader has no such list.

**Main comparison.** Content words (nouns, verbs, adjectives, adverbs). The share not kept, in the median copy of the 12th century or later against the median translation. Function words are reported apart, because languages without articles cannot keep them.

Words whose dictionary form occurs in no other chapter cannot be guessed by our reader. They are left out of the main figure, then counted as all kept and as all lost to give a range.

## Change rules for copies, fixed now

A copy counts if it preserves half of a letter. First hands only. Letters supplied by an editor count as lost. The rules apply in this order.

1. **Spelling.** Same after levelling, or a non-word that sounds like the reference word.
2. **Word order.** The same word within the verse at another place.
3. **Article.** An article added, dropped or replaced.
4. **Connective.** A conjunction or particle added, dropped or replaced by another. Negatives are not included here.
5. **Shade.** Same dictionary word with another case, gender, tense, voice or degree. A preposition changed, added or dropped. A pronoun added or dropped. A near word.
6. **Meaning.** Another word from a different subgroup. A content word added or dropped. A negative added or dropped. A pronoun changed to another pronoun. Same word with another person, number or mood.
7. **Unknown.** The form is not in our word lists. It widens the range.

Rules 1 to 4 are "same meaning". Rule 5 is counted once with each side.

## The list for readers

Early witnesses are first hands to the end of the 9th century. A reading counts as split when at least two early witnesses carry it. 010 and 012 share a source and count as one. A verse needs three early witnesses.

- **Secure.** No early split.
- **Open.** Split, rules 1 to 5 only.
- **Disputed.** Split by rule 6 or 7.

A strict version counts any single witness.

## Which distinctions survive

Twenty-eight pairs of Greek words, chosen before looking. For each pair and each witness we ask how often the two can be told apart: 100% is always, 50% is a coin toss. Whole New Testament for translations. For copies, how often one is written for the other.

`γέεννα/ᾅδης`, `ἀγαπάω/φιλέω`, `ψυχή/πνεῦμα`, `σάρξ/σῶμα`, `ἄνθρωπος/ἀνήρ`, `δοῦλος/διάκονος`, `οἶδα/γινώσκω`, `ἕτερος/ἄλλος`, `καινός/νέος`, `νόμος/ἐντολή`, `ἱερόν/ναός`, `ζωή/βίος`, `λόγος/ῥῆμα`, `πρεσβύτερος/ἐπίσκοπος`, `ἐκκλησία/συναγωγή`, `κύριος/δεσπότης`, `θεός/κύριος`, `σημεῖον/δύναμις`, `ποιμαίνω/βόσκω`, `κόσμος/αἰών`, `καιρός/χρόνος`, `παιδίον/τέκνον`, `λαός/ὄχλος`, `μετανοέω/μεταμέλομαι`, `ἀποστέλλω/πέμπω`, `θάλασσα/λίμνη`, `κρίνω/κατακρίνω`, `δαιμόνιον/διάβολος`.

One point of grammar joins them: "you" to one person or to several.

## A second method without a guessing reader

When two English Bibles differ, how often is it because they translate a different Greek text? Take every content word of the Berean Bible that is absent from the same verse of the King James. What share is matched to a Greek word where the two Bibles' Greek texts differ? Compare with the share among all words. Whole New Testament. Repeat with Young.

## Attempts to break the result

- **Instrument noise.** Give our reader Greek instead of a translation: the copy's own spelling of each word. The loss it reports is error, not change.
- **Placebo.** Shuffle renderings among words. The reader should then fail.
- **Survival and selection.** By century. One copy per close group. Without the most distant tenth. The editors chose divergent copies on purpose, so the copying figure should be too high for an ordinary copy.
- **Editors' choices.** Compare IGNTP and CNTR transcriptions of the same manuscripts.
- **Fragments.** Report witnesses with less than half a letter apart.
- **Alignment.** Plant known changes in the reference and count how many the collation finds.
- **Reading by eye.** 100 random differences between copies and 100 random translation losses, published with verdicts.
- Ranges come from resampling verses and witnesses together.

## What we expect, and what would change our mind

We expect translation to lose more distinctions than copying, perhaps 15% to 30% of content words against 2% to 5%. We do not know which one more often leaves a **different** meaning or **nothing**, and that is the harder question. If the ranges for copies and translations overlap, we will say the two cannot be ranked.

A lost distinction is not a mistake. Greek has two words where English has one. A translation can be faithful and still not let a reader see the difference.

## What this cannot say

It starts at the oldest surviving copies, so it cannot see changes made before them. It covers three letters of one tradition. It says nothing about whether a text is true, or about the transmission of the Hebrew Bible, the Quran or any other scripture.
