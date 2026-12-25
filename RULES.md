# Rules of the experiment

*Written on 24 December 2026, before the main data were collected, and not changed since. This is an English translation of the working document. The rules were not registered with an outside service, so for the order of events you have our word only. Every departure is in [CHANGES.md](CHANGES.md).*

## What we had already seen

- A probe on 24 December: Hacker News for 2016–2026 and GitHub for 2022–2026, three words. The fall on GitHub is therefore the reason for this experiment, not its discovery.
- A training sample: 48,000 Hacker News comments from 2016–2021, 2.74 million words. We used it to estimate the misspelling rate and the amount of text needed. It is not part of the final figures.

## Hypothesis

The share of misspelled words that people make on one platform hardly changes from year to year. If it falls, the reason is that part of the text has passed through a machine.

**What exactly is measured.** The share of words typed by hand and left without machine correction. This is not about who had the idea: a person who ran their own text through AI counts as a machine here.

## Measure

1. The list: 4,148 misspellings from [Wikipedia's list](https://en.wikipedia.org/wiki/Wikipedia:Lists_of_common_misspellings/For_machines). Dictionary words, abbreviations, names and spelling variants are removed. The full list with reasons is `lists/pairs.json`.
2. We count misspellings per million words of ordinary prose. Code, links, quotations and tables are cut out.
3. 31 casual forms such as *isnt* and *alot* are counted separately and are not part of the main result.
4. The norm of a platform is its own rate in 2016–2021. We never borrow a norm from another platform.
5. Share by hand = (rate now − machine rate) / (norm − machine rate).

## Amount of text

People in the training sample made 162 misspellings per million words. To know a share to within 5 points takes about 19 million words on each side; to within 10 points, about 5 million. Where there is less text we report a wide interval and draw no conclusion at the 5-point level.

The interval is calculated by author, not by word, because one person often repeats the same mistake.

## Tests, in order. If one fails, we stop

1. **The counter.** It finds every planted misspelling and does not count code, links or quotations. *Passed on 24 December: 15 of 15 hand-made cases, four planted sets matched exactly.*
2. **Machines almost never misspell.** The rate of every model tested is at most a tenth of the human rate.
3. **The norm is steady.** From 2016 to 2021 no year is more than 15% away from the platform's average.
4. **Blind mixtures.** 50 mixtures of human and machine text with shares from 0 to 100% chosen at random. The counting program does not see the shares. Pass: average error of at most 5 points, and at least 45 of 50 mixtures inside their 95% interval.
5. **A second method.** An estimate from the mix of words in the same texts. A gap of more than 15 points is examined and published.

## Platforms

Hacker News, GitHub issues, Wikipedia discussions, Stack Exchange questions and another 4–6 if their data are open. Years 2016–2026. Russian and German only after English has passed every test.

## Known traps

- **Deliberate typos.** People [already discuss](https://news.ycombinator.com/item?id=50953555) making them so as not to look like a machine. We compare the kinds of misspelling: swapped, missing, doubled letters. If the mix changes sharply in 2025–2026, the platform is left out of the conclusion.
- **Spell checkers.** They existed before AI. That is why the norm must hold in 2016–2021.
- **New people.** We count separately those who were writing on the platform before 2022.
- **Templates and bots.** We remove labelled bots and repeated texts.
- **Different words.** We repeat the count without the ten commonest misspellings.

## What would refute the hypothesis

The pre-AI norm moves by more than 15%, models misspell more than a tenth as often as people, or the method cannot guess the mixtures. In that case we publish the negative result.

## Personal data

Author names are needed only to calculate the interval. Neither names nor texts go into the report or into public files. Raw data are deleted once the report has been checked.
