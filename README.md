# status-summarizer-bot

Executive status reports synthesized by an LLM from the delivery signals a TPM already reads, through to framing delivery risk in P&L terms.

## What this is

Status reporting is synthesis. A TPM reads Jira, Slack, meeting notes, the CRM, and the risk register, then writes a page for executives. An LLM can do the same synthesis from the same sources. This prototype demonstrates that end to end: file exports in, an executive brief out, with the final step expressing delivery risk as an estimated EBITDA impact.

The pipeline has three parts:

- **Ingest.** Readers for meeting notes (plain text), Jira and Slack exports (JSON), and CSV exports of whatever a scenario's program produces: Jira, Wrike, Slack, Gmail, HubSpot, Confluence, calendar, risk registers, stakeholder lists, sentiment metrics, incident logs, vulnerability findings, control audits, compliance findings, and financial exposure tables. Every reader works from a file on disk. None connects to a live system.
- **Synthesize.** One call per report to the OpenAI chat completions API. The model comes from `OPENAI_MODEL` or `config.yaml` and defaults to `gpt-4o`. The prompt asks for a fixed set of executive sections, listed per scenario in `config.yaml`.
- **Render.** A Markdown report and an HTML report built from a template, with matplotlib charts for the two risk scenarios. The chart code and the context builders that feed it are deterministic and never call the model.

The EBITDA waterfalls are deterministic. They take exposure figures from a risk register and derive a baseline, a set of named drags (revenue leakage, penalties, downtime, operating-expense drag, and so on), and a final figure, so each named risk maps to a dollar amount. The coefficients (a $50M or $100M baseline, a 30% penalty likelihood, and so on) are illustrative assumptions written into the code, not calibrated figures.

## Scenarios

Three sample scenarios run through the same engine. All data is synthetic and describes a fictional client, Aurora National Bank.

1. **Weekly program status** (default). Meeting notes, a Jira export, and Slack threads for a platform engineering program. Produces the report only, no charts.
2. **Sentient CX risk radar.** An AI customer-experience program. Eleven CSV exports covering delivery, sentiment, stakeholders, and risk exposure. Produces the report plus a sentiment trend, complaints and escalations, exposure by risk, an impact-versus-likelihood heat map, and an EBITDA waterfall.
3. **Sentient Cyber PMO.** The same reporting applied to a security program: its own delivery signals are an incident log, a vulnerability backlog, control audit results, program tasks, compliance findings, and a financial exposure table. Produces the report plus incident trend, vulnerability severity, exposure by domain, MTTR by severity, an incident funnel, and an EBITDA waterfall. Four further charts (control health, patch aging, compliance score, domain maturity) are skipped because the sample files lack the columns they read.

## Sample output

Charts produced by the scenarios above on the committed sample data are in `docs/sample_output/`. The CX waterfall:

![EBITDA waterfall for the Sentient CX scenario](docs/sample_output/sentient_cx_risk_radar/ebitda_waterfall.png)

The cyber scenario's waterfall is at `docs/sample_output/sentient_cyber_pmo/cyber_ebitda_waterfall.png`. No model-written report is committed. The text sections are only produced with a live API key, and none is included here.

## Status

Working prototype on synthetic sample data. No client data is present. There are no live integrations; every source is an export file. The project is not actively maintained.

The cyber scenario's sample files and parts of its code disagree on column names, so some metrics and the four charts noted above are skipped with a warning rather than computed. A stakeholder map in the CX scenario is wired in but never renders for the same reason.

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

```bash
python src/main_v2.py                                   # weekly program status
python src/main_v2.py --scenario sentient_cx_risk_radar
python src/main_v2.py --scenario sentient_cyber_pmo
```

Each writes a dated `.md` and `.html` report to `output/`, and the two risk scenarios add their charts under `output/charts/`. The main script checks for a key before doing anything, but the context and chart stages never use it. Any non-empty value gets through those stages and the run then stops at the API call. The committed sample charts were produced that way.

`demo_stage1_context_builder.py` runs the cyber scenario's context builder on its own, needs no key, and prints the computed metrics without writing files. `demo_stage2_prioritization.py` imports the main pipeline, so it needs a key, and it stops partway through an unfinished stage. `src/main.py` is the original single-source version and summarizes only the meeting notes file.

A GitHub Actions workflow regenerates the default report on every push to `main` and publishes the HTML to GitHub Pages when an `OPENAI_API_KEY` repository secret is configured. Without the secret it publishes a placeholder page. Setup notes are in `.github/PAGES_SETUP.md`.

## Configuration

`config.yaml` holds the data-source paths, the model and temperature, the report sections, the output formats, and the three scenario definitions. `.env.example` lists the environment variables. The sections under `distribution`, `realtime`, and `advanced` describe intended features and are not implemented.

## Layout

```
src/main_v2.py              multi-source pipeline and all model calls
src/main.py                 single-source original
src/ingestors/              file readers, one per source type
src/context/                EBITDA waterfall context builder (CX scenario)
src/charts/                 chart generators (CX scenario)
src/cyber_context_builder.py, src/cyber_charts.py, src/cyber_prompt_builder.py
                            context, charts, and prompt for the cyber scenario
templates/                  HTML report template
sample_data/                synthetic inputs for the three scenarios
docs/sample_output/         charts rendered from the sample data
config.yaml                 sources, model, sections, scenarios
ARCHITECTURE.md             design notes from the first build
docs/dev-log/               session logs from development
```

## License

MIT. See `LICENSE`.

## Related work

This prototype addresses the impact side — what delivery signals mean in business terms. For the adoption side — measuring whether AI actually changed how people work — see [agent-adoption-kit](https://github.com/damonayoung/agent-adoption-kit), the reference implementation for my published framework.

Damon A. Young · PolyWise Partners
