# Me Humanizer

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

Check mode reports possible wordiness and unsupported-sounding generalities. Fix mode makes limited whitespace edits; Python additionally removes stray spaces before commas and semicolons. Rust deliberately skips entire lines with quotes or inline structured material; Python skips protected spans. The Python output is JSON, and Rust outputs tab-separated findings (line, phrase, suggestion). Neither replaces the original file.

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
