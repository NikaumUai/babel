# How much of Brazil’s 1988 Constitution is still the 1988 text?

Status: plan, written before any result was computed.

## Plan

**Question.** How much of the text promulgated on 5 October 1988 is still in force word for word? Which parts were rewritten most? Is change speeding up?

**What Babel has.** [amendments.js](../public/amendments.js) lists EC 1–143 and ECR 1–6 with a date, a topic and a link. It does not say which provisions each one changed. This work adds that link and reuses the list for topics.

**Data.** The Senate’s [normas.leg.br](https://normas.leg.br/) publishes every dated version of every article, paragraph, item and letter (CC BY 4.0). The Chamber of Deputies publishes the [1988 text](https://www2.camara.leg.br/legin/fed/consti/1988/constituicao-1988-5-outubro-1988-322142-publicacaooriginal-1-pl.html) and a [consolidated text with amendment notes](https://www2.camara.leg.br/legin/fed/consti/1988/constituicao-1988-5-outubro-1988-322142-normaatualizada-pl.html). The first is used to build the history. The second is used to check it. They are separate editorial products of the two houses.

**Unit.** A provision is one caput, paragraph, item or letter with its own text. A change is new wording or a repeal by an amendment. Renumbering, a move without new wording, and edits that only touch punctuation or case do not count. Court decisions are recorded but are not changes to the text. The transitional act (ADCT) is always reported apart.

**Words.** Each version is aligned with the one before it. A word kept from the previous version keeps its birth date. A new word belongs to the amendment that brought it.

**Main comparison.** For provisions in the 1988 body, the yearly rate of first change per provision still intact, 1989–2007 against 2008–2026. Second, all changes per provision in force. Third, amendments per year.

**Groups, fixed now.** By title, and by type: rights (Arts. 5–17), federation (1–4, 18–36), civil service (37–43), legislature and executive (44–91), justice (92–135), security (136–144), taxes (145–162), budget (163–169), economy (170–192), social policy (193–232), general (233–250 and the preamble).

**Uncertainty.** Provisions change in bundles, so they are not independent. Group rates use a bootstrap of whole articles. Time trends use a bootstrap of blocks of years. Survival curves use Kaplan–Meier. Provisions added later enter when they are born and are censored at the end of the data.

**Tests that could break it.**

1. Placebo: the same comparison code applied to two official copies of the same 1988 text must find almost no change.
2. Placebo: shuffle type labels among whole articles. Real differences between types must exceed the shuffled ones.
3. Leave out the largest amendment, then the five largest.
4. Second method for words: count five-word sequences of today’s text that appear anywhere in the 1988 text. This catches text that moved.
5. Check amendment and kind of change against the Chamber’s notes for all provisions by script, and read a random sample by eye.

**Smallest effect we could see.** Yearly counts of changed provisions are lumpy. If their standard deviation is about 1.3 times the mean, halves of 19 years give a standard error near 0.42 on the log ratio. Only a threefold change in rate would be detected with 80% power. For the number of amendments per year, with a ratio near 0.7, a doubling would be. A smaller trend will be reported as not settled.

**What would change our mind.** “Speeding up” is rejected if the interval for the ratio includes 1, or if the sign flips without the largest amendment. The word shares are withdrawn if agreement with the Chamber’s notes falls below 95%.

**Comparison.** Germany’s Basic Law, from the versioned text of the [grundgesetz-dev](https://github.com/c3e/grundgesetz-dev) project, at the same age. The United States is left out: its amendments are appended and never rewrite the old words, so a word share would measure drafting custom.

**Already seen when this was written.** The structure of the Senate file, including totals by kind of version (for example 439 text changes and 1,108 insertions), and a handful of sample provisions. No shares, group rates or time series.
