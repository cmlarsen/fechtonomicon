# Fechtonomicon

An iPhone and iPad app for Historical European Martial Arts: a fencer in 3D shows the guards and footwork of the old masters, with a lexicon of their terms and a quiz. Version 2.0.0 is made with Godot and replaces the React Native flashcard app (1.x), whose code is in the git history before 30 December 2026.

| Folder | What is in it |
|---|---|
| `stage/` | The app. How to build, test and install it: `stage/README.md` |
| `assets/data/` | The texts of the Lexicon, one file for each weapon and tradition. Correct a text here |
| `oscar/` | The figure, its poses and its moves, and how they are made: `oscar/CLAUDE.md` |
| `research/`, `docs/` | Sources, pictures and their licences, the review of the Meyer texts |
| `netlify/` | The function that turns a correction sent from the 1.x app into a pull request: `NETLIFY_SETUP.md` |

`MARKETING.md`, `SUPPORT.md` and `PRIVACY.md` are public pages; the App Store links to them, so they must keep their names.

## Build

    cd stage
    zsh build.sh
    PHONE=<device id> zsh phone.sh

## Thanks

The texts follow Joachim Meyer, the Liechtenauer tradition, Johannes Lecküchner, Fiore dei Liberi, Filippo Vadi and Ridolfo Capo Ferro. [Wiktenauer](https://wiktenauer.com) made the sources accessible.
