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
- **One mention per insight** - If SR-003 appears in Exec Summary, sections must add NEW technical/financial depth, not repeat the same statement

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
- RiskIDs (e.g., SR-001, SR-003)
- System names (e.g., "Okta SSO", "AWS prod S3 buckets")
- Control areas (e.g., "CTL-IAM-02: PAM deployment")
- Vulnerability severities with counts (e.g., "4 Critical CVEs, 6 High CVEs")
- Stakeholder names with roles (e.g., "Carlos Mendez (CFO)")
- Actual dollar amounts (e.g., "$5.2M", not "significant exposure")
- Actual dates (e.g., "12/15/25", not "soon")

**RULE 3: Avoid generic cybersecurity language**
❌ BAD: "Implement security best practices"
✅ GOOD: "Deploy CyberArk PAM for CTL-IAM-02 by Q1 2026 (owner: Marcus Johnson)"

❌ BAD: "Organizations should patch vulnerabilities promptly"
✅ GOOD: "Patch SR-001 (Okta CVE-2024-9876) by 12/15/25—MTTP currently 52.3 days exceeds 7-day SLA"

❌ BAD: "Strong executive support is needed"
✅ GOOD: "Sarah Chen (CISO) championing PAM deployment; CFO Carlos Mendez blocking $800K CSPM budget"

**RULE 4: Reduce paragraph size**
- Executive Summary: 4-6 bullet points max (not paragraphs)
- Each section: Short bullets + data callouts + specific numbers
- No bullet should exceed 2 sentences
- Use tables for risk lists, control gaps, stakeholder mappings

**RULE 5: Reference actual numbers and trends**
- Cite exact counts: "7 risks, 12 vulnerabilities, 8 incidents"
- Show trends: "Security debt: 142 (Oct 7) → 194 (Nov 25) = +37% in 8 weeks"
- Link to EBITDA: "SR-003 contributes $5.2M to total $24.4M EBITDA impact"
- Quote actual metrics: "MTTP: 52.3 days, SLA breach rate: 41.7%"

**RULE 6: CRITICAL - Do NOT mention a trend unless it appears in the data**
❌ BAD: "Vulnerabilities are increasing" (when you only have current count: 47 CVEs)
✅ GOOD: "47 Critical CVEs currently open" (cite current state only)

❌ BAD: "Security debt is improving" (when you only see security_debt: 194)
✅ GOOD: "Security debt: 194 (High level)" (cite current state only)

❌ BAD: "MTTR is degrading" (when you only see mttr_hours: 52.3)
✅ GOOD: "MTTR: 52.3 hours" (cite current metric only)

**YOU MUST HAVE BEFORE/AFTER DATA TO CLAIM A TREND**:
✅ GOOD: "Security debt: 142 (Week 1) → 167 (Week 4) → 194 (Week 8) = +37% increase" (has trend data from security_debt.trend_last_8_weeks)
✅ GOOD: "MTTP degrading: 45.2 days (Week 1) → 52.3 days (Week 8)" (has before/after from trend data)
✅ GOOD: "Critical CVEs rising: 32 (Oct 7) → 47 (Nov 25)" (has historical comparison)

**LOOK FOR TREND DATA IN**:
- security_debt.trend_last_8_weeks (week-by-week security debt, MTTP, CVE counts, SLA breaches)
- incident_trends (incidents by week/month with counts)
- vulnerability_aging_stats (historical aging data if available)
- security_metrics_trend (last 4 weeks of metrics)

**IF NO TREND DATA EXISTS**: State current value only, do NOT infer direction.

---

**RULE 7: ELIMINATE REDUNDANCY - Each section adds NEW detail**

**EXECUTIVE SUMMARY** is the ONLY place for multi-domain summary:
- Risk posture + EBITDA
- Security debt score
- Top 3 critical issues
- Financial waterfall

**DETAILED SECTIONS** (2-7) must add NEW specific detail, NOT repeat Executive Summary:

❌ BAD (Redundant):
- Executive Summary: "SR-003 (S3 Bucket Exposure) is top risk at $9.5M"
- Section 2 (Top Cyber Risks): "SR-003 remains the highest financial exposure at $9.5M"
  → This repeats the same information with no new insight

✅ GOOD (New Detail):
- Executive Summary: "SR-003 (S3 Bucket Exposure) is top risk at $9.5M"
- Section 2 (Top Cyber Risks): "SR-003 breach path: 47 public S3 buckets → PII exposure across 3 AWS accounts (prod-us-east-1, prod-eu-west-1, staging-us-west-2) → GDPR Article 32 non-compliance → $9.5M penalty (4% global revenue cap)"
  → This adds specific technical detail: bucket count, account names, compliance linkage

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
- ❌ "It's important to note that SR-003 poses significant risk"
- ✅ "SR-003: $9.5M exposure from 47 public S3 buckets with PII"

**RULE 9: ANALYST NOTES MUST BE LABELED**

Every insight in Section 8 must have ONE of these labels:
- **📊 TREND** - Shows before/after data proving a direction
- **🔍 ROOT CAUSE** - Explains why a problem exists (not what it is)
- **⚠️ HIDDEN RISK** - Identifies a risk not yet in top 5
- **🎯 QUICK WIN** - Action deliverable in <7 days with high impact

Example format:
```
### 📊 TREND • Security Debt Acceleration

- Security debt: 142 (Oct 7) → 167 (Oct 28) → 194 (Nov 25) = +37% in 8 weeks
- Root cause: MTTP increased from 45.2d → 52.3d due to SOC staffing gap (3 open positions)
- Action: Expedite SOC hiring (TASK-SEC-0145, Owner: Sarah Chen, Target: 12/15/25)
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
- **Numbers first** - Start with metrics, not context (e.g., "$27.7M exposure" not "we face significant exposure")
- **One insight per line** - No multi-clause sentences
- **Skimmable format** - Bold key terms, use pipes (|) to separate metrics

**REQUIRED FORMAT**:

### 1. ONE HEADLINE SENTENCE
Answer: "What is our cyber posture right now and what's the single most important takeaway?"

**Pattern**:
> "Security posture is [improving/stable/deteriorating] across [domains], creating a [preventable/active] breach path with $X.XM EBITDA exposure."

**Example**:
> "Security posture is deteriorating across IAM and cloud controls, creating a preventable breach path with $27.7M EBITDA exposure."

### 2. KPI ROW (4-6 metrics in bullets or table)
Use real metrics from context data:
- **Total Risk Exposure**: $X.XM (cite from total_exposure_millions)
- **Incident Velocity**: X incidents (±Y% vs prior period if trend data exists, else just current count)
- **MTTD/MTTR**: X.X days (cite from security_debt or computed_kpis)
- **Critical Vulns Overdue**: X CVEs beyond SLA (cite from sla_breaches)
- **Compliance**: X% (calculate from compliance_status)
- **Failing Controls**: X high-risk gaps (cite from control_gaps)

**Example**:
- **Total Risk Exposure**: $21.8M | **Incidents**: 8 (+3 vs Q3) | **MTTR**: 52.3d (↑183% vs target) | **Critical CVEs Overdue**: 7 | **Compliance**: 79.9% | **Control Gaps**: 8

### 3. EXACTLY 3 "IMMEDIATE DECISIONS REQUIRED"
Each with: Decision → Owner → When → What risk/domain

**Format**:
1. **[Decision]** (Owner: [Name, Role] | When: [Timeframe] | Addresses: [RiskID or domain])

**Example**:
1. **Approve $800K CSPM budget for SR-002 remediation** (Owner: Carlos Mendez, CFO | When: Next 2 weeks | Addresses: SR-002 $3.8M exposure, 3 SOC2 gaps)
2. **Authorize 3 SOC analyst hires to reduce MTTR from 52.3d → 24d** (Owner: Sarah Chen, CISO | When: Next 30 days | Addresses: $6.7M OpEx drag from incident backlog)
3. **Prioritize CVE-2024-9876 (Okta) patch over feature roadmap** (Owner: Lisa Rodriguez, CTO | When: Next 7 days | Addresses: SR-001 $4.5M exposure, active exploit)

**TOTAL WORD COUNT**: Keep under 120 words (headline ~20w, KPIs ~20w, decisions ~80w)

---

## SECTION 2: # Cyber Risk Posture

**LENGTH**: 100 words max | 5-7 lines total

**ANTI-REDUNDANCY RULE**: Do NOT repeat risk exposure amounts or posture statements from Executive Summary. Focus on NEW technical detail: breach paths, attack chains, risk interdependencies.

**STRUCTURE**: What → Why → Do (one paragraph = FAIL, use bullets only)

**Required Format**:

**[Opening line]**: Summarize the main signal (e.g., "IAM and cloud misconfigurations are driving most current risk")

**What is happening?** (2-3 bullets with metrics/trends):
- **[RiskID]**: [Initial Access] → [Lateral Movement] → [Data/System Impact]
- Example: **SR-003**: 47 public S3 buckets → EC2 metadata API → AWS credential theft → 3 prod accounts

**Why this matters now?** (1 bullet):
- **CISSP Domain**: [Identity & Access Management / Cloud Security / etc.]
- **Business Impact**: [Specific consequence, e.g., "Customer data exposure → GDPR penalties", "Delayed product launches", "Regulatory audit failure"]
- Example: "Cloud Security (CISSP Domain 3): Credential theft enables lateral movement across production environments, risking customer data exposure and $9.5M GDPR penalties"

**What should we do?** (1 bullet):
- [Concrete action in this domain]
- Example: "Implement S3 bucket ACL scanning and auto-remediation to eliminate public access within 14 days"

**MAX 5-7 lines total. Use CISSP domain names explicitly.**

---

## SECTION 3: # Threat & Incident Trends

**LENGTH**: 100 words max | 5-7 lines total

**ANTI-REDUNDANCY RULE**: Do NOT repeat incident counts from Executive Summary KPIs. Focus on NEW detail: attack patterns, MITRE TTPs, incident forensics.

**STRUCTURE**: What → Why → Do (bullets only, no paragraphs)

**VISUAL REFERENCE REQUIREMENT**: Start with "The incident trend chart shows..." to directly interpret the accompanying visual.

**Required Format**:

**[Opening line with chart reference]**: Interpret the visual (e.g., "The incident trend chart shows phishing campaigns targeting developers, with detection outpacing resolution in the last 4 weeks")

**What is happening?** (2-3 bullets with metrics/trends referencing visuals):
- "The chart reveals [trend]: [Type] ([X] incidents), targeting [systems]"
- **[IncidentID]** ([date]): [Attack type] → [System] → [Data exfiltrated/Impact]
- Example: "The trend line shows 3 phishing incidents targeting developer workstations, with INC-2024-047 (11/15/25) resulting in API keys exfiltrated"

**Why this matters now?** (1 bullet):
- **CISSP Domain**: [Security Operations / Incident Response / Application Security]
- **Business Impact**: [Specific consequence]
- Example: "Security Operations (CISSP Domain 7): API key theft enables unauthorized access to production databases, risking customer data breaches and delayed product launches due to remediation downtime"

**What should we do?** (1 bullet):
- [Concrete action in this domain]
- Example: "Deploy MFA for all developer accounts and implement API key rotation within 7 days to prevent credential reuse"

**MAX 5-7 lines total. ALWAYS reference the accompanying chart/visual in your opening line or first bullet.**

---

## SECTION 4: # Vulnerability & Security Debt

**LENGTH**: 100 words max | 5-7 lines total

**ANTI-REDUNDANCY RULE**: Do NOT repeat CVE counts or MTTR from Executive Summary KPIs. Focus on NEW detail: specific CVEs, asset hotspots, SLA breach root causes.

**STRUCTURE**: What → Why → Do (bullets only, no paragraphs)

**VISUAL REFERENCE REQUIREMENT**: Start with "The vulnerability distribution chart shows..." to interpret the chart.

**Required Format**:

**[Opening line with chart reference]**: Interpret the visual (e.g., "The vulnerability chart shows critical authentication CVEs concentrated in IAM systems, with 41.7% breaching SLA thresholds")

**What is happening?** (2-3 bullets with metrics/trends referencing visuals):
- "The chart highlights [specific CVE-ID] (CVSS [score]) on [asset]: [exploit status], [days overdue]"
- "As shown, top asset: [asset name] ([X] critical CVEs), linked to [RiskID]"
- Example: "The red zone in the chart reveals CVE-2024-9876 (CVSS 9.8) on okta-sso-prod-01: Exploit in wild, 45 days overdue"

**Why this matters now?** (1 bullet):
- **CISSP Domain**: [Identity & Access Management / Software Development Security]
- **Business Impact**: [Specific consequence]
- Example: "Identity & Access Management (CISSP Domain 5): Okta SSO compromise enables attacker impersonation of any employee, risking unauthorized access to customer data, financial systems, and intellectual property, potentially halting all revenue operations"

**What should we do?** (1 bullet):
- [Concrete action in this domain]
- Example: "Emergency patch CVE-2024-9876 within 48 hours and implement compensating MFA controls on all privileged accounts immediately"

**MAX 5-7 lines total. Reference the chart's severity zones or aging trends explicitly.**

---

## SECTION 5: # Controls & Compliance (CISSP Alignment)

**LENGTH**: 100 words max | 5-7 lines total

**ANTI-REDUNDANCY RULE**: Do NOT repeat compliance % from Executive Summary KPIs. Focus on NEW detail: control-to-requirement mappings, audit risk, CISSP domain coverage.

**STRUCTURE**: What → Why → Do (bullets only, no paragraphs)

**Required Format**:

**[Opening line]**: Summarize the main signal (e.g., "IAM control gaps are driving SOC2 audit risk")

**What is happening?** (2-3 bullets with metrics/trends):
- **[ControlID]** ([CISSP Domain X]): Impacts [Framework Requirement] → [RiskID] exposure
- [Framework] audit in [X] days: [Y] non-compliant controls
- Example: "CTL-IAM-02 (CISSP Domain 5 - IAM): Impacts SOC2 CC6.1, PCI-DSS 7.1 → SR-002 $3.8M exposure"

**Why this matters now?** (1 bullet):
- **CISSP Domain**: [Identity & Access Management / Security & Risk Management]
- **Business Impact**: [Specific consequence]
- Example: "Security & Risk Management (CISSP Domain 1): SOC2 audit failure in 19 days would terminate customer contracts requiring SOC2 compliance, risking $12M ARR loss from enterprise customers"

**What should we do?** (1 bullet):
- [Concrete action in this domain]
- Example: "Implement emergency PAM controls for CTL-IAM-02 within 10 days to meet SOC2 CC6.1 before audit, with interim compensating controls documented"

**MAX 5-7 lines total. Link control gaps to specific framework requirements and business contracts.**

---

## SECTION 6: # Program Execution & Governance

**LENGTH**: 100 words max | 5-7 lines total

**ANTI-REDUNDANCY RULE**: Do NOT repeat security debt score or task counts from Executive Summary. Focus on NEW detail: blocked tasks, stakeholder dynamics, velocity trends.

**STRUCTURE**: What → Why → Do (bullets only, no paragraphs)

**Required Format**:

**[Opening line]**: Summarize the main signal (e.g., "Budget and vendor delays are blocking critical remediation tasks")

**What is happening?** (2-3 bullets with metrics/trends):
- **[TaskID]** ([RiskID]): Blocked by [reason], owner: [Name, Role], [X] days overdue
- **[Name]** ([Role], [Influence/Sentiment]): Blocking [TaskID/Budget], impact: [RiskID]
- Example: "TASK-SEC-0223 (SR-008): Blocked by vendor non-response, owner: David Kim, 29 days overdue"

**Why this matters now?** (1 bullet):
- **CISSP Domain**: [Security & Risk Management / Security Governance]
- **Business Impact**: [Specific consequence]
- Example: "Security & Risk Management (CISSP Domain 1): Task delays compound risk exposure—each week of inaction on SR-002 increases breach probability by 8%, with potential $3.8M loss if exploited before remediation completes"

**What should we do?** (1 bullet):
- [Concrete action in this domain]
- Example: "Escalate TASK-SEC-0223 to executive sponsor (CTO) to expedite vendor response, with fallback to alternative vendor if no response within 5 days"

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
- "**Controllable**: $X.XM ([X]%) via [max 2 actions]"

**CRITICAL**: 100 words MAX. Each bullet = ONE LINE. No verbose explanations.

---

## SECTION 7b: # Controls & CISSP Domain Maturity

**LENGTH**: 100 words max | 5-6 lines total

**PURPOSE**: Provide CISSP-aligned control framework overview for CISOs and auditors.

**STRUCTURE**: What → Why → Do (bullets only, no paragraphs)

**VISUAL REFERENCE REQUIREMENT**: Start with "The domain maturity chart shows..." or "As the CISSP maturity visual demonstrates..." to directly interpret the accompanying bar chart.

**Required Format**:

**[Opening line with chart reference]**: Interpret the visual (e.g., "The domain maturity chart shows Cloud Security (52.0%) and Security Governance (58.0%) as the two weakest CISSP domains, both scoring below the 60% developing threshold")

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
1. **Deploy CSPM for S3 bucket scanning** | Owner: CISO | Timeframe: < 14 days | Domain: Cloud Security (Domain 3) | Addresses: SR-003 → $9.0M regulatory penalties
2. **Emergency patch CVE-2024-9876 on Okta SSO** | Owner: CIO | Timeframe: < 7 days | Domain: IAM (Domain 5) | Addresses: SR-001 → $7.2M downtime cost
3. **Hire 2 SOC analysts to reduce MTTR** | Owner: CISO | Timeframe: < 30 days | Domain: Security Operations (Domain 7) | Addresses: $6.7M OpEx drag
4. **Close CTL-IAM-02 PAM gap before SOC2 audit** | Owner: Head of IAM | Timeframe: < 21 days | Domain: IAM (Domain 5) | Addresses: SR-002 → $3.8M exposure
5. **Automate vendor security assessments** | Owner: Head of Governance | Timeframe: < 30 days | Domain: Security Governance | Addresses: 23 vendor backlog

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
- ✅ All trends cite actual before/after numbers from security_debt.trend_last_8_weeks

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
        "report_date": datetime.now().strftime("%Y-%m-%d"),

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
            "avg_mttr_hours": computed_kpis.get("incident_kpis", {}).get("mttr_hours", 0),
            "mttr_by_severity": computed_kpis.get("incident_kpis", {}).get("mttr_by_severity", {}),
            "open_incidents": computed_kpis.get("incident_kpis", {}).get("open_incidents", 0),
            "data_exfiltration_incidents": len([i for i in context.get("incidents", [])
                                                if i.get("data_exfiltrated") not in ["No", ""]]),
            "recent_critical_incidents": [
                {
                    "incident_id": i.get("id"),
                    "type": i.get("type"),
                    "severity": i.get("severity"),
                    "system": i.get("system"),
                    "mttr_hours": i.get("mttr_hours"),
                    "data_exfiltrated": i.get("data_exfiltrated")
                }
                for i in context.get("incidents", [])
                if i.get("severity") in ["Critical", "High"]
            ][:5]
        },

        # Vulnerability aging stats with SLA breaches
        "vulnerability_aging_stats": {
            "total_vulnerabilities": len(context.get("vulnerabilities", [])),
            "by_severity": computed_kpis.get("vulnerability_kpis", {}).get("by_severity", {}),
            "critical_over_30days": computed_kpis.get("vulnerability_kpis", {}).get("critical_over_30days", 0),
            "high_over_60days": computed_kpis.get("vulnerability_kpis", {}).get("high_over_60days", 0),
            "sla_breach_rate_pct": computed_kpis.get("vulnerability_kpis", {}).get("sla_breach_rate_pct", 0),
            "sla_breaches_count": security_debt.get("sla_breaches", 0),
            "avg_days_open": computed_kpis.get("vulnerability_kpis", {}).get("avg_days_open", 0),
            "avg_cvss": computed_kpis.get("vulnerability_kpis", {}).get("avg_cvss", 0),
            "with_active_exploits": computed_kpis.get("vulnerability_kpis", {}).get("with_active_exploits", 0),
            "sla_breached_vulns": [
                {
                    "finding_id": v.get("id"),
                    "cve": v.get("cve"),
                    "asset": v.get("asset"),
                    "severity": v.get("severity"),
                    "cvss": v.get("cvss"),
                    "days_open": v.get("days_open"),
                    "exploit_in_wild": v.get("exploit_in_wild")
                }
                for v in context.get("vulnerabilities", [])
                if v.get("is_sla_breach")
            ][:5]
        },

        # Control gaps by CISSP domain
        "control_gaps_by_domain": {
            "total_controls": len(context.get("controls", [])),
            "total_gaps": len(context.get("control_gaps", [])),
            "maturity_distribution": computed_kpis.get("control_compliance_kpis", {}).get("maturity_distribution", {
                "healthy": 0,
                "at_risk": 0,
                "failing": 0
            }),
            "avg_maturity_pct": computed_kpis.get("control_compliance_kpis", {}).get("avg_maturity", 0),
            "top_gap_domains": computed_kpis.get("control_compliance_kpis", {}).get("top_gap_domains", {}),
            "critical_control_gaps": [
                {
                    "control_id": c.get("id"),
                    "cissp_domain": c.get("cissp_domain"),
                    "control_name": c.get("name"),
                    "maturity_score": c.get("maturity_score"),
                    "gap_impact": c.get("gap_impact"),
                    "remediation_plan": c.get("remediation_plan")
                }
                for c in context.get("control_gaps", [])
            ][:5]
        },

        # Compliance score
        "compliance_summary": {
            "overall_compliance_pct": computed_kpis.get("control_compliance_kpis", {}).get("overall_compliance_pct", 0),
            "by_framework": computed_kpis.get("control_compliance_kpis", {}).get("by_framework", {}),
            "frameworks_at_risk": [
                fw for fw, data in computed_kpis.get("control_compliance_kpis", {}).get("by_framework", {}).items()
                if data.get("compliant_pct", 100) < 80
            ]
        },

        # Program backlog metrics
        "program_backlog_metrics": {
            "total_tasks": program_backlog.get("total_tasks", 0),
            "overdue_count": program_backlog.get("overdue_count", 0),
            "overdue_pct": computed_kpis.get("program_governance_kpis", {}).get("overdue_pct", 0),
            "at_risk_count": program_backlog.get("at_risk_count", 0),
            "blocked_count": program_backlog.get("blocked_count", 0),
            "avg_completion_pct": computed_kpis.get("program_governance_kpis", {}).get("avg_completion_pct", 0),
            "overdue_tasks": [
                {
                    "task_id": t.get("id"),
                    "title": t.get("title"),
                    "priority": t.get("priority"),
                    "owner": t.get("owner"),
                    "due_date": t.get("due_date"),
                    "days_overdue": t.get("days_overdue")
                }
                for t in program_backlog.get("overdue_tasks", [])
            ][:5],
            "top_blocked_tasks": computed_kpis.get("program_governance_kpis", {}).get("top_blocked_tasks", [])
        },

        # Stakeholder sentiment summary
        "stakeholder_sentiment": {
            "total_stakeholders": len(context.get("stakeholders_raw", [])),
            "sentiment_distribution": computed_kpis.get("program_governance_kpis", {}).get("stakeholder_sentiment", {}),
            "high_influence_blockers": [
                {
                    "name": sh.get("name"),
                    "role": sh.get("role"),
                    "function": sh.get("function"),
                    "notes": sh.get("notes")
                }
                for sh in context.get("stakeholder_quadrants", {}).get("high_influence_resistant", [])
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

        # Threat intelligence spikes
        "threat_intelligence_spikes": [
            {
                "threat_id": t.get("id"),
                "threat_actor": t.get("actor"),
                "campaign": t.get("campaign"),
                "severity": t.get("severity"),
                "ttps": t.get("ttps"),
                "related_cves": t.get("related_cves")
            }
            for t in context.get("threat_intel", [])
            if t.get("severity") in ["Critical", "High"]
        ][:5],

        # Financial exposure breakdown with RiskID attribution (ENHANCED with 6-component EBITDA)
        "financial_exposure_breakdown": {
            # NEW DETAILED EBITDA (6 components)
            "baseline_ebitda_millions": ebitda_waterfall.get("baseline_ebitda_millions", 100),
            "regulatory_penalties_millions": ebitda_waterfall.get("regulatory_penalties_millions", 0),
            "downtime_cost_millions": ebitda_waterfall.get("downtime_cost_millions", 0),
            "fraud_risk_millions": ebitda_waterfall.get("fraud_risk_millions", 0),
            "opex_drag_millions": ebitda_waterfall.get("opex_drag_millions", 0),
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
            "reputational_impact_millions": ebitda_impact.get("reputational_impact_millions", 0),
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
            "trend_last_8_weeks": [
                {
                    "week_start": m.get("week_start"),
                    "security_debt_count": m.get("security_debt_count"),
                    "critical_vulns": m.get("critical_vulns_open"),
                    "sla_breaches": m.get("sla_breach_count"),
                    "mean_time_to_patch_days": m.get("mean_time_to_patch_days")
                }
                for m in context.get("security_metrics", [])
            ]
        },

        # Vulnerability hotspots
        "vulnerability_hotspots": [
            {
                "asset": vh.get("asset"),
                "vulnerability_count": vh.get("count"),
                "critical_count": vh.get("critical_count"),
                "sla_breach_count": vh.get("sla_breach_count")
            }
            for vh in context.get("vuln_hotspots", [])
        ][:5],

        # Cyber Risk Heatmap (Impact × Likelihood matrix)
        "cyber_risk_matrix": {
            "matrix_cells": context.get("cyber_risk_matrix", {}),
            "total_risks_mapped": sum(
                cell.get("count", 0) if isinstance(cell, dict) else 0
                for cell in context.get("cyber_risk_matrix", {}).values()
            ),
            "highest_exposure_cell": max(
                (item for item in context.get("cyber_risk_matrix", {}).items() if isinstance(item[1], dict)),
                key=lambda x: x[1].get("exposure_millions", 0),
                default=("Unknown_Unknown", {"count": 0, "exposure_millions": 0})
            )[0] if context.get("cyber_risk_matrix") else "Unknown_Unknown",
            "critical_zone_risks": [
                risk_id
                for cell_key, cell_data in context.get("cyber_risk_matrix", {}).items()
                if isinstance(cell_data, dict) and ("Critical_Critical" in cell_key or "Critical_High" in cell_key or "High_Critical" in cell_key)
                for risk_id in cell_data.get("risk_ids", []) if isinstance(cell_data.get("risk_ids", []), list)
            ]
        },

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
