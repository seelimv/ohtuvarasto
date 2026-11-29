# ohtuvarasto

[![CI](https://github.com/seelimv/ohtuvarasto/actions/workflows/main.yml/badge.svg)](https://github.com/seelimv/ohtuvarasto/actions/workflows/main.yml)
[![codecov](https://codecov.io/github/seelimv/ohtuvarasto/graph/badge.svg?token=QT8X7QKIJC)](https://codecov.io/github/seelimv/ohtuvarasto)

## Käynnistys

Asenna riippuvuudet ja käynnistä Flask-sovellus:

```sh
uv sync
uv run python src/app.py
```

Avaa selaimessa `http://127.0.0.1:5000`. Sovellus tallentaa varastot
muistiin, joten tiedot tyhjenevät sovelluksen käynnistyessä uudelleen.

Testit suoritetaan komennolla `uv run pytest`.
