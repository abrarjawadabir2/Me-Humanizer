# Me Humanizer

[![CI](https://github.com/abrarjawadabir2/Me-Humanizer/actions/workflows/ci.yml/badge.svg)](https://github.com/abrarjawadabir2/Me-Humanizer/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/abrarjawadabir2/Me-Humanizer)](https://github.com/abrarjawadabir2/Me-Humanizer/releases) [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

![Illustration of an AI editing assistant reviewing and improving a draft](assets/editor.svg)

A lightweight, open-source editorial assistant by **MD. Abrar Jawad Abir**. Improve formal English without losing the author's meaning, facts or voice.

## Quick start

No account, API key or external service is needed to check a draft. The Python helper uses only the standard library (Python 3.9+). Rust has no third-party dependencies.

```sh
git clone https://github.com/abrarjawadabir2/me-humanizer.git
cd me-humanizer
python3 scripts/me_humanizer.py --check < draft.txt
python3 scripts/me_humanizer.py --fix < draft.txt > polished.txt
cargo run --release -- --check < draft.txt
cargo run --release -- --fix < draft.txt > polished.txt
```

Check mode reports possible wordiness and broad generalities. Both helpers recognise `in today's fast-paced world` with a straight or curly apostrophe and suggest reviewing the context. They leave the wording intact. See the [worked example](references/editorial.md#review-a-broad-opening-in-context).

Fix mode makes limited whitespace edits. Python also removes stray spaces before commas and semicolons. Python skips protected spans, including single-line quotations containing contractions. Rust skips whole lines with quotation marks or inline structured material. It checks words with internal apostrophes but still skips those lines in fix mode. Review changes to complex or multiline quotations manually.

Both tools protect simple single-line Markdown references such as `[report][survey]` and `[report][]`. Python skips the matched span. Rust skips the entire line when it sees `][`. Check nested or multiline markup manually. The tools never open links. See [how to review citation destinations](references/editorial.md#check-what-a-citation-promises).

Python returns JSON findings. Rust returns tab-separated findings (line, phrase, suggestion). Neither replaces the original file.

## Installable packages

Download the Linux binary archive or Python wheel from the [latest GitHub release](https://github.com/abrarjawadabir2/Me-Humanizer/releases/latest). Verify the checksums in the release before installing.

```sh
# Install Python directly from the repository in a virtual environment
python3 -m pip install .
me-humanizer-py --check < draft.txt

# Install the Rust CLI directly from GitHub
cargo install --git https://github.com/abrarjawadabir2/Me-Humanizer.git --locked
me-humanizer --check < draft.txt

# GitHub Container Registry (requires package read access if private)
docker run --rm -i ghcr.io/abrarjawadabir2/me-humanizer:0.1.0 --check < draft.txt
```

The release workflow builds a Linux x86-64 binary, a Python wheel and a versioned container image. Neither PyPI nor crates.io registration is required. 

## Support the project

If the project is useful, consider starring it, reporting issues or sponsoring the maintainer through the repository's Sponsor button when available. Funding configuration is in [FUNDING.yml](.github/FUNDING.yml).

## Use with AI agents

- **Codex / ChatGPT skills:** install the folder containing [SKILL.md](SKILL.md), [scripts/](scripts/), and [references/](references/).
- **Claude:** copy that folder to a supported skills directory or provide SKILL.md as editing instructions.
- **DeepSeek and other models:** supply the contents of SKILL.md as an instruction and submit the draft. A host with Python or Rust execution can optionally run the local checker. A plain chat model cannot run code by itself.

Example request: *Use Me Humanizer to revise this report in formal English. Preserve all facts and citations. List any unresolved issues separately.*

The agent performs contextual grammar review and rewriting. The deterministic CLI is a complementary style checker, not a full grammar engine. No tool guarantees error-free writing or proves who authored it.

## Sources and weekly maintenance

See [editorial references](references/editorial.md) for the original synthesis and attribution. The scheduled workflow checks the upstream public pages each Monday at 02:17 UTC, runs tests, then records source URLs and content fingerprints in `references/source-status.json`. A maintainer must review actual guidance changes before modifying editing rules; remote material is not executed. The workflow can also be triggered manually from GitHub Actions, subject to repository settings.

## Testing

```sh
python3 -m unittest discover -s tests -v
cargo test --locked
```

MIT-licensed original code and artwork. External guidance belongs to its respective publishers; no external article text is bundled.
