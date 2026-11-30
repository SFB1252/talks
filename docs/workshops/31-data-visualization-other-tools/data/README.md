# Workshop 31 data

Three small, openly licensed datasets from phonetics and psycholinguistics, so
the decks rebuild offline. They are not CRC 1252 project data.

| File                     | Content                              | Source                   | Licence       |
| ------------------------ | ------------------------------------ | ------------------------ | ------------- |
| `ohiovowels.csv`         | 447 vowel tokens, 2 speakers         | `vowels::ohiovowels`     | GPL-3         |
| `lexdec.csv`             | 1,659 lexical-decision trials        | `languageR::lexdec`      | GPL (>=2)     |
| `wonderland_excerpt.wav` | 30 s of speech, 16 kHz, 480k samples | LibriVox, _Alice_, ch. 1 | Public domain |

## `ohiovowels.csv`

F1, F2, and F3 for 447 tokens from two speakers of Ohio English, used in the
static deck to compare raw and Lobanov-normalised vowel spaces.

| Column                    | Meaning                                     |
| ------------------------- | ------------------------------------------- |
| `speaker`                 | `JOHG09` or `OHDMTV_M`                      |
| `vowel.frame`             | Vowel class (25 levels, e.g. `BEET`, `BAT`) |
| `context`                 | Carrier word or phrase                      |
| `F1`, `F2`, `F3`          | Formants in Hz                              |
| `gl.F1`, `gl.F2`, `gl.F3` | Measurements from the gliding portion       |

## `lexdec.csv`

1,659 trials from an English lexical-decision experiment: 21 subjects and 79
words. The CSV keeps 11 of the 28 columns in the original data; `RT` is on the
log scale (log ms) and the decks convert it to milliseconds.

| Column                | Meaning                              |
| --------------------- | ------------------------------------ |
| `Subject`, `Word`     | Participant and stimulus identifiers |
| `RT`                  | Log reaction time                    |
| `Frequency`           | Log word frequency                   |
| `Length`              | Word length in letters               |
| `Class`               | Semantic class (`animal`, `plant`)   |
| `Correct`, `PrevType` | Accuracy and previous-trial type     |

The high-throughput deck's 1.2-million-point cloud is a **resampled** version of
these trials (bootstrap plus jitter), made by
`scripts/make-throughput-figures.py`. It is a rendering stress test, not new
observations, and the deck labels it that way.

## `wonderland_excerpt.wav`

The first 30 seconds of chapter 1, downmixed to mono and resampled to 16 kHz:
480,000 samples, read by a LibriVox volunteer and in the public domain.

The full chapter is about 15 million frames at 24 kHz. The excerpt is enough to
show the rendering and spectrogram problems without shipping a 5 MB MP3.

## Rebuilding

Run from the workshop folder. The first two steps need network access once; the
rest work offline.

```sh
# data
Rscript scripts/prepare-open-data.R
python scripts/make-audio-excerpt.py

# figures
Rscript scripts/make-static-figures.R
python scripts/make-static-figures.py
python scripts/make-exploration-figures.py
python scripts/make-throughput-figures.py

# decks
quarto render slides-static.qmd
quarto render slides-exploration.qmd
quarto render slides-throughput.qmd
```

`figures/` is generated and is not committed. The rendered decks embed the
images, so the HTML files are self-contained.
