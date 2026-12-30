# Personal site

[GitHub profile](https://github.com/Totheinfinity66y) · [Homepage](https://totheinfinity66y.github.io/Totheinfinity66y/)

## Update the site

Edit the project descriptions, paper and tool links in `content.json`. The HTML, CSS, interaction code and profile artwork are in `src/`. Python 3.10+ and Node.js 18+ are sufficient, with no extra dependencies.

```sh
python3 build.py
python3 build.py --check
python3 tests/check.py
node --check src/app.js
node tests/sequence.cjs
```

Open `dist/index.html` directly to review the site. To compare both layouts offline, run `python3 build.py --preview local-preview.html`. GitHub applies its own styling to the live profile.

Commit the sources and generated files together. On pull requests, GitHub Actions checks the outputs and tests the 24 paths in the memory task. On the main branch, it also publishes only `dist/` through GitHub Pages.

## Research

The [interactive demonstration](https://totheinfinity66y.github.io/Totheinfinity66y/#demo) generates stimuli from the [task definition](https://github.com/Totheinfinity66y/LDS-EImodel/blob/main/research/lowrank-v0.3.0/PROTOCOL.md). The [six-fold readout comparison](https://github.com/Totheinfinity66y/LDS-EImodel/blob/main/research/lds-rnn-v0.2.0/README.md#e5-compositional-holdout) reports results from a separate experiment with the recurrent core frozen.
