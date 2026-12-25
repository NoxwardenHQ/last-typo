# The last typo

How much text on Hacker News, GitHub and Wikipedia is still typed by hand and not corrected by a machine? This folder holds the rules, code, word lists and totals behind the report. Report: https://noxwarden.com/research-last-typo.html.

**The idea.** People misspell words at a fairly steady rate and chatbots almost never do. If the misspelling rate of a platform falls from its own pre-AI level towards the machine level, part of its text no longer comes straight from a keyboard.

| Typed by hand and uncorrected, 2026 | Share | 95% interval | If the earlier trend had continued |
|---|---|---|---|
| Hacker News comments | 101% | 89–114% | not calculated |
| Wikipedia talk pages | 85% | 69–101% | 124% (68–181%) |
| GitHub issues | 10% | 7–14% | 12% (8–17%) |

**This is not a share of text written by AI.** A person's own text loses its misspellings after one pass through a chatbot, and then looks like machine text to this method. We tested that: [CHANGES.md](CHANGES.md), last two entries. The method cannot judge a single text either.

## Check the figures in a second

```sh
python3 recompute.py
```

This recalculates all yearly shares and intervals in the report from `data/totals.json`. It needs Python and nothing else.

## What is here

| Path | Contents |
|---|---|
| [RULES.md](RULES.md) | Hypothesis, measure, tests and limits, written before the main data were collected |
| [CHANGES.md](CHANGES.md) | Every departure and later decision, including the test that failed first |
| `data/totals.json` | Words, misspellings and four more sums for each platform and year, and the fresh GitHub sample |
| `data/mixtures_*.json` | The 50 blind mixtures: sealed answers and our estimates |
| `data/wikipedia_slices.json` | Which parts of the Wikipedia export we read, with checksums |
| `lists/pairs.json` | The 4,148 misspellings, 31 casual forms counted separately, and 131 entries left out, with reasons |
| `lists/vocabulary.json` | Common words used to recognise English lines |
| `outputs/` | What the scripts printed on our data |
| `scripts/` | The programs behind the results. Each file says at the top what it does |

## What is not here, and why

We publish no texts, no author names and no list of comments or issues, not even as hashes: hashed names can be matched to real ones. So the last step can be checked exactly, but the counts themselves can only be repeated by collecting new samples. A new sample will give slightly different numbers, because each one is random and pages get deleted.

Two words that are only the user names of real people were removed from `lists/vocabulary.json` after the study. This can change the word count of a new sample very slightly.

## Repeat the study

The scripts were written for Python 3.15 and run from this folder. They are research code: short names, few comments. `scripts/gh_*.py` needs the [GitHub CLI](https://cli.github.com/), signed in. The Arena files need `pyarrow`.

```sh
mkdir -p hn gh wiki out mix bag edit dl/arena dl/arena1 dl/hc3 dl/mage dl/wiki
python3 scripts/kinds.py                                     # lists/kinds.json

# machine rate: save files 00000 and 00001 of Arena 140k as dl/arena/part0.parquet and dl/arena1/part1.parquet
python3 scripts/ai_arena.py 0 20                             # 20 row groups; split the range to run in parallel
python3 scripts/ai_arena_second_file.py 0 20
python3 scripts/ai_verdict.py

# Hacker News, one year per run: year, words, time limit in seconds
python3 scripts/hn_main.py 2016 3200000 3600                 # and so on to 2026
python3 scripts/hn_norm.py 2016 2017 2018 2019 2020 2021

# blind mixtures: need the Hacker News years 2016-2021 and both Arena files
python3 scripts/mix_make.py && python3 scripts/blind.py && python3 scripts/mix_open.py

# GitHub: words per year, then the years; waits for the hourly limit by itself
python3 scripts/gh_main.py 2000000 2016 2017 2018 2019 2020 2021
python3 scripts/gh_measure.py norm

# Wikipedia: 710 MB. The export of 1 December 2026 is removed from the server after some time
CONTACT="your-project (you@example.org)" python3 scripts/wiki_dl.py 0 1
python3 scripts/wiki_main.py $(seq 0 70)
python3 scripts/wiki_measure.py norm
```

`hn_measure.py`, `gh_measure.py full` and `wiki_measure.py full` give the results for 2022–2026. `hn_measure.py` also needs the training comments from `hn_training.py`, to know which authors were met before 2022.

Raw data contain other people's words, and sometimes their passwords. Keep them out of version control and delete them after use.

## Limits

English only, and three platforms. The machine rate comes from chat models of 2025; newer agents, and models told to make mistakes, were not measured. Better spelling tools would look like AI if they spread quickly after 2021. On GitHub and Wikipedia misspellings were already becoming rarer before 2022, which is why there are two estimates. The report has the full list.

## Sources and licences

- Code, `RULES.md`, `CHANGES.md` and `data/`: Apache License 2.0, see [LICENSE](LICENSE).
- `lists/pairs.json` is adapted from [Wikipedia:Lists of common misspellings/For machines](https://en.wikipedia.org/wiki/Wikipedia:Lists_of_common_misspellings/For_machines) by Wikipedia contributors, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), and is available under the same licence. We removed entries and sorted the rest.
- We counted misspellings in [HC3](https://huggingface.co/datasets/Hello-SimpleAI/HC3) (CC BY-SA 4.0), [MAGE](https://huggingface.co/datasets/yaful/MAGE) (Apache 2.0) and [Arena human preference 140k](https://huggingface.co/datasets/lmarena-ai/arena-human-preference-140k) (CC BY 4.0). None of their text is included.

Found a mistake? Write to hello@noxwarden.com.
