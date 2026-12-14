# Sentient CX Risk Radar – Aurora National Bank (Platinum) (2026-12-14)

# Executive Summary

- 🔴 **Risk Posture: Critical.** Three of six risks (R1, R2, R3) are rated High or Critical severity, and all three show negative signals in current work items. The register carries **$10.0M** of total exposure, and CX health has declined for four consecutive weeks.
- 🔴 **CX Sentiment Index: 61 (week of 2025-11-10).** This is **-25.6%** from the 82 recorded in the earliest week (2025-10-13) and **-18.7%** (14 points) below the program baseline of 75. Both gaps exceed the 10% critical threshold. Trust index fell from 91 to 68 (-25.3%), and escalations rose from 2 to 11.
- 🔴 **Top financial exposure: R1, GDPR/CCPA non-compliance, at $3.85M.** It is the only risk above the $3M critical threshold. Its key Jira item, CX-0990 (GDPR export), is **Blocked** awaiting legal sign-off on the retention window.
- 🔴 **Most urgent deadline: R3, Bot misrouting high-value CX cases, due 11/18/25.** It is the earliest target date among High and Critical risks, followed by R2 (11/22) and R1 (11/30). No Jira item explicitly tracks the VIP guardrails or live-agent fallback that R3's plan requires.
- 🟡 **Stakeholder blockers:** No stakeholder is formally typed "Blocker." Two high- and medium-influence stakeholders are functional blockers based on activity. **Renée Park** (VP Risk & Compliance, High influence) owns the blocked CX-0990. **Omar Haddad** (Security Architect, Medium influence) owns the blocked W-5809 SEV-2 runbook. The CFO Office also needs EBITDA model inputs by Tuesday 11/18 EOD.

---

# CX Risk Heat Map

Exposure is concentrated in the upper-left of the grid. R1 and R2 (High impact) hold $6.3M, or 63% of the $10.0M total. Cells are placed by each risk's `impact` and `likelihood` fields, not by severity. As a result, R3 (High severity) sits in Medium impact, and R6 (Medium severity) sits in Low impact. HTML is not supported in this deliverable format, so the heat map is shown as a markdown table with the same structure.

| Impact \ Likelihood | High | Medium | Low |
|---|---|---|---|
| **High** | 🔴 Critical: 1 risk / $3.85M (R1) | 🟠 High: 1 risk / $2.45M (R2) | 🟡 Medium: 0 risks / $0 |
| **Medium** | 🟠 High: 1 risk / $1.50M (R3) | 🟡 Medium: 1 risk / $1.05M (R4) | 🟢 Low: 1 risk / $0.65M (R5) |
| **Low** | 🟡 Medium: 0 risks / $0 | 🟢 Low: 1 risk / $0.50M (R6) | 🟢 Low: 0 risks / $0 |

---

# CX Sentiment Index & Trend

## Current State (week of 2025-11-10)

- **Current avg_sentiment_score:** 61
- **Earliest-week score (2025-10-13):** 82, giving a change of **-25.6%** 🔴
- **Program baseline (75):** 61 is 14 points below, a change of **-18.7%** 🔴

## Week-over-Week Trend (2025-11-03 to 2025-11-10)

| Metric | Prior Week | Current | WoW Change | Flag |
|---|---|---|---|---|
| Avg sentiment score | 64 | 61 | -4.7% | 🟡 Just under the 5% warning threshold; it breached 5% in each of the prior three weeks |
| Trust index | 71 | 68 | -4.2% | 🟡 Just under the warning threshold; 4 straight weeks of decline |
| Escalations | 9 | 11 | +22.2% | 🔴 Adverse move above the 10% critical level |
| Complaints | 33 | 39 | +18.2% | 🔴 Adverse move above the 10% critical level |
| Latency (ms) | 285 | 305 | +7.0% | 🟡 Adverse, 69% above the 180 ms starting level |
| Blocked tickets | 8 | 10 | +25.0% | 🔴 Adverse move above the 10% critical level |

Escalations, complaints, and blocked tickets are "higher is worse" metrics. The 5% and 10% thresholds are applied to adverse movement.

## Trend Table

| Week Start | Sentiment Score | Complaints | Escalations | Trust Index | Notes |
|---|---|---|---|---|---|
| 2025-10-13 | 82 | 12 | 2 | 91 | Baseline week: stable performance and high trust |
| 2025-10-20 | 74 | 19 | 5 | 84 | Latency increases and first signs of model instability |
| 2025-10-27 | 68 | 26 | 7 | 77 | More escalations; customers reference inconsistent answers |
| 2025-11-03 | 64 | 33 | 9 | 71 | Sentiment deteriorates; churn risk emerging in key accounts |
| 2025-11-10 | 61 | 39 | 11 | 68 | Trust erosion visible; regulatory and reputational risk increasing |

## Final Assessment

CX health is **declining**, and the trend is monotonic. Sentiment fell 21 points in four weeks, and the weekly drop is narrowing (-8, -6, -4, -3 points). The pace is slowing, but there is no sign of stabilization. Complaints rose 225% (12 to 39), escalations rose 450% (2 to 11), and latency rose 69% (180 to 305 ms). The pattern is consistent with the model-latency issue (R2) and inconsistent bot answers (R3) driving the deterioration. Absent intervention, sentiment will likely reach the high 50s next week.

---

# Top Financially Exposed Risks

| Risk ID | Title | Severity | Total Exposure | Owner | Target Date | Mitigation Plan (Brief) |
|---|---|---|---|---|---|---|
| R1 🔴 | GDPR/CCPA non-compliance | Critical | $3.85M | Chief Compliance Officer | 2025-11-30 | Unified consent management, tighter retention rules, weekly CX data pipeline audits |
| R2 🟡 | Model latency spikes in production | High | $2.45M | Head of Platform Engineering | 2025-11-22 | Inference autoscaling, latency SLOs, auto-rollback on regression |
| R3 🟡 | Bot misrouting high-value CX cases | High | $1.50M | Director of Customer Operations | 2025-11-18 | Human-in-the-loop routing review, VIP guardrails, live-agent fallback |
| R4 🟡 | Escalation routing gaps between Slack and Wrike | Medium | $1.05M | CX Program Manager | 2025-11-25 | Standard escalation channels, single incident room per issue, runbook enforcement |
| R5 🟢 | Under-trained frontline agents on AI-assisted workflows | Medium | $0.65M | Head of CX Enablement | 2025-12-05 | Targeted enablement, in-app guidance, QA reviews of AI-assisted resolutions |

**Total exposure across the five risks in the table: $9.50M.** The sixth risk, R6 (Reporting and telemetry outages, $0.50M, 🟢), brings the full register to **$10.0M**.

The risk register does not break exposure into annual revenue at risk, regulatory exposure, or operational cost impact, and the `financial_notes` fields are empty. The commentary below therefore cites total exposure plus corroborating operational evidence rather than a component split.

- **R1 (🔴 $3.85M):** This is 38.5% of register exposure and the only risk above the critical threshold. The exposure is regulatory in nature, and Legal's 11/12 email asks whether agent-action-log retention should be 180 or 365 days. **Mitigation status:** Partial. CX-1021 (PII redaction) is In Progress, due 11/19, and the AUTO_REPLY flag is OFF for EMEA pending audit. CX-0990 (GDPR export) is **Blocked** on that retention decision.
- **R2 (🟡 $2.45M):** Latency has risen from 180 ms to 305 ms in four weeks. CX-1034 reports p95 moving from 400 ms to 1.2 s after a model bump. The Acme Insurance renewal (D-8812, $450K, At Risk, Q4-2025) cites low CSAT. **Mitigation status:** Weak. CX-1034 is still To Do at Medium priority with a 11/16 due date, and Slack #ml-lab shows the latency trade-off for model v0.12 "under review."
- **R3 (🟡 $1.50M):** Misrouting affects high-value cases, and the sentiment notes cite churn risk in key accounts. Slack #cx-war-room (11/13) reports a spike in "card declined" intents. **Mitigation status:** Unclear. W-5830 (CX macros) is New, and the macro roll-out is awaiting sign-off per Gmail. No work item covers VIP guardrails or live-agent fallback.
- **R4 (🟡 $1.05M):** Escalations rose from 2 to 11 per week, which makes routing gaps costly. **Mitigation status:** At risk. W-5809 (SEV-2 incident runbook update) is **Blocked** pending security review and was due 11/14. CX-1012 (weekly brief to Slack) is In Review, which supports visibility.
- **R5 (🟢 $0.65M):** This is exposure from inconsistent AI-assisted answers, which customers cited in the 10/27 week. **Mitigation status:** Early stage. W-5821 (AI-reply SOP) is In Progress and needs Compliance review, scheduled 11/14 10:00. W-5830 (macros) has not started.

---

# Risk Trajectory

## 🟢 Improving

No risk currently meets the "on track, no negative signals" bar. Partial positives exist. CX-1021 (PII redaction) is In Progress for R1. The Compliance Review on the auto-reply SOP is scheduled 11/14. The Exec Readout is set for 11/15 with Lisa Chen. Summit Credit Union's pilot showed 17% faster resolution (D-8930), which suggests the assistive-reply concept works when governed.

## 🟡 Holding

- **R4: Escalation routing gaps between Slack and Wrike.** Target 11/25. The weekly brief bot (CX-1012) is In Review and the war-room channel is active, but W-5809 is Blocked and escalations keep rising. This is also a Silent Climber (see below).
- **R5: Under-trained frontline agents.** Target 12/5. W-5821 is In Progress, and the Compliance review is calendared. The macros (W-5830) are not started, and Support Ops is waiting for sign-off. This is also a Silent Climber.
- **R6: Reporting and telemetry outages.** Target 11/28. W-5850 (executive dashboard) is In Progress, due 11/16. No data shows ETL hardening or on-call setup, so progress on the plan itself cannot be confirmed.

## 🔴 Declining

- **R1: GDPR/CCPA non-compliance.**
  - CX-0990 (High priority) is **Blocked** awaiting legal sign-off, due 11/18.
  - Legal's 11/12 email on the 180 vs 365 day retention question is unresolved.
  - The CFO Office wants compliance-hour cost factors by Tuesday EOD, which adds load on the same compliance owners.
- **R2: Model latency spikes.**
  - Latency is up 69% since week one, with p95 at 1.2 s.
  - CX-1034 is **To Do at Medium priority** despite a 11/16 due date and a High-severity parent risk.
  - Model v0.12 is being promoted for a +2.1% F1 gain on churn classification while its latency trade-off is still under review.
- **R3: Bot misrouting high-value cases.**
  - The target date of 11/18 is four days out.
  - No Jira or Wrike item tracks VIP guardrails or live-agent fallback.
  - A "card declined" intent spike on 11/13, an At-Risk Acme renewal, and escalations at 11 per week all point to rising impact.

## Silent Climbers (Watch List)

- **R4: Escalation routing gaps (Medium severity).** Escalations rose 450% in four weeks, and blocked tickets rose from 1 to 10. The SEV-2 runbook (W-5809) is Blocked and was due 11/14. If routing gaps persist, they will amplify R1 and R3 incidents.
- **R5: Under-trained agents (Medium severity, Low likelihood).** Week-three notes flagged "inconsistent answers," complaints are up 225%, and the AI-reply SOP still awaits Compliance review. The macro roll-out is gated on sign-off. The Low likelihood rating looks optimistic against this evidence and should be revisited.

---

# Stakeholder Impact

**Method note:** The stakeholder data includes Type and Influence but no explicit Support rating. Support is inferred from Type and observed activity in Jira, Wrike, Slack, and Gmail. All stakeholders are High or Medium influence, so Medium-influence stakeholders serve as the "lower influence" group.

## High Influence, High Support: Champions

- **Lisa Chen**, Chief Customer Officer (Executive). Sponsor, active in #exec-brief, and owner of the 11/15 Exec Readout.
- **Jordan Okafor**, Principal TPM/PM (Program Mgmt). Driver, runs the daily standup and owns W-5821 and CX-1012.
- **Priya Natarajan**, Dir Eng, CX Platforms (Engineering). Delivers CX-1021 and has the AUTO_REPLY flag live with EMEA OFF.

**Recommendation:** Leverage for executive sponsorship. Use Lisa Chen's 11/15 readout to secure a decision on the retention window and cross-functional priority for CX-1034.

## High Influence, Low or Conditional Support: Blockers

- **Renée Park**, VP Risk & Compliance (Compliance). She owns the Blocked CX-0990, and the Compliance Review runs 11/14 10:00. Her policy work (CONF-1210, #risk-compliance) shows strong engagement, so the delay is a decision bottleneck rather than resistance. **Next 7 days:** Use the 11/14 session to force a retention-window decision (180 vs 365 days) with Legal. Get written sign-off by 11/15 so CX-0990 can close by 11/18.
- **Miguel Alvarez**, Head of Data Science (Data & AI). Support is conditional. CX-1034 sits at To Do and Medium priority while he promotes model v0.12 for F1 gains. **Next 7 days:** Agree with him and Priya on a latency gate (rollback or flag-off for v0.12) and re-prioritize CX-1034 to High by 11/16.

## Medium Influence, High Support: Advocates

- **Kevin Patel**, Dir Customer Support Ops. He owns the macros (W-5830) and is flagging live issues in #cx-war-room.
- **Amira Shah**, Senior Finance Manager. She owns the EBITDA model (W-5842) and answers to the CFO Office.
- **Taylor Brooks**, Sr Product Manager. He owns the executive dashboard (W-5850) and is the exec sponsor on the At-Risk Acme deal.

**Recommendation:** Mobilize for grassroots support and feedback loops. Use Kevin's frontline view to validate misrouting patterns for R3, and have Taylor brief Acme Insurance.

## Medium Influence, Constrained: Watch

- **Omar Haddad**, Security Architect. He owns the Blocked W-5809 (SEV-2 runbook, pending security review, due 11/14). **Recommendation:** Do not deprioritize. His blocked item underpins R4, so ask him for a review date by 11/14.

## Low Influence, Low Support: Observers

None in the data. **Recommendation:** Not applicable.

## Priority Recommendation

Focus on the Blockers quadrant in the next 7 days, specifically Renée Park and Miguel Alvarez. Their pending decisions gate R1 ($3.85M) and R2 ($2.45M), together 63% of register exposure, and both have items due 11/16–11/18. Use the Champions, especially Lisa Chen, to apply executive pressure through the 11/15 readout, and engage Omar Haddad to clear the R4 runbook block.

---

# Next 7-Day Action Plan

**Date assumption:** Day 1 is 2025-11-14 (Friday), the first date in the calendar data, so the window covers 11/14–11/20. Items marked "(inferred)" are logical next steps rather than explicit data entries. 11/15 and 11/16 fall on a weekend, so owners should confirm weekend coverage for the 11/16 due dates.

## Days 1-2 (Immediate: 11/14–11/15)

- **R1** | Resolve the 180 vs 365 day retention window with Legal in the Compliance Review (11/14 10:00), and secure written sign-off to unblock CX-0990 (inferred) | Renée Park | 2025-11-15
- **R4** | Clear the security review on W-5809 (SEV-2 incident runbook) | Omar Haddad | 2025-11-14
- **R5** | Complete the SOP draft W-5821 and submit it for Compliance review | Jordan Okafor | 2025-11-15
- **R4** | Close CX-1012 (weekly brief to #exec-brief) so escalation visibility reaches executives | Jordan Okafor | 2025-11-14
- **R1, R2, R3** | Present sentiment at 61, the three critical decisions, and the CX-1034 priority ask at the Exec Readout (11/15 14:00) | Lisa Chen | 2025-11-15

## Days 3-4 (Near-term: 11/16–11/17)

- **R2** | Raise CX-1034 (p95 1.2 s) to High priority, and gate or roll back the v0.12 latency regression (inferred) | Miguel Alvarez with Priya Natarajan | 2025-11-16
- **R6** | Deliver the executive dashboard draft (W-5850) | Taylor Brooks | 2025-11-16
- **R3** | Complete the VIP guardrail and live-agent fallback design with a pre-deployment review (inferred) | Director of Customer Operations | 2025-11-17

## Days 5-7 (This Week: 11/18–11/20)

- **R3** | Deploy routing guardrails and the live-agent fallback (risk target date) | Director of Customer Operations | 2025-11-18
- **R3 / R5** | Finalize and roll out the top-10 intent macros (W-5830) once sign-off is received | Kevin Patel | 2025-11-18
- **R1** | Close CX-0990 (GDPR export with agent actions log) | Renée Park | 2025-11-18
- **R1** | Deliver CX-1021 (PII redaction in chat transcripts) | Priya Natarajan | 2025-11-19
- **R1 / R3** | Submit EBITDA model inputs to the CFO Office (Tuesday EOD) and finalize W-5842 | Amira Shah | 2025-11-18 / 2025-11-19

**Just outside the window:** CX-1040 (churn classifier retrain) is due 11/21, and R2's mitigation target is 11/22. Pre-stage the autoscaling and rollback work during Days 5-7 so R2 can close on time.

---
*Generated automatically by Status Summarizer Bot | 2026-12-14 01:55:52*
*Sources: Jira, Wrike, Slack, Gmail, HubSpot, Confluence, Calendar, Risk Register*
