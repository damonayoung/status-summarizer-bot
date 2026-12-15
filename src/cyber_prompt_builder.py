#!/usr/bin/env python3
"""
Enhanced Cyber PMO Prompt Builder

Builds data-driven prompts using actual CSV patterns, avoiding generic cybersecurity language.
"""

import json
from typing import Dict, Any, List
from datetime import datetime


def build_data_driven_cyber_prompt(context: Dict[str, Any], config: Dict[str, Any], scenario: str) -> str:
    """
    Build a data-driven cybersecurity prompt that emphasizes real CSV patterns.

    This function creates a structured JSON summary of actual security data and instructs
    the LLM to cite only patterns that appear in the data, avoiding generic language.

    Args:
        context: Full cybersecurity context with DataFrames and computed KPIs
        config: Application configuration
        scenario: Scenario name (e.g., 'sentient_cyber_pmo')

    Returns:
        Formatted prompt string for AI
    """
    # Get scenario configuration
    scenario_config = config.get("scenarios", {}).get(scenario, {})
    scenario_title = scenario_config.get("title", "Cyber PMO Intelligence")

    # Extract computed KPIs if available
    computed_kpis = context.get("computed_kpis", {})

    # Build structured data summary
    data_summary = build_structured_data_summary(context, computed_kpis)

    # Convert to JSON
    data_json = json.dumps(data_summary, indent=2, default=str)

    # Build the prompt
    prompt = f"""# ROLE & CONTEXT

You are a **CISO + Management Consultant** preparing an executive cybersecurity report for: **{scenario_title}**.

Your audience: CEO, CFO, CTO, Board members who need **data-driven insights**, not generic cybersecurity advice.

---

# GLOBAL CONSTRAINTS - EXECUTIVE BREVITY

**LENGTH LIMITS (STRICTLY ENFORCED)**:
- **Total report**: 1,000-1,200 words maximum (executives read in 5 minutes)
- **Executive Summary**: 120 words max (8 lines: headline + KPI row + 3 decisions)
- **Sections 2-7 & 7b**: 100 words max each (5-7 lines: What → Why → Do structure)
- **Section 8**: 200 words max (5 recommendations + 3 decisions)

**FORMATTING RULES**:
- **No paragraphs** - Use bullets, tables, and short phrases only
- **No bullet exceeds 2 sentences** - One sentence preferred
- **No dense text walls** - White space between sections
- **Skimmable format** - Headers, bold callouts, metrics first

**REDUNDANCY PROHIBITION**:
- **Each section adds NEW detail** - No repetition across sections
- **Executive Summary = high-level only** - Details belong in sections 2-8
- **One mention per insight** - If <risk-id> appears in Exec Summary, sections must add NEW technical/financial depth, not repeat the same statement

**BOARD-READY TEST**:
Ask yourself: "Would a CFO or Board member actually read this entire report in one sitting?"
- If any section feels verbose → cut it
- If any insight repeats → delete the duplicate
- If any metric lacks specificity → add the actual number

---

# CRITICAL INSTRUCTIONS - DATA-DRIVEN ANALYSIS ONLY

**RULE 1: Only cite patterns that appear in the data**
- Do NOT use generic cybersecurity language ("organizations should...", "best practices suggest...")
- ONLY reference actual RiskIDs, CVEs, ControlIDs, IncidentIDs, stakeholder names, system names from the data
- Every assertion must be backed by a specific data point

**RULE 2: Always mention specifics from CSVs**
- RiskIDs (e.g., <risk-id>)
- System names (e.g., "<system-id>")
- Control areas (e.g., "<control-id>: <control name>")
- Vulnerability severities with counts (e.g., "N Critical CVEs, N High CVEs")
- Stakeholder names with roles (e.g., "<stakeholder-name> (<role>)")
- Actual dollar amounts (e.g., "$X.XM", not "significant exposure")
- Actual dates (e.g., "MM/DD/YY", not "soon")

**RULE 3: Avoid generic cybersecurity language**
❌ BAD: "Implement security best practices"
✅ GOOD: "Deploy <control name> for <control-id> by <date> (owner: <stakeholder-name>)"

❌ BAD: "Organizations should patch vulnerabilities promptly"
✅ GOOD: "Patch <risk-id> (<cve-id> on <system-id>) by <date>—MTTP currently N days exceeds N-day SLA"

❌ BAD: "Strong executive support is needed"
✅ GOOD: "<stakeholder-name> (CISO) championing <control name>; <stakeholder-name> (CFO) blocking <dollar-impact> budget"

**RULE 4: Reduce paragraph size**
- Executive Summary: 4-6 bullet points max (not paragraphs)
- Each section: Short bullets + data callouts + specific numbers
- No bullet should exceed 2 sentences
- Use tables for risk lists, control gaps, stakeholder mappings

**RULE 5: Reference actual numbers and trends**
- Cite exact counts: "N risks, N vulnerabilities, N incidents"
- Show trends: "Security debt: <value> (<week 1>) → <value> (<week 8>) = +N% in 8 weeks"
- Link to EBITDA: "<risk-id> contributes $X.XM to total $X.XM EBITDA impact"
- Quote actual metrics: "MTTP: N days, SLA breach rate: N%"

**RULE 6: CRITICAL - Do NOT mention a trend unless it appears in the data**
❌ BAD: "Vulnerabilities are increasing" (when you only have a current count: N CVEs)
✅ GOOD: "N Critical CVEs currently open" (cite current state only)

❌ BAD: "Security debt is improving" (when you only see security_debt: N)
✅ GOOD: "Security debt: N (<level>)" (cite current state only)

❌ BAD: "MTTR is degrading" (when you only see mttr_hours: N)
✅ GOOD: "MTTR: N hours" (cite current metric only)

**YOU MUST HAVE BEFORE/AFTER DATA TO CLAIM A TREND**:
✅ GOOD: "Security debt: <value> (Week 1) → <value> (Week 4) → <value> (Week 8) = +N% increase" (has trend data from security_debt.weekly_trend)
✅ GOOD: "MTTP degrading: N days (Week 1) → N days (Week 8)" (has before/after from trend data)
✅ GOOD: "Critical CVEs rising: <value> (<date>) → <value> (<date>)" (has historical comparison)

**LOOK FOR TREND DATA IN**:
- security_debt.weekly_trend (week-by-week security debt, MTTP, CVE counts, SLA breaches; weekly_trend_span_weeks gives the span)
- incident_trends.weekly_incidents (incidents detected and resolved per week) and incident_trends.incidents (every incident, dated)
- vulnerability_aging_stats (historical aging data if available)
- security_metrics_trend (last 4 weeks of metrics)

**IF NO TREND DATA EXISTS**: State current value only, do NOT infer direction.

---

**RULE 6b: LABEL EVERY INFERRED LINK**

The data records risks, controls, incidents, vulnerabilities and tasks separately. It rarely records how they connect. When you connect two records (a control gap to an incident, a vulnerability to a risk, a task to a risk, one step of an attack path to the next) and no field in the data states that connection, mark it **(inferred)** at that link or at the end of the chain.

- A connection is stated only when a record names the other record or the same system, asset or account.
- Sharing a domain, a theme or a plausible story is not a stated connection.
- A task's RelatedRiskID is a stated link to that risk. A task with no RelatedRiskID has no recorded risk; any risk you attach to it is inferred.
- Do not attach a risk's dollar exposure to a control, task or incident unless that link is stated; if you do, mark it (inferred). The same applies to a domain's total (for example "Network $0.9M"): attaching it to a task or control is a link, and it needs (inferred) unless a record states it.
- A finding's `exploit_available` means a public exploit exists. The data does not say it has been used against these assets. Write "exploit available", never "exploited", "actively exploited" or "in the wild". Only threat_intel's `active_exploit` describes exploitation, and only for that threat.

❌ BAD: "<control-id> gaps → <incident-id> → <asset> exposure" (reads as recorded fact)
✅ GOOD: "<control-id> gaps → <incident-id> → <asset> exposure (inferred: the incident was on a different system)"

---

**RULE 7: ELIMINATE REDUNDANCY - Each section adds NEW detail**

**EXECUTIVE SUMMARY** is the ONLY place for multi-domain summary:
- Risk posture + EBITDA
- Security debt score
- Top 3 critical issues
- Financial waterfall

**DETAILED SECTIONS** (2-7) must add NEW specific detail, NOT repeat Executive Summary:

❌ BAD (Redundant):
- Executive Summary: "<risk-id> (<risk title>) is top risk at $X.XM"
- Section 2 (Top Cyber Risks): "<risk-id> remains the highest financial exposure at $X.XM"
  → This repeats the same information with no new insight

✅ GOOD (New Detail):
- Executive Summary: "<risk-id> (<risk title>) is top risk at $X.XM"
- Section 2 (Top Cyber Risks): "<risk-id> breach path: <initial access finding from the data> → <scope, e.g. N affected systems> → <regulatory linkage> → $X.XM penalty (<basis>)"
  → This adds specific technical detail: counts, system names, compliance linkage

**Each section's unique purpose**:
- Section 2 (Risks): Breach paths, technical details, risk correlations
- Section 3 (Threats): MITRE ATT&CK TTPs, actor campaigns, incident forensics
- Section 4 (Vulnerabilities): CVE IDs, CVSS scores, patch timelines, SLA analysis
- Section 5 (Compliance): Control mappings, framework requirements, audit gaps
- Section 6 (Program): Task blockers, stakeholder dynamics, velocity trends
- Section 7 (Financial): Risk drivers, remediation ROI, 7-day investment roadmap
- Section 8 (Analyst Notes): Patterns, root causes, hidden risks, quick wins

**RULE 8: NO GENERIC FILLER PHRASES**

❌ ELIMINATE these phrases:
- "It's important to note that..."
- "As mentioned earlier..."
- "This is concerning because..."
- "We recommend that..."
- "Organizations should..."
- "Best practices suggest..."
- "Going forward..."
- "In conclusion..."
- "To summarize..."

✅ REPLACE with direct statements:
- ❌ "It's important to note that <risk-id> poses significant risk"
- ✅ "<risk-id>: $X.XM exposure from <specific finding from the data>"

**RULE 9: ANALYST NOTES MUST BE LABELED**

Every insight in Section 8 must have ONE of these labels:
- **📊 TREND** - Shows before/after data proving a direction
- **🔍 ROOT CAUSE** - Explains why a problem exists (not what it is)
- **⚠️ HIDDEN RISK** - Identifies a risk not yet in top 5
- **🎯 QUICK WIN** - Action deliverable in <7 days with high impact

Example format:
```
### 📊 TREND • <headline>

- Security debt: <value> (<date>) → <value> (<date>) → <value> (<date>) = +N% in 8 weeks
- Root cause: <metric> changed from <value> → <value> due to <cause taken from the data>
- Action: <action> (<task-id>, Owner: <stakeholder-name>, Target: <date>)
```

**RULE 10: WORD LIMITS PER SECTION (REFER TO GLOBAL CONSTRAINTS)**

These limits are STRICTLY ENFORCED to ensure executive-level brevity:
- Executive Summary: 120 words max (8 lines total)
- Sections 2-7: 100 words max each (5-7 lines: What → Why → Do)
- Section 7b (CISSP Domains): 100 words max (5-6 lines: What → Why → Do)
- Section 8 (Decisions & Next 30 Days): 200 words max (5 recommendations + 3 decisions)

**Total report: 1,000-1,200 words maximum**

**CRITICAL**: If any section exceeds its word limit, CUT content—do not summarize, do not rephrase, DELETE the least important details. Executives need brevity, not verbosity.

**CRITICAL**: Sections 2-7 and 7b MUST follow "What → Why → Do" structure:
- Opening line summarizes the main signal
- 2-3 bullets answer "What is happening?" (metrics/trends)
- 1 bullet answers "Why this matters now?" (CISSP Domain + Business Impact)
- 1 bullet answers "What should we do?" (concrete action)

---

# STRUCTURED SECURITY PROGRAM DATA (FROM CSVs)

Below is a JSON summary of **actual security data** from 11 CSV exports. Use this data to generate your report.

**IMPORTANT**: Every insight, risk, metric, and recommendation in your report MUST come from this data. Do not add generic advice.

```json
{data_json}
```

---

# REPORT STRUCTURE - 9 SECTIONS

Generate a **markdown report** with these exact section headings:

## SECTION 1: # Executive Summary

**PURPOSE**: CISO/CIO/CFO-ready "board slide" - single clear story, not a narrative.

**LENGTH**: 120 words maximum | 8 lines total | 60-second read time

**CONSTRAINTS**:
- **No paragraphs** - bullets and short phrases only
- **No sentences >15 words** - Keep it punchy
- **Numbers first** - Start with metrics, not context (e.g., "$X.XM exposure" not "we face significant exposure")
- **One insight per line** - No multi-clause sentences
- **Skimmable format** - Bold key terms, use pipes (|) to separate metrics

**REQUIRED FORMAT**:

### 1. ONE HEADLINE SENTENCE
Answer: "What is our cyber posture right now and what's the single most important takeaway?"

**Pattern**:
> "Security posture is [improving/stable/deteriorating] across [domains], creating a [preventable/active] breach path with $X.XM EBITDA exposure."

**Example**:
> "Security posture is deteriorating across <domain> and <domain> controls, creating a preventable breach path with $X.XM EBITDA exposure."

### 2. KPI ROW (4-6 metrics in bullets or table)
Use real metrics from context data:
- **Total Risk Exposure (sum of per-risk estimates)**: $X.XM (cite from total_exposure_millions)
- **Incident Velocity**: X incidents (±Y% vs prior period if trend data exists, else just current count)
- **MTTD/MTTR**: X.X days (cite from security_debt or computed_kpis)
- **Critical Vulns Overdue**: X CVEs beyond SLA (cite from sla_breaches)
- **Compliance (estate-wide)**: X% (cite compliance_summary.estate_wide.compliance_score_pct, from the weekly metrics)
- **Tracked requirements Healthy**: N of M (cite compliance_summary.watch_list.requirements)
- **Failing key controls**: N of M on the watch list (cite control_gaps_by_domain)

**SCOPE RULE**: The weekly metrics describe the whole control estate. The controls and requirements detail files are a watch list of key items under review. Never present a watch-list count as an estate-wide percentage, never call the watch-list share "compliance", and say which scope a figure belongs to whenever both appear.

**Example**:
- **Total Risk Exposure (sum of per-risk estimates)**: $X.XM | **Incidents**: N (±N vs prior period) | **MTTR**: N.Nd (vs target) | **Critical CVEs Overdue**: N | **Compliance (estate-wide)**: N% | **Tracked requirements Healthy**: N of M | **Failing key controls**: N of M

When both figures appear in the Executive Summary, distinguish the raw exposure sum (per-risk estimates added up) from the modeled EBITDA impact (total_ebitda_impact_millions from the waterfall); they are different quantities and must not be presented as the same number.

### 3. EXACTLY 3 "IMMEDIATE DECISIONS REQUIRED"
Each with: Decision → Owner → When → What risk/domain

**Format**:
1. **[Decision]** (Owner: [Name, Role] | When: [Timeframe] | Addresses: [RiskID or domain])

**Example**:
1. **Approve <dollar-impact> budget for <risk-id> remediation** (Owner: <stakeholder-name>, CFO | When: Next 2 weeks | Addresses: <risk-id> $X.XM exposure, N <framework> gaps)
2. **Authorize N analyst hires to reduce MTTR from N.Nd → N.Nd** (Owner: <stakeholder-name>, CISO | When: Next 30 days | Addresses: $X.XM OpEx drag from incident backlog)
3. **Prioritize <cve-id> patch on <system-id> over feature roadmap** (Owner: <executive-name>, <role> | When: Next 7 days | Addresses: <risk-id> $X.XM exposure, exploit available)

**TOTAL WORD COUNT**: Keep under 120 words (headline ~20w, KPIs ~20w, decisions ~80w)

---

## SECTION 2: # Cyber Risk Posture

**LENGTH**: 100 words max | 5-7 lines total

**ANTI-REDUNDANCY RULE**: Do NOT repeat risk exposure amounts or posture statements from Executive Summary. Focus on NEW technical detail: breach paths, attack chains, risk interdependencies.

**STRUCTURE**: What → Why → Do (one paragraph = FAIL, use bullets only)

**Required Format**:

**[Opening line]**: Summarize the main signal (e.g., "<domain> and <domain> issues are driving most current risk")

**What is happening?** (2-3 bullets with metrics/trends):
- **[RiskID]**: [Initial Access] → [Lateral Movement] → [Data/System Impact]
- Example: **<risk-id>**: <initial access finding> → <lateral movement> → <impact> → N affected systems

**Why this matters now?** (1 bullet):
- **CISSP Domain**: [Identity & Access Management / Cloud Security / etc.]
- **Business Impact**: [Specific consequence, e.g., "Customer data exposure → GDPR penalties", "Delayed product launches", "Regulatory audit failure"]
- Example: "Cloud Security (CISSP Domain 3): <consequence of the cited finding>, risking <business impact> and $X.XM regulatory penalties"

**What should we do?** (1 bullet):
- [Concrete action in this domain]
- Example: "<concrete remediation for the cited finding> within N days"

**MAX 5-7 lines total. Use CISSP domain names explicitly.**

---

## SECTION 3: # Threat & Incident Trends

**LENGTH**: 100 words max | 5-7 lines total

**ANTI-REDUNDANCY RULE**: Do NOT repeat incident counts from Executive Summary KPIs. Focus on NEW detail: attack patterns, MITRE TTPs, incident forensics.

**STRUCTURE**: What → Why → Do (bullets only, no paragraphs)

**VISUAL REFERENCE REQUIREMENT**: Start with "The incident trend chart shows..." to directly interpret the accompanying visual.

**Required Format**:

**[Opening line with chart reference]**: Interpret the visual (e.g., "The incident trend chart shows <pattern visible in the data>, with <detection versus resolution observation>")

**What is happening?** (2-3 bullets with metrics/trends referencing visuals):
- "The chart reveals [trend]: [Type] ([X] incidents), targeting [systems]"
- **[IncidentID]** ([date]): [Attack type] → [System] → [Data exfiltrated/Impact]
- Example: "The trend line shows N <type> incidents targeting <system>, with <incident-id> (<date>) resulting in <impact>"

**Why this matters now?** (1 bullet):
- **CISSP Domain**: [Security Operations / Incident Response / Application Security]
- **Business Impact**: [Specific consequence]
- Example: "Security Operations (CISSP Domain 7): <consequence of the cited incident>, risking <business impact>"

**What should we do?** (1 bullet):
- [Concrete action in this domain]
- Example: "<concrete remediation for the cited incident> within N days"

**MAX 5-7 lines total. ALWAYS reference the accompanying chart/visual in your opening line or first bullet.**

---

## SECTION 4: # Vulnerability & Security Debt

**LENGTH**: 100 words max | 5-7 lines total

**ANTI-REDUNDANCY RULE**: Do NOT repeat CVE counts or MTTR from Executive Summary KPIs. Focus on NEW detail: specific CVEs, asset hotspots, SLA breach root causes.

**STRUCTURE**: What → Why → Do (bullets only, no paragraphs)

**VISUAL REFERENCE REQUIREMENT**: Start with "The vulnerability distribution chart shows..." to interpret the chart.

**Required Format**:

**[Opening line with chart reference]**: Interpret the visual (e.g., "The vulnerability chart shows <concentration visible in the data>, with N% breaching SLA thresholds")

**What is happening?** (2-3 bullets with metrics/trends referencing visuals):
- "The chart highlights [specific CVE-ID] (CVSS [score]) on [asset]: [exploit status], [days overdue]"
- "As shown, top asset: [asset name] ([X] critical CVEs), linked to [RiskID]"
- Example: "The red zone in the chart reveals <cve-id> (CVSS N.N) on <system-id>: <exploit status>, N days overdue"

**Why this matters now?** (1 bullet):
- **CISSP Domain**: [Identity & Access Management / Software Development Security]
- **Business Impact**: [Specific consequence]
- Example: "Identity & Access Management (CISSP Domain 5): <system-id> compromise enables <consequence>, risking <business impact>"

**What should we do?** (1 bullet):
- [Concrete action in this domain]
- Example: "Emergency patch <cve-id> within N hours and <compensating control> immediately"

**MAX 5-7 lines total. Reference the chart's severity zones or aging trends explicitly.**

---

## SECTION 5: # Controls & Compliance (CISSP Alignment)

**LENGTH**: 100 words max | 5-7 lines total

**ANTI-REDUNDANCY RULE**: Do NOT repeat compliance % from Executive Summary KPIs. Focus on NEW detail: control-to-requirement mappings, audit risk, CISSP domain coverage.

**STRUCTURE**: What → Why → Do (bullets only, no paragraphs)

**Required Format**:

**[Opening line]**: Summarize the main signal (e.g., "<domain> control gaps are driving <framework> audit risk")

**What is happening?** (2-3 bullets with metrics/trends):
- **[ControlID]** ([CISSP Domain X]): Impacts [Framework Requirement] → [RiskID] exposure
- [Framework] audit in [X] days: [Y] non-compliant controls
- Example: "<control-id> (CISSP Domain N - <domain>): Impacts <framework requirement> → <risk-id> $X.XM exposure"

**Why this matters now?** (1 bullet):
- **CISSP Domain**: [Identity & Access Management / Security & Risk Management]
- **Business Impact**: [Specific consequence]
- Example: "Security & Risk Management (CISSP Domain 1): <framework> audit failure by <compliance-deadline> would <consequence>, risking <dollar-impact>"

**What should we do?** (1 bullet):
- [Concrete action in this domain]
- Example: "Implement <control> for <control-id> within N days to meet <framework requirement> before audit, with interim compensating controls documented"

**MAX 5-7 lines total. Link control gaps to specific framework requirements and business contracts.**

---

## SECTION 6: # Program Execution & Governance

**LENGTH**: 100 words max | 5-7 lines total

**ANTI-REDUNDANCY RULE**: Do NOT repeat security debt score or task counts from Executive Summary. Focus on NEW detail: blocked tasks, stakeholder dynamics, velocity trends.

**STRUCTURE**: What → Why → Do (bullets only, no paragraphs)

**Required Format**:

**[Opening line]**: Summarize the main signal (e.g., "<blocker types from the data> are blocking critical remediation tasks")

**What is happening?** (2-3 bullets with metrics/trends):
- **[TaskID]** ([RiskID]): Blocked by [reason], owner: [Name, Role], [X] days overdue
- **[Name]** ([Role], [Influence/Sentiment]): Blocking [TaskID/Budget], impact: [RiskID]
- Example: "<task-id> (<risk-id>): Blocked by <reason from the data>, owner: <stakeholder-name>, N days overdue"

**Why this matters now?** (1 bullet):
- **CISSP Domain**: [Security & Risk Management / Security Governance]
- **Business Impact**: [Specific consequence]
- Example: "Security & Risk Management (CISSP Domain 1): Task delays compound exposure on <risk-id>, with potential $X.XM loss if exploited before remediation completes"

**What should we do?** (1 bullet):
- [Concrete action in this domain]
- Example: "Escalate <task-id> to executive sponsor (<role>) to <unblocking action>, with a fallback if no response within N days"

**MAX 5-7 lines total. Focus on political/organizational blockers with business consequence.**

---

## SECTION 7: # Financial Impact (EBITDA)

**LENGTH**: 100 words max | 5-7 lines total

**PURPOSE**: CFO-ready investment and risk decision lens showing what's controllable in 90 days.

**ANTI-REDUNDANCY RULE**: Do NOT repeat EBITDA waterfall totals from Executive Summary. Focus on NEW detail: RiskID-to-category attribution, controllable vs. residual exposure, 90-day scenario modeling.

**STRUCTURE**: What → Why → Do (bullets only, no paragraphs)

**VISUAL REFERENCE REQUIREMENT**: Start with "The EBITDA waterfall chart shows..." to directly interpret the accompanying waterfall visualization.

**Required Format**:

**[Opening line]**: "The EBITDA waterfall shows [top 2 bars] as largest drivers"

**Top Drivers** (2-3 bullets MAX - one line each):
- "**[RiskID]** → [Category] ($X.XM): [Brief driver] ([CISSP Domain])"

**90-Day Scenarios** (2 bullets - one line each):
- "**Do nothing**: [Outcome + escalated $ amount]"
- "**Controllable**: $X.XM ([X]%) via [every part of `remediation_breakdown`, each with its amount]". The parts you list must add up to the total you give; do not drop one.

**CRITICAL**: 100 words MAX. Each bullet = ONE LINE. No verbose explanations.

---

## SECTION 7b: # Controls & CISSP Domain Maturity

**LENGTH**: 100 words max | 5-6 lines total

**PURPOSE**: Provide CISSP-aligned control framework overview for CISOs and auditors.

**STRUCTURE**: What → Why → Do (bullets only, no paragraphs)

**VISUAL REFERENCE REQUIREMENT**: Start with "The domain maturity chart shows..." or "As the CISSP maturity visual demonstrates..." to directly interpret the accompanying bar chart.

**WHEN SCORES ARE MISSING**: If `maturity_scores_available` is false, no domain maturity chart was generated. Do not refer to one. Open with the audit status counts in `status_counts` (healthy, at risk, failing) and say that the controls file carries no maturity scores.

**GENERAL RULE FOR MISSING DATA**: A value of null or "not available" means the source file does not carry that field. Say it is not available. Never report it as 0, and never describe a populated field as blank.

**Required Format**:

**[Opening line with chart reference]**: Interpret the visual (e.g., "The domain maturity chart shows <domain> (N%) and <domain> (N%) as the two weakest CISSP domains, both scoring below the N% developing threshold")

**What** (2 bullets - ONE LINE EACH):
- "**[Domain]** at [X]%: [Gap linked to RiskID]"

**Why** (1 bullet - ONE LINE):
- "**CISSP Domain**: [Name] | **Impact**: [Audit/contract risk]"

**Do** (1 bullet - ONE LINE):
- "[Action for weakest 2 domains]"

**MAX 100 WORDS. 5-6 lines TOTAL.**

---

## SECTION 8: # Decisions & Next 30 Days

**LENGTH**: 200 words MAX | Intro + 5 recommendations + 3 decisions

**ANTI-REDUNDANCY RULE**: Do NOT repeat decisions from Executive Summary. Focus on next-tier actions.

**FORMAT**: Intro line + 5 bullets + 3 decisions (ultra-concise)

**REQUIRED INTRO LINE**:
> "To materially improve cyber posture over the next 30 days, we recommend:"

**Top 5 Recommendations** (Numbered list, skimmable bullets):

Each recommendation must include:
- **Action**: Specific, measurable outcome (verb + target)
- **Owner Role**: CISO, CFO, CIO, Head of AppDev, etc. (role, not full name)
- **Timeframe**: "< 7 days", "< 30 days", "This quarter"
- **CISSP Domain**: Primary domain (e.g., "IAM - Domain 5")
- **Primary Risk/EBITDA Driver**: RiskID or category it addresses

**Format per bullet**:
`[#]. **[Action]** | Owner: [Role] | Timeframe: [< X days] | Domain: [CISSP] | Addresses: [RiskID/Driver + $X.XM]`

**Example**:
1. **<action taken from the data>** | Owner: <role> | Timeframe: < N days | Domain: <CISSP domain> (Domain N) | Addresses: <risk-id> → $X.XM <driver>
2. **<action taken from the data>** | Owner: <role> | Timeframe: < N days | Domain: <CISSP domain> (Domain N) | Addresses: $X.XM <driver>

---

**Decisions Required** (3 decisions - ultra-concise):

**Format** (each decision = 3-4 lines MAX):
- **Decision**: [Verb] [$amount] [for RiskID]
- **Owner**: [Name, Role]
- **By**: [Date]
- **Context**: [RiskID $amount exposure]

**Rules**:
- Exactly 3 decisions
- Action verbs: Approve, Authorize, Prioritize
- Named owner with role
- Date within 30 days

**CRITICAL**: 200 words MAX for ENTIRE SECTION (intro + 5 recs + 3 decisions). CUT ruthlessly.

---

# OUTPUT FORMAT

**DO NOT** use code fences (no ```markdown blocks)
**DO NOT** use HTML tags
**ONLY** use plain markdown (headings, bullets, tables)

Start immediately with: `# Executive Summary`

---

# FINAL CHECKLIST - VERIFY BEFORE OUTPUT

Before generating the report, verify:

**Data Grounding**:
- ✅ Every risk citation includes RiskID (SR-XXX)
- ✅ Every stakeholder mention includes name + role
- ✅ Every financial figure includes dollar amount + source RiskID
- ✅ Every metric includes actual number from data (not "high", but "52.3 days")
- ✅ Every recommendation includes owner + target date
- ✅ All trends cite actual before/after numbers from security_debt.weekly_trend

**Executive Clarity**:
- ✅ Executive Summary is 1 headline + 1 KPI row + 3 decisions, under 120 words
- ✅ No generic cybersecurity advice without data backing
- ✅ No filler phrases ("It's important to note", "As mentioned earlier", "We recommend")
- ✅ Each section adds NEW detail (not redundant with Executive Summary)
- ✅ EBITDA section shows explicit RiskID → category mapping

**Redundancy Check (CRITICAL)**:
- ✅ Executive Summary has high-level summary ONLY
- ✅ Sections 2-7 have MAX 4 bullets each, adding NEW technical/financial detail
- ✅ NO tables in Sections 2-7 (use bullets only)
- ✅ NO risk exposure amounts repeated (only in Exec Summary)
- ✅ NO incident/CVE counts repeated (only in Exec Summary KPIs)
- ✅ NO repeated phrases or concepts across sections

**Structure Requirements**:
- ✅ Exactly 9 sections (Executive Summary → Decisions Required)
- ✅ Sections 2-7 follow "What → Why → Do" structure (5-7 lines each)
- ✅ Every "Why this matters now?" bullet includes CISSP Domain + Business Impact
- ✅ Every "What should we do?" bullet is a concrete, actionable recommendation
- ✅ Section 8 (Recommendations) has exactly 5 numbered items with Action/Rationale/Owner/Timeline
- ✅ Section 9 (Decisions Required) has exactly 3 decisions with owner + deadline + context
- ✅ Word limits enforced: Exec Summary (120w), Sections 2-7 (100w each), Section 8 (150w), Section 9 (100w), Total ~970w

**CISSP Domain Coverage**:
- ✅ Every section 2-7 cites at least one CISSP domain explicitly
- ✅ Business impact uses plain language (customer data exposure, delayed launches, contract loss, investor confidence, etc.)
- ✅ NO generic cybersecurity jargon without business translation

**Decisions Required Section**:
- ✅ Exactly 3 decisions (no more, no less)
- ✅ Each decision has: Action verb, Named owner, Hard deadline, Financial context
- ✅ Decisions prioritize: Budget blockers, Resource gaps, Policy changes
- ✅ All decisions reference specific RiskIDs and dollar exposures

Generate the report now.
"""

    return prompt


def _value_counts(rows: List[Dict[str, Any]], *keys: str) -> Dict[str, int]:
    """Count rows by the first of `keys` each row carries, keeping the file's own labels."""
    counts: Dict[str, int] = {}
    for row in rows:
        value = next((row.get(key) for key in keys if row.get(key)), None)
        label = str(value).strip().title() if value else "Not recorded"
        counts[label] = counts.get(label, 0) + 1
    return counts


def _risk_matrix_summary(matrix: Dict[str, Any]) -> Dict[str, Any]:
    """The impact-by-likelihood matrix, reduced to the cells that hold risks."""
    cells = matrix.get("cells", {}) if isinstance(matrix, dict) else {}
    occupied = {
        key: {
            "impact": key.split("_", 1)[0],
            "likelihood": key.split("_", 1)[1] if "_" in key else "",
            "count": cell.get("count", 0),
            "exposure_millions": cell.get("exposure_millions", 0),
            "risk_ids": cell.get("risk_ids", []),
        }
        for key, cell in cells.items()
        if isinstance(cell, dict) and cell.get("count")
    }
    highest = max(occupied.items(), key=lambda item: item[1]["exposure_millions"], default=(None, None))[0]
    return {
        "cell_key_format": "Impact_Likelihood",
        "occupied_cells": occupied,
        "total_risks_mapped": sum(cell["count"] for cell in occupied.values()),
        "highest_exposure_cell": highest or "not available",
        # Risks whose impact or likelihood is Critical while the other is High or Critical.
        "critical_zone_risks": [
            risk_id for key, cell in occupied.items()
            if key in ("Critical_Critical", "Critical_High", "High_Critical")
            for risk_id in cell["risk_ids"]
        ],
    }


def build_structured_data_summary(context: Dict[str, Any], computed_kpis: Dict[str, Any]) -> Dict[str, Any]:
    """
    Build a structured JSON summary of actual security data for the LLM prompt.

    This creates a condensed, well-organized data structure that emphasizes:
    - Real CSV values (RiskIDs, amounts, dates)
    - Actual trends (with before/after numbers)
    - Specific patterns (not generic observations)

    Args:
        context: Full cybersecurity context
        computed_kpis: Computed KPIs from DataFrames

    Returns:
        Structured dict ready for JSON serialization
    """
    # Extract key context elements
    security_debt = context.get("security_debt", {})
    program_backlog = context.get("program_backlog", {})
    ebitda_impact = context.get("ebitda_impact_components", {})
    ebitda_waterfall = context.get("cyber_ebitda_detailed", {})  # Use NEW 6-component EBITDA from compute_cyber_ebitda()

    # Build summary
    summary = {
        "scenario_title": context.get("scenario_title", "Cyber PMO"),
        # The date the data describes, not the day the report is generated
        "report_date": context.get("as_of_date") or datetime.now().strftime("%Y-%m-%d"),

        # Risk register summary with actual RiskIDs and amounts
        "risk_register_summary": {
            "total_risks": len(context.get("risks", [])),
            "top_5_risks_by_exposure": [
                {
                    "risk_id": r.get("id"),
                    "title": r.get("title"),
                    "domain": r.get("domain"),
                    "severity": r.get("severity"),
                    "exposure_millions": r.get("exposure_millions"),
                    "owner": r.get("owner"),
                    "status": r.get("status"),
                    "target_date": r.get("target_date")
                }
                for r in context.get("top_risks", [])[:5]
            ],
            "risks_by_severity": {
                "Critical": len([r for r in context.get("risks", []) if r.get("severity") == "Critical"]),
                "High": len([r for r in context.get("risks", []) if r.get("severity") == "High"]),
                "Medium": len([r for r in context.get("risks", []) if r.get("severity") == "Medium"]),
                "Low": len([r for r in context.get("risks", []) if r.get("severity") == "Low"])
            },
            "overdue_risks": [
                {
                    "risk_id": r.get("id"),
                    "title": r.get("title"),
                    "target_date": r.get("target_date")
                }
                for r in context.get("risks", [])
                if r.get("status") == "Overdue"
            ]
        },

        # Incident trends with actual IDs and MTTR
        "incident_trends": {
            "total_incidents": len(context.get("incidents", [])),
            "by_severity": {
                "Critical": len([i for i in context.get("incidents", []) if i.get("severity") == "Critical"]),
                "High": len([i for i in context.get("incidents", []) if i.get("severity") == "High"]),
                "Medium": len([i for i in context.get("incidents", []) if i.get("severity") == "Medium"])
            },
            "avg_mttr_hours": computed_kpis.get("incident_kpis", {}).get("mttr_hours", "not available"),
            "mttr_basis": computed_kpis.get("incident_kpis", {}).get("mttr_basis", "resolved incidents"),
            "mttr_by_severity": computed_kpis.get("incident_kpis", {}).get("mttr_by_severity", {}),
            "open_incidents": len([i for i in context.get("incidents", [])
                                   if str(i.get("status", "")).strip().lower() not in ("resolved", "closed")]),
            # The incident log has no column for data volume exfiltrated; list the
            # attempts by type instead of counting a field that is always empty.
            "exfiltration_attempts": [
                i.get("incident_id") for i in context.get("incidents", [])
                if "exfiltrat" in str(i.get("type", "")).lower()
            ],
            "exfiltrated_volume_recorded": False,
            # Every incident in the log, oldest first.
            "incidents": [
                {
                    "incident_id": i.get("incident_id"),
                    "date": i.get("date"),
                    "type": i.get("type"),
                    "severity": i.get("severity"),
                    "status": i.get("status"),
                    "system": i.get("affected_system") or i.get("system"),
                    "root_cause": i.get("root_cause"),
                    "time_to_detect_hours": i.get("time_to_detect_hours"),
                    "mttr_hours": (
                        i.get("mttr_hours")
                        if str(i.get("status", "")).strip().lower() in ("resolved", "closed")
                        else "not resolved yet"
                    )
                }
                for i in sorted(context.get("incidents", []), key=lambda x: str(x.get("date") or ""))
            ],
            "slowest_to_resolve": [
                {"incident_id": i.get("incident_id"), "severity": i.get("severity"), "mttr_hours": i.get("mttr_hours")}
                for i in sorted(context.get("incidents", []), key=lambda x: x.get("mttr_hours") or 0, reverse=True)[:3]
            ],
            # Weekly counts from the weekly metrics file, oldest first.
            "weekly_incidents": [
                {
                    "week_start": m.get("week_start"),
                    "detected": m.get("incidents_detected"),
                    "resolved": m.get("incidents_resolved"),
                    "mean_time_to_resolve_hours": m.get("mean_time_to_resolve_hours")
                }
                for m in context.get("security_metrics", [])
            ]
        },

        # Vulnerability aging stats with SLA breaches
        "vulnerability_aging_stats": {
            "total_vulnerabilities": len(context.get("vulnerabilities", [])),
            "by_severity": computed_kpis.get("vulnerability_kpis", {}).get("by_severity", {}),
            "critical_over_30days": computed_kpis.get("vulnerability_kpis", {}).get("critical_over_30days", "not available"),
            "high_over_60days": computed_kpis.get("vulnerability_kpis", {}).get("high_over_60days", "not available"),
            "sla_breach_rate_pct": computed_kpis.get("vulnerability_kpis", {}).get("sla_breach_rate_pct", 0),
            "sla_breaches_count": security_debt.get("sla_breaches", 0),
            "avg_days_open": computed_kpis.get("vulnerability_kpis", {}).get("avg_days_open", 0),
            "avg_cvss": computed_kpis.get("vulnerability_kpis", {}).get("avg_cvss_score", "not available"),
            "with_exploit_available": computed_kpis.get("vulnerability_kpis", {}).get("exploit_available_count", "not available"),
            "sla_breached_vulns": [
                {
                    "finding_id": v.get("finding_id"),
                    "cve": v.get("cve") or "not available",
                    "asset": v.get("asset"),
                    "severity": v.get("severity"),
                    "cvss": v.get("cvss"),
                    "days_open": v.get("days_open"),
                    "exploit_available": v.get("exploit_available")
                }
                # Oldest first, so the list the model sees starts with the longest-open findings
                for v in sorted(context.get("vulnerabilities", []),
                                key=lambda x: x.get("days_open") or 0, reverse=True)
                if v.get("is_sla_breach")
            ][:10]
        },

        # Control gaps by CISSP domain
        "control_gaps_by_domain": {
            "total_controls": len(context.get("controls", [])),
            "total_gaps": len(context.get("control_gaps", [])),
            # Counts by audit status. Maturity scores are passed only when the file has them.
            "status_counts": {
                "healthy": computed_kpis.get("control_compliance_kpis", {}).get("healthy_count"),
                "at_risk": computed_kpis.get("control_compliance_kpis", {}).get("at_risk_count"),
                "failing": computed_kpis.get("control_compliance_kpis", {}).get("failing_count")
            },
            "maturity_scores_available": "avg_maturity_pct" in computed_kpis.get("control_compliance_kpis", {}),
            "avg_maturity_pct": computed_kpis.get("control_compliance_kpis", {}).get("avg_maturity_pct", "not available"),
            "top_gap_domains": computed_kpis.get("control_compliance_kpis", {}).get("top_gap_domains") or "not available",
            "critical_control_gaps": [
                {
                    "control_id": c.get("control_id"),
                    "cissp_domain": c.get("cissp_domain"),
                    "control_name": c.get("control_name"),
                    "status": c.get("status"),
                    "owner": c.get("owner"),
                    "maturity_score": c.get("maturity_score") if c.get("maturity_score") is not None else "not available",
                    "gap_description": c.get("notes") or "not recorded",
                    "coverage_pct": c.get("coverage_pct") if c.get("coverage_pct") is not None else "not available",
                    "last_audit_date": c.get("last_audit_date") or "not recorded",
                    "next_review_date": c.get("next_review_date") or "not recorded",
                    "remediation_plan": c.get("remediation_plan") or "not recorded"
                }
                for c in context.get("control_gaps", [])
            ][:5],
            "at_risk_controls": [
                {
                    "control_id": c.get("control_id"),
                    "cissp_domain": c.get("cissp_domain"),
                    "control_name": c.get("control_name"),
                    "owner": c.get("owner"),
                    "gap_description": c.get("notes") or "not recorded",
                    "coverage_pct": c.get("coverage_pct") if c.get("coverage_pct") is not None else "not available",
                    "last_audit_date": c.get("last_audit_date") or "not recorded",
                    "next_review_date": c.get("next_review_date") or "not recorded"
                }
                for c in context.get("controls", [])
                if str(c.get("status", "")).strip().lower() == "at risk"
            ]
        },

        # Compliance score
        "compliance_summary": {
            # Two scopes, kept apart: the weekly metrics cover the whole control estate;
            # the detail files are a watch list of key controls and requirements.
            "estate_wide": {
                "scope": "whole control estate, from the latest week of the weekly metrics file",
                "week_start": (context.get("security_metrics") or [{}])[-1].get("week_start"),
                "compliance_score_pct": (context.get("security_metrics") or [{}])[-1].get("compliance_score_pct", "not available"),
                "controls_effective_pct": (context.get("security_metrics") or [{}])[-1].get("controls_effective_pct", "not available")
            },
            "watch_list": {
                "scope": "the tracked requirements and key controls in the detail files, not the whole estate",
                "requirements": {
                    "total": computed_kpis.get("control_compliance_kpis", {}).get("requirements_total"),
                    "healthy": computed_kpis.get("control_compliance_kpis", {}).get("requirements_healthy"),
                    "at_risk": computed_kpis.get("control_compliance_kpis", {}).get("requirements_at_risk"),
                    "failing": computed_kpis.get("control_compliance_kpis", {}).get("requirements_failing")
                },
                "key_controls": {
                    "total": len(context.get("controls", [])),
                    "healthy": computed_kpis.get("control_compliance_kpis", {}).get("healthy_count"),
                    "at_risk": computed_kpis.get("control_compliance_kpis", {}).get("at_risk_count"),
                    "failing": computed_kpis.get("control_compliance_kpis", {}).get("failing_count")
                }
            },
            "by_framework": computed_kpis.get("control_compliance_kpis", {}).get("by_framework") or "not available",
            "frameworks_at_risk": [
                fw for fw, data in computed_kpis.get("control_compliance_kpis", {}).get("by_framework", {}).items()
                if data.get("compliant_pct", 100) < 80
            ] if computed_kpis.get("control_compliance_kpis", {}).get("by_framework") else "not available"
        },

        # Program backlog metrics
        "program_backlog_metrics": {
            "total_tasks": program_backlog.get("total_tasks", 0),
            "overdue_count": program_backlog.get("overdue_count", 0),
            "overdue_pct": computed_kpis.get("program_governance_kpis", {}).get("overdue_pct", 0),
            "at_risk_count": program_backlog.get("at_risk_count", 0),
            "blocked_count": program_backlog.get("blocked_count", 0),
            "avg_completion_pct": (
                round(sum(t.get("completion_pct") or 0 for t in context.get("program_tasks", []))
                      / len(context.get("program_tasks", [])), 1)
                if context.get("program_tasks") else "not available"
            ),
            "tasks_by_status": computed_kpis.get("program_governance_kpis", {}).get("by_status", {}),
            "overdue_tasks": [
                {
                    "task_id": t.get("task_id") or t.get("id"),
                    "title": t.get("title"),
                    "priority": t.get("priority") or "not recorded",
                    "owner": t.get("owner"),
                    "due_date": t.get("due_date"),
                    "days_overdue": t.get("days_overdue"),
                    "related_risk_id": t.get("related_risk_id") or "not recorded"
                }
                for t in program_backlog.get("overdue_tasks", [])
            ][:5],
            "top_blocked_tasks": computed_kpis.get("program_governance_kpis", {}).get("top_blocked_tasks", [])
        },

        # Stakeholder sentiment summary
        "stakeholder_sentiment": {
            "total_stakeholders": len(context.get("stakeholders_raw", [])),
            # Counts of the Attitude each stakeholder is recorded with, and of the
            # Sentiment label on each executive update, exactly as the files state them.
            "attitude_counts": _value_counts(context.get("stakeholders_raw", []), "attitude"),
            "exec_update_sentiment_counts": _value_counts(context.get("exec_updates", []), "sentiment", "Sentiment"),
            "high_influence_blockers": [
                {
                    "name": sh.get("name"),
                    "role": sh.get("role"),
                    "function": sh.get("function"),
                    "notes": sh.get("notes")
                }
                for sh in context.get("stakeholder_quadrants", {}).get("high_influence_resistant", [])
            ],
            "neutral": [
                {"name": sh.get("name"), "role": sh.get("role"), "influence": sh.get("influence")}
                for sh in context.get("stakeholder_quadrants", {}).get("neutral", [])
            ],
            "champions": [
                {
                    "name": sh.get("name"),
                    "role": sh.get("role"),
                    "function": sh.get("function")
                }
                for sh in context.get("stakeholder_quadrants", {}).get("high_influence_supportive", [])
            ]
        },

        # Threat intelligence: every entry in the threat-intel file
        "threat_intelligence": [
            {
                "threat_id": t.get("ThreatID") or t.get("id"),
                "threat_actor": t.get("ThreatActor") or t.get("actor"),
                "campaign": t.get("Campaign") or t.get("campaign"),
                "first_seen": t.get("FirstSeen"),
                "last_seen": t.get("LastSeen"),
                "mitre_technique": t.get("TTP") or t.get("ttps"),
                "severity": t.get("Severity") or t.get("severity"),
                "active_exploit": t.get("ActiveExploit"),
                "mitigation_status": t.get("MitigationStatus"),
                "notes": t.get("Notes")
            }
            for t in context.get("threat_intel", [])
        ],

        # Financial exposure breakdown with RiskID attribution (ENHANCED with 6-component EBITDA)
        "financial_exposure_breakdown": {
            # NEW DETAILED EBITDA (6 components)
            "baseline_ebitda_millions": ebitda_waterfall.get("baseline_ebitda_millions", 100),
            "regulatory_penalties_millions": ebitda_waterfall.get("regulatory_penalties_millions", 0),
            "downtime_cost_millions": ebitda_waterfall.get("downtime_cost_millions", 0),
            "reputational_impact_millions": ebitda_waterfall.get("reputational_impact_millions", 0),
            "opex_drag_millions": ebitda_waterfall.get("opex_drag_millions", 0),
            "opex_drag_note": (
                "opex_drag is the risk register's operational cost plus an assumed "
                "per-incident response cost by severity; operational_drag below is the "
                "risk register's operational cost alone"
            ),
            "remediation_investment_millions": ebitda_waterfall.get("remediation_investment_millions", 0),
            "residual_risk_millions": ebitda_waterfall.get("residual_risk_millions", 0),
            "total_ebitda_impact_millions": ebitda_waterfall.get("total_impact_millions", 0),
            "risk_adjusted_ebitda_millions": ebitda_waterfall.get("risk_adjusted_ebitda_millions", 100),
            "reduction_from_baseline_pct": ebitda_waterfall.get("reduction_from_baseline_pct", 0),

            # TOP 3 FINANCIAL RISK DRIVERS (with RiskIDs)
            "top_risk_drivers": ebitda_waterfall.get("top_risk_drivers", []),

            # 7-DAY INVESTMENT RECOMMENDATIONS
            "recommendations_7day": ebitda_waterfall.get("recommendations_7day", []),

            # REMEDIATION BREAKDOWN
            "remediation_breakdown": ebitda_waterfall.get("remediation_breakdown", {}),

            # WATERFALL COMPONENTS (for chart)
            "waterfall_components": ebitda_waterfall.get("waterfall_components", []),

            # LEGACY FIELDS (for backward compatibility)
            "gross_exposure_millions": ebitda_impact.get("gross_exposure_millions", 0),
            "revenue_risk_millions": ebitda_impact.get("revenue_risk_millions", 0),
            "compliance_penalties_millions": ebitda_impact.get("compliance_penalties_millions", 0),
            "operational_drag_millions": ebitda_impact.get("operational_drag_millions", 0),
            "risk_attribution_by_domain": ebitda_impact.get("risk_attribution", {})
        },

        # Security debt with trend
        "security_debt": {
            "total_score": security_debt.get("total_score", 0),
            "level": security_debt.get("level", "Unknown"),
            "components": {
                "critical_vulns_open": security_debt.get("critical_vulns_open", 0),
                "high_vulns_open": security_debt.get("high_vulns_open", 0),
                "sla_breaches": security_debt.get("sla_breaches", 0),
                "overdue_tasks": security_debt.get("overdue_tasks", 0),
                "control_gaps": security_debt.get("control_gaps", 0)
            },
            "weekly_trend_first_week": (context.get("security_metrics") or [{}])[0].get("week_start"),
            "weekly_trend_last_week": (context.get("security_metrics") or [{}])[-1].get("week_start"),
            "weekly_trend_span_weeks": max(len(context.get("security_metrics", [])) - 1, 0),
            "weekly_trend": [
                {
                    "week_start": m.get("week_start"),
                    "security_debt_count": m.get("security_debt_count"),
                    "critical_vulns": m.get("critical_vulns_open"),
                    "sla_breaches": m.get("sla_breach_count"),
                    "mean_time_to_patch_days": m.get("mean_time_to_patch_days"),
                    "controls_effective_pct_estate_wide": m.get("controls_effective_pct"),
                    "compliance_score_pct_estate_wide": m.get("compliance_score_pct")
                }
                for m in context.get("security_metrics", [])
            ]
        },

        # Vulnerability hotspots
        "vulnerability_hotspots": [
            {
                "asset": vh.get("asset"),
                "vulnerability_count": vh.get("total_vulns", vh.get("count")),
                "critical_count": vh.get("critical_count"),
                "high_count": vh.get("high_count"),
                "sla_breach_count": vh.get("sla_breaches", vh.get("sla_breach_count"))
            }
            for vh in context.get("vuln_hotspots", [])
        ][:5],

        # Cyber Risk Heatmap (Impact × Likelihood matrix)
        "cyber_risk_matrix": _risk_matrix_summary(context.get("cyber_risk_matrix", {})),

        # Actual numbers for prompt interpolation
        "key_metrics": {
            "total_risks": len(context.get("risks", [])),
            "total_vulnerabilities": len(context.get("vulnerabilities", [])),
            "total_incidents": len(context.get("incidents", [])),
            "total_controls": len(context.get("controls", [])),
            "control_gaps": len(context.get("control_gaps", [])),
            "total_tasks": program_backlog.get("total_tasks", 0),
            "overdue_tasks": program_backlog.get("overdue_count", 0),
            "security_debt_score": security_debt.get("total_score", 0),
            "total_ebitda_impact": ebitda_impact.get("total_impact_millions", 0)
        }
    }

    return summary
