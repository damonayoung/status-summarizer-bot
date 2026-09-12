# status-summarizer-bot

Executive status reports synthesized by an LLM from the delivery signals a TPM already reads, through to framing delivery risk in P&L terms.

## What this is

Status reporting is synthesis. A TPM reads Jira, Slack, meeting notes, the CRM, and the risk register, then writes a page for executives. An LLM can do the same synthesis from the same sources. This prototype demonstrates that end to end: file exports in, an executive brief out, with the final step expressing delivery risk as an estimated EBITDA impact.

The pipeline has three parts:

- **Ingest.** Readers for meeting notes (plain text), Jira and Slack exports (JSON), and CSV exports of Jira, Wrike, Slack, Gmail, HubSpot, Confluence, calendar, a risk register, a stakeholder list, CX sentiment metrics, and risk financials. Every reader works from a file on disk. None connects to a live system.
- **Synthesize.** One call per report to the OpenAI chat completions API. The model comes from `OPENAI_MODEL` or `config.yaml` and defaults to `gpt-4o`. The prompt asks for a fixed set of executive sections, listed per scenario in `config.yaml`.
- **Render.** A Markdown report and an HTML report built from a template. For the risk scenario, matplotlib charts are added: sentiment trend, complaints and escalations, exposure by risk, an impact-versus-likelihood heat map, a stakeholder map, and an EBITDA waterfall that links each named risk to a dollar figure.

The EBITDA waterfall is deterministic. It takes the exposure figures from the risk register and the sentiment decline from the metrics file and derives baseline EBITDA, revenue leakage, compliance penalties, operating-expense inefficiency, automation gains, and final EBITDA. The coefficients (a $50M baseline, a 30% penalty likelihood, and so on) are illustrative assumptions written into the code, not calibrated figures.

## Status

Working prototype on synthetic sample data. The included scenario describes a fictional AI customer-experience program, Sentient CX, at a fictional client, Aurora National Bank. No client data is present. There are no live integrations; every source is an export file. The project is not actively maintained.

Known issue at this commit: `src/main_v2.py` imports two modules, `cyber_charts` and `cyber_prompt_builder`, that were never committed. The script fails at import before reading any configuration, with or without an API key. The two demo scripts at the repository root depend on a `sentient_cyber_pmo` scenario that has no entry in `config.yaml` and no sample data, so they fail as well. The CX risk scenario ran before that last commit and its code is intact, but it needs those imports removed or restored to run.

There is no test suite. `dev-requirements.txt` lists pytest, ruff, and black, but no tests ship in the repository.

## Install

Developed on Python 3.13. Requires an OpenAI API key for every report-producing path.

```bash
git clone https://github.com/damonayoung/status-summarizer-bot.git
cd status-summarizer-bot
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then set OPENAI_API_KEY
```

## Run

Default weekly status report from the meeting notes, Jira, and Slack samples:

```bash
python src/main_v2.py
```

The Sentient CX risk scenario, which is the one that produces the charts and the EBITDA waterfall:

```bash
python src/main_v2.py --scenario sentient_cx_risk_radar
```

Both commands write to `output/`: a dated `.md` and `.html` report, and for the risk scenario an `ebitda_waterfall_<date>.png` plus a `charts/` directory with the five risk charts. The context builders and chart generators do not call the model, but they are only reachable through the main script, which requires a key. Nothing in the repository produces output without one, so no sample output is committed here.

`src/main.py` is the original single-source version. It summarizes only the meeting notes file and also requires a key.

A GitHub Actions workflow regenerates the report on every push to `main` and publishes the HTML to GitHub Pages when an `OPENAI_API_KEY` repository secret is configured. Without the secret it publishes a placeholder page. Setup notes are in `.github/PAGES_SETUP.md`.

## Configuration

`config.yaml` holds the data-source paths, the model and temperature, the report sections, the output formats, and the scenario definitions. `.env.example` lists the environment variables. The sections under `distribution`, `realtime`, and `advanced` describe intended features and are not implemented.

## Layout

```
src/main_v2.py              multi-source pipeline and all model calls
src/main.py                 single-source original
src/ingestors/              file readers, one per source type
src/context/                EBITDA waterfall context builder
src/charts/                 matplotlib chart generators
src/cyber_context_builder.py  context builder for the unfinished cyber scenario
templates/                  HTML report template
sample_data/                synthetic inputs for both scenarios
config.yaml                 sources, model, sections, scenarios
ARCHITECTURE.md             design notes from the first build
docs/dev-log/               session logs from development
```

## License

MIT. See `LICENSE`.

## Related work

This prototype addresses the impact side — what delivery signals mean in business terms. For the adoption side — measuring whether AI actually changed how people work — see [agent-adoption-kit](https://github.com/damonayoung/agent-adoption-kit), the reference implementation for my published framework.

Damon A. Young · PolyWise Partners
