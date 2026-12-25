# Log of departures and decisions

*English translation of the working log, shortened in places. The rules in [RULES.md](RULES.md) were not changed. Everything that went wrong, and everything decided later, is recorded here in order. All entries are from 24 December 2026.*

## Test 2, "machines almost never misspell": failed as written

The limit for every model was a tenth of the human rate: 16 misspellings per million words.

**The count by the rules, before any correction**

| Text | Words | Misspellings | Per million |
|---|---|---|---|
| HC3, people | 6.63 million | 1,762 | 266 |
| HC3, ChatGPT | 4.61 million | 16 | 3.5 |
| Arena, people (questions) | 0.50 million | 233 | 469 |
| Arena, 53 models of 2025 | 7.76 million | 154 | 19.8 |
| MAGE, models of 2019–2023 | 36,000–468,000 each | | 17 to 260 |

**Why**

1. **The counter did not check the language.** We read all 154 cases from the 2025 models. Most are ordinary French, Portuguese, Polish, Spanish and Italian words: *exemple, momento, nowe*. About 25 are English misspellings.
2. **In MAGE, machine text begins with human text.** In 84% of the "continuations" the first words are identical to a human text in the same dataset. All 22 misspellings of the GPT models were in continuations, 18 of them in the first 32 words. In texts that GPT wrote entirely by itself there were none in 0.58 million words.
3. **Old models really do misspell.** Without the human beginning, models that simply continue a text (GPT-NeoX, OPT, GPT-J and similar) make 37 per million. GPT-NeoX makes 292, more than people. They repeat mistakes from the internet.
4. **A limit for each model was a poor choice.** One model has about 200,000 words, which allows three misspellings. At that size chance matters more than the model.

**Proposed corrections**

1. **Count English lines only.** A line passes if at least 70% of its words are among the common words of the training sample. A short line is judged by the whole text. The same rule applies to people and machines.
2. **The conclusion covers chat models only**, that is, ChatGPT and what came after it. The method does not work for older models, and we say so.
3. **Apply the limit to all chat models together**: the upper end of the 95% interval must be at most 16 per million. A single model is rejected only if chance cannot explain the excess (Holm correction).

**How correction 1 behaves where the answer is known**

- Of model answers in eight other languages it keeps 2–6% of words, mostly English insertions.
- Of English Hacker News comments it loses 0.1% of words and one misspelling of 445.
- The 2025 models are left with 20 misspellings in 7.52 million words: 2.7 per million, upper end 4.1. People in the same conversations make 450.
- Two models are still above 16, with 5 and 2 misspellings, which is within chance.

**Why that is not enough.** We invented the corrections after seeing the data. On the same data they are almost sure to pass, which proves nothing. Test 2 therefore counts as passed only if the corrections survive a **new file** that we had not seen.

**Conditions of the repeat, written beforehand**

- Data: the second file of Arena 140k, `train-00001-of-00007.parquet`.
- All chat models together: upper end of the 95% interval at most 16 per million.
- No single model above the limit after the Holm correction.
- At least 95% of words remain in English questions by people, and at most 10% in texts in other languages.
- If any condition is missed, test 2 has failed for good and the method cannot be used in this form.

## Test 2 repeated on the new file: passed

The checksum of the file matched its source. It shares no conversation with the first file.

| Condition | Limit | Result |
|---|---|---|
| All chat models together, upper end of 95% interval | at most 16 per million | 4.7 (23 misspellings in 7.36 million words) |
| Single models above the limit, Holm correction | none | none of 52 |
| Words kept in English questions by people | at least 95% | 96.9% |
| Words kept in texts in other languages | at most 10% | 2.6% |

People in the same conversations made 500 misspellings per million words. 1,196 sessions continue from the first file; without them the models make 2.9 per million, and the conclusion is the same.

Corrections 1–3 are adopted and apply from here on.

## Tests 3 and 4 made more precise, before we saw their data

**Test 3, the human norm.** A new sample of Hacker News comments without the training ones: about 3.2 million words for each year from 2016 to 2021. The norm is steady if every year is within 15% of the average. We do not store the comments, only the number of words and the misspellings found.

**Test 4, blind mixtures.** Stricter than the rules required:

- the norm comes from 2016–2018 and the human part of the mixtures from 2019–2021, a different period;
- the machine rate comes from the first Arena file and the machine part of the mixtures from the second;
- each mixture has about 5 million words, with a random human share from 0 to 100%;
- the answers are sealed with a checksum before the program starts counting.

The limits are unchanged: average error of at most 5 points, at least 45 of 50 mixtures inside their 95% interval.

## Tests 3, 4 and 5: passed

**Test 3, the human norm.** 19.4 million words, 3,124 misspellings.

| Year | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|---|---|---|---|---|---|---|
| Per million words | 145 | 168 | 172 | 162 | 159 | 161 |
| Distance from average | −9.7% | +4.0% | +6.8% | +0.3% | −1.5% | +0.1% |

**Test 4, blind mixtures.** Average error 1.8 points (limit 5), largest 5.8. All 50 mixtures fell inside their interval. The checksum of the answers was the same before and after the count: `62edb9e1…91585bd`.

**Test 5, second method.** 20 smaller mixtures of 0.7 million words. Average error: misspellings 4.7 points, mix of words 3.3. No gap above 15 points.

**What these tests do not show**

- The mixtures come from one stock of texts, so the real error is larger than 1.8 points. An honest figure for one estimate is about ±8 points, and about ±11 where almost everything is written by people.
- We mixed purely human text with purely machine text. Text written by a person and corrected by AI was not tested here. (See the last two entries.)
- Nobody asked the models in the dataset to make mistakes on purpose.

## Hacker News: order of measurement, written before collection

- Data: about 3.2 million words for each year from 2022 to 2026, collected like the norm. The norm uses all six years, 2016–2021.
- Main result: the share of text typed by hand and not corrected by a machine, with a 95% interval for each year.
- We already know from the three-word probe that there was no strong fall. This is not a blind prediction.
- Trap 1: kinds of misspelling in 2025–2026 against 2016–2021, chi-squared test, threshold p < 0.01.
- Trap 2: count separately the authors we had already met in 2016–2021, and everybody else.
- Trap 3: repeat without the ten commonest misspellings.
- A share above 100% or below 0% stays in the table as it is.

**Added after the result.** The comparison of the same authors (`scripts/hn_same_people.py`) was not in this order. We added it when trap 2 showed a difference between old and new authors. It is exploratory and not a main result.

## GitHub: order of measurement, written before collection

**Already seen.** The probe on three words: from 2022 to 2025 the share of misspellings moved between 87 and 35 per thousand, and in 2026 it fell to 1.9. Also eight trial requests for 2016–2021 to learn the volume: about 50 English words of ordinary prose per issue.

**Data.** Public issues: title and first message. A random moment is drawn and the next 100 issues are taken. About 2 million words a year. At that size the rate of one year is known to about ±11%, less precisely than on Hacker News.

**Removed.** Labelled bots, deleted accounts and names ending in `-bot`. Lines of four words or more that appear word for word in three or more issues: these are templates.

**Test of the norm.** Years 2016–2021, each within 15% of the average. If it fails, 2022–2026 are not measured.

**Newcomers and regulars.** A lesson from Hacker News: accounts younger than a year and older ones are counted separately. After 2021 the share is calculated from a norm weighted by that year's mix.

**Main result if the norm holds.** The share of text typed by hand and not corrected by a machine in 2022–2026, with a 95% interval. The same traps: kinds of misspelling, and the count without the ten commonest.

**What we cannot see.** Issues from deleted and private projects.

## GitHub norm: passed, with a reservation

11.3 million words after cleaning, 3,848 misspellings, average 340 per million.

| Year | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|---|---|---|---|---|---|---|
| Per million words | 374 | 355 | 326 | 356 | 335 | 297 |
| Distance from average | +9.8% | +4.2% | −4.3% | +4.5% | −1.6% | −12.6% |
| New accounts, under a year | 549 | 546 | 478 | 411 | 394 | 379 |
| Old accounts | 333 | 314 | 297 | 346 | 325 | 283 |

The 15% limit holds. But the rate falls almost every year, above all for new accounts, and this was before AI. The rules did not foresee that.

**Correction, written before 2022–2026 were collected.** Next to the main result we calculate a second, cautious estimate: the norm goes on falling after 2021 at the speed of 2016–2021, separately for new and old accounts. Where the two estimates differ we believe only what they agree on, and we show both.

**Added after the result.** The main result and the traps followed the written order. After seeing the fall in 2026 we added tests of other explanations (`scripts/gh_why.py`): the share of the most active accounts, adjustment for length, counting issues instead of words, quarters. We also took a new independent sample with another random seed (`scripts/gh_again.py`). All of this is exploratory.

After the new years were collected the norm moved from 340 to 341, and 2021 from −12.6% to −12.1%: template lines are looked for in all years at once, and a few more were found.

## Stack Exchange: a probe, no measurement

We did not count misspellings in the probe and did not look at rates for 2022–2026. We only learned the volume.

- **Edits by others.** 45–59% of Stack Overflow questions and 36–44% of Super User questions were edited later. Misspellings can disappear without AI, so the first version of a text is needed. Our request for first versions returned error 400; we did not find out why.
- **Volume.** Questions still on the site, 2 January to 19 December: Stack Overflow 2,123,943 for 2016, 1,492,271 for 2021, 392,160 for 2024 and 20,620 for 2026; Super User 38,279, 22,128, 11,273 and 2,094.
- **Limits.** 300 requests a day without a key. Together with first versions the collection would have taken more than two weeks.
- **Deleted questions** are not visible.

We stopped after 22 requests because we had not been able to read the terms of use of the interface.

## Wikipedia discussions: order of measurement, written before misspellings were counted

**Already seen.** One slice of the export: the number of comments and words by year, and six comments from 2017 and 2019 to check the parser. No misspelling rate.

**Data.** The official export `mediawiki_content_current` of English Wikipedia, 1 December 2026: 20 files, 46.9 GB. We divide it into 71 equal stretches and take a random 10 MB slice from each. Pages are not collected through `api.php`: Wikimedia asks for the export to be used at this volume.

**Unit.** A comment with a signature and a date. We take the text after the last heading before the signature. The year comes from the signature.

**Removed.** Bots and mass mailings, by name. Quotations, footnotes, code, tables and templates. Lines of four words or more that appear word for word in three or more comments.

**Sections.** Main result: discussions of articles and project discussions. User talk pages are counted separately, because they hold many ready-made notices. If the main sections have less than a million words in any year of 2016–2021, user pages are added. This is decided by volume, without looking at misspellings.

**Test of the norm.** The same limit: each year of 2016–2021 within 15% of the average. If it fails, 2022–2026 are not measured.

**Main result if the norm holds.** As on GitHub, two estimates: a constant norm, and a norm that goes on changing at the same speed. The norm is weighted by that year's mix of sections.

**Traps.** Kinds of misspelling, the count without the ten commonest, unregistered users separately, and separately those we had met before 2022.

**What we cannot see.** Deleted pages and comments. Wikipedia lets editors remove or collapse comments written by AI, so the share by hand may come out too high.

## Wikipedia norm: passed narrowly, written before 2022–2026 were opened

71 slices, 710 MB; all 3,906 blocks were read without damage. The main sections have 1.02 to 1.57 million words for each year of the norm, so by the rule user pages are not added.

| Year | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|---|---|---|---|---|---|---|
| Per million words | 245 | 248 | 235 | 243 | 214 | 199 |
| Distance from average | +6.2% | +7.6% | +1.9% | +5.3% | −7.4% | −13.7% |

The average is 231. The 15% limit holds, but the rate falls towards 2021, as on GitHub. One year is known only to ±14 to ±24%, which is coarser than the limit itself. So we believe only what both estimates agree on.

Everything was calculated in the written order by one program; nothing was added after the result.

## Texts corrected by AI: conditions, written before the experiment

**Question.** What does the method show when a person wrote the text and AI only corrected it?

**Texts.** 120 Hacker News comments from 2016–2021, one per author, 25–130 words, each with at least one misspelling from our list. The file held no author names.

**Editing.** Three Claude models: Haiku, Sonnet and Opus. Two tasks: "fix only spelling and grammar" and "make the text clearer and smoother". The models were not told why.

**How to read the result**

- At most 10% of misspellings left: the method takes corrected text for machine text. Then we write only "passed through a machine" or "did not", never "written by AI".
- 50% or more left: light editing hardly disturbs the method.
- In between: we report the share and work out a correction.

We also count how many of the person's words survive.

## Texts corrected by AI: result

0 or 1 misspelling of 127 was left in all six cases; the limit was 10%. By the condition above we do not write "written by AI" about the shares.
