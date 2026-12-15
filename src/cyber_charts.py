#!/usr/bin/env python3
"""
Cyber PMO Chart Generation Module

Generates data-driven visualizations for cybersecurity program intelligence:
- Incident trends
- Vulnerability severity distribution
- Control health and compliance
- Patch aging histogram
- Domain-level risk exposure
- EBITDA waterfall chart
"""

import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for server environments
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Rectangle
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any
from datetime import datetime


# Chart styling configuration
CHART_STYLE = {
    'figure.facecolor': 'white',
    'axes.facecolor': '#f8f9fa',
    'axes.edgecolor': '#dee2e6',
    'axes.labelcolor': '#212529',
    'text.color': '#212529',
    'xtick.color': '#495057',
    'ytick.color': '#495057',
    'grid.color': '#dee2e6',
    'grid.linestyle': '--',
    'grid.linewidth': 0.5,
    'font.size': 10,
    'axes.titlesize': 12,
    'axes.titleweight': 'bold',
    'figure.titlesize': 14,
    'figure.titleweight': 'bold'
}

# Color palette for severity levels
SEVERITY_COLORS = {
    'Critical': '#dc3545',  # Red
    'High': '#fd7e14',      # Orange
    'Medium': '#ffc107',    # Yellow
    'Low': '#28a745'        # Green
}

# Color palette for status
STATUS_COLORS = {
    'Healthy': '#28a745',   # Green
    'At Risk': '#ffc107',   # Yellow
    'Failing': '#dc3545',   # Red
    'Open': '#dc3545',
    'In Progress': '#ffc107',
    'Resolved': '#28a745'
}


def setup_chart_style():
    """Apply consistent styling to all charts."""
    plt.style.use('default')
    for key, value in CHART_STYLE.items():
        plt.rcParams[key] = value


def save_chart(fig, filename: str, output_dir: str = "output/charts/cyber") -> str:
    """
    Save chart to file and return the path.

    Args:
        fig: matplotlib figure object
        filename: name of the file (without extension)
        output_dir: directory to save charts

    Returns:
        str: path to saved chart
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    filepath = f"{output_dir}/{filename}.png"
    fig.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return filepath


def generate_incident_trend_chart(cyber_data: Dict[str, pd.DataFrame]) -> str:
    """
    Generate incident trend line chart over time.

    Shows:
    - Total incidents detected per week
    - Total incidents resolved per week
    - Moving average trend line

    Returns:
        str: path to saved chart
    """
    setup_chart_style()

    if "security_metrics" not in cyber_data:
        # Fallback if no metrics data
        return ""

    metrics_df = cyber_data["security_metrics"].copy()

    # Ensure week_start is datetime
    if "week_start" in metrics_df.columns:
        metrics_df["week_start"] = pd.to_datetime(metrics_df["week_start"], errors='coerce')
        metrics_df = metrics_df.sort_values("week_start")

    fig, ax = plt.subplots(figsize=(10, 6))

    # Plot incidents detected and resolved
    if "incidents_detected" in metrics_df.columns and "incidents_resolved" in metrics_df.columns:
        ax.plot(metrics_df["week_start"], metrics_df["incidents_detected"],
                marker='o', linewidth=2, color='#dc3545', label='Detected')
        ax.plot(metrics_df["week_start"], metrics_df["incidents_resolved"],
                marker='s', linewidth=2, color='#28a745', label='Resolved')

        # Add moving average
        if len(metrics_df) >= 3:
            ma_detected = metrics_df["incidents_detected"].rolling(window=3, min_periods=1).mean()
            ax.plot(metrics_df["week_start"], ma_detected,
                    linestyle='--', color='#6c757d', alpha=0.7, label='3-week MA (Detected)')

    ax.set_xlabel('Week', fontweight='bold')
    ax.set_ylabel('Incident Count', fontweight='bold')
    ax.set_title('Security Incident Trend (8-Week View)', fontweight='bold', fontsize=14)
    ax.legend(loc='best', framealpha=0.9)
    ax.grid(True, alpha=0.3)

    # Format x-axis dates
    fig.autofmt_xdate()

    return save_chart(fig, "incident_trend")


def generate_vulnerability_severity_chart(cyber_data: Dict[str, pd.DataFrame]) -> str:
    """
    Generate vulnerability severity bar chart.

    Shows:
    - Count of vulnerabilities by severity
    - SLA breach indicators
    - Exploits in wild indicators

    Returns:
        str: path to saved chart
    """
    setup_chart_style()

    if "vulnerability_findings" not in cyber_data:
        return ""

    vuln_df = cyber_data["vulnerability_findings"].copy()

    fig, ax = plt.subplots(figsize=(10, 6))

    # Count vulnerabilities by severity
    severity_counts = vuln_df["Severity"].value_counts()

    # Reorder by severity (Critical, High, Medium, Low)
    severity_order = ["Critical", "High", "Medium", "Low"]
    severity_counts = severity_counts.reindex(severity_order, fill_value=0)

    # Create bars
    bars = ax.bar(severity_counts.index, severity_counts.values,
                   color=[SEVERITY_COLORS.get(s, '#6c757d') for s in severity_counts.index],
                   edgecolor='white', linewidth=1.5)

    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}',
                ha='center', va='bottom', fontweight='bold', fontsize=11)

    # Add SLA breach annotations
    if "SLAStatus" in vuln_df.columns:
        sla_breaches = vuln_df[vuln_df["SLAStatus"] == "BREACH"].groupby("Severity").size()
        for i, severity in enumerate(severity_counts.index):
            if severity in sla_breaches.index:
                breach_count = sla_breaches[severity]
                ax.text(i, severity_counts[severity] * 0.5,
                        f'{breach_count} SLA\nbreach' if breach_count == 1 else f'{breach_count} SLA\nbreaches',
                        ha='center', va='center', fontsize=9, color='white', fontweight='bold',
                        bbox=dict(boxstyle='round,pad=0.5', facecolor='#000', alpha=0.7))

    ax.set_xlabel('Severity', fontweight='bold')
    ax.set_ylabel('Vulnerability Count', fontweight='bold')
    ax.set_title('Vulnerability Distribution by Severity', fontweight='bold', fontsize=14)
    ax.grid(True, axis='y', alpha=0.3)

    return save_chart(fig, "vulnerability_severity")


def generate_control_health_chart(cyber_data: Dict[str, pd.DataFrame]) -> str:
    """
    Generate control health and compliance stacked bar chart.

    Shows:
    - Control maturity by CISSP domain
    - Stacked bars: Healthy / At Risk / Failing

    Returns:
        str: path to saved chart
    """
    setup_chart_style()

    if "security_controls" not in cyber_data:
        return ""

    control_df = cyber_data["security_controls"].copy()

    # Categorize controls by maturity
    def categorize_maturity(score):
        if score >= 85:
            return "Healthy"
        elif score >= 60:
            return "At Risk"
        else:
            return "Failing"

    if "MaturityScore" in control_df.columns:
        control_df["MaturityCategory"] = control_df["MaturityScore"].apply(categorize_maturity)

    # Group by CISSP domain and maturity category
    if "CISPDomain" in control_df.columns and "MaturityCategory" in control_df.columns:
        domain_maturity = control_df.groupby(["CISPDomain", "MaturityCategory"]).size().unstack(fill_value=0)

        # Ensure all categories exist
        for cat in ["Healthy", "At Risk", "Failing"]:
            if cat not in domain_maturity.columns:
                domain_maturity[cat] = 0

        # Reorder columns
        domain_maturity = domain_maturity[["Healthy", "At Risk", "Failing"]]
    else:
        return ""

    fig, ax = plt.subplots(figsize=(12, 6))

    # Create stacked bar chart
    domain_maturity.plot(kind='bar', stacked=True, ax=ax,
                          color=[STATUS_COLORS["Healthy"], STATUS_COLORS["At Risk"], STATUS_COLORS["Failing"]],
                          edgecolor='white', linewidth=1.5)

    ax.set_xlabel('CISSP Domain', fontweight='bold')
    ax.set_ylabel('Control Count', fontweight='bold')
    ax.set_title('Security Control Health by CISSP Domain', fontweight='bold', fontsize=14)
    ax.legend(title='Maturity', loc='upper right', framealpha=0.9)
    ax.grid(True, axis='y', alpha=0.3)
    plt.xticks(rotation=45, ha='right')

    return save_chart(fig, "control_health")


def generate_patch_aging_histogram(cyber_data: Dict[str, pd.DataFrame]) -> str:
    """
    Generate vulnerability patch aging histogram.

    Shows:
    - Distribution of vulnerability age (days open)
    - SLA threshold markers
    - Color-coded by severity

    Returns:
        str: path to saved chart
    """
    setup_chart_style()

    if "vulnerability_findings" not in cyber_data:
        return ""

    vuln_df = cyber_data["vulnerability_findings"].copy()

    if "DaysOpen" not in vuln_df.columns or "Severity" not in vuln_df.columns:
        return ""

    fig, ax = plt.subplots(figsize=(10, 6))

    # Create histogram for each severity level
    severity_order = ["Critical", "High", "Medium", "Low"]
    bins = [0, 7, 30, 60, 90, 180, 365]
    bin_labels = ['0-7d', '8-30d', '31-60d', '61-90d', '91-180d', '180+d']

    # Group by severity and age buckets
    for severity in severity_order:
        if severity in vuln_df["Severity"].values:
            severity_data = vuln_df[vuln_df["Severity"] == severity]["DaysOpen"]
            if len(severity_data) > 0:
                ax.hist(severity_data, bins=bins, alpha=0.6,
                        label=severity, color=SEVERITY_COLORS.get(severity, '#6c757d'),
                        edgecolor='white', linewidth=1)

    # Add SLA threshold lines
    # SLA lines come from the findings file's own SLA_Days column; none are drawn without it.
    if "SLA_Days" in vuln_df.columns:
        sla_days = pd.to_numeric(vuln_df["SLA_Days"], errors="coerce")
        for severity in severity_order:
            limits = sorted(set(sla_days[vuln_df["Severity"] == severity].dropna().astype(int)))
            for limit in limits:
                ax.axvline(x=limit, color=SEVERITY_COLORS.get(severity, '#6c757d'), linestyle='--',
                           linewidth=2, alpha=0.7, label=f'{severity} SLA ({limit}d)')

    ax.set_xlabel('Days Open', fontweight='bold')
    ax.set_ylabel('Vulnerability Count', fontweight='bold')
    ax.set_title('Vulnerability Aging Distribution', fontweight='bold', fontsize=14)
    ax.legend(loc='upper right', framealpha=0.9)
    ax.grid(True, axis='y', alpha=0.3)

    return save_chart(fig, "patch_aging_histogram")


def generate_domain_risk_exposure_chart(cyber_data: Dict[str, pd.DataFrame]) -> str:
    """
    Generate domain-level risk exposure chart.

    Shows:
    - Total financial exposure by security domain
    - Risk count by domain
    - Dual-axis chart (exposure in $M, risk count)

    Returns:
        str: path to saved chart
    """
    setup_chart_style()

    if "security_risk_register" not in cyber_data or "security_financials" not in cyber_data:
        return ""

    risk_df = cyber_data["security_risk_register"].copy()
    financials_df = cyber_data["security_financials"].copy()

    # Merge risk register with financials
    if "RiskID" in risk_df.columns and "RiskID" in financials_df.columns:
        merged = risk_df.merge(financials_df, on="RiskID", how="left")
    else:
        return ""

    # Group by domain
    if "Domain" in merged.columns and "ExposureMillions" in merged.columns:
        domain_exposure = merged.groupby("Domain").agg({
            "ExposureMillions": "sum",
            "RiskID": "count"
        }).sort_values("ExposureMillions", ascending=False)
        domain_exposure.columns = ["ExposureMillion", "RiskCount"]
    else:
        return ""

    fig, ax1 = plt.subplots(figsize=(12, 6))

    # Bar chart for exposure
    x_pos = np.arange(len(domain_exposure))
    bars = ax1.bar(x_pos, domain_exposure["ExposureMillion"],
                    color='#0d6efd', alpha=0.7, edgecolor='white', linewidth=1.5,
                    label='EBITDA Exposure ($M)')

    # Add value labels on bars
    for i, bar in enumerate(bars):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'${height:.1f}M',
                ha='center', va='bottom', fontweight='bold', fontsize=10)

    ax1.set_xlabel('Security Domain', fontweight='bold')
    ax1.set_ylabel('EBITDA Exposure ($M)', fontweight='bold', color='#0d6efd')
    ax1.tick_params(axis='y', labelcolor='#0d6efd')
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(domain_exposure.index, rotation=45, ha='right')

    # Second y-axis for risk count
    ax2 = ax1.twinx()
    ax2.plot(x_pos, domain_exposure["RiskCount"],
             marker='o', color='#dc3545', linewidth=2.5, markersize=8,
             label='Risk Count')
    ax2.set_ylabel('Risk Count', fontweight='bold', color='#dc3545')
    ax2.tick_params(axis='y', labelcolor='#dc3545')

    # Title
    ax1.set_title('Financial Exposure by Security Domain', fontweight='bold', fontsize=14, pad=20)

    # Legends
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper right', framealpha=0.9)

    ax1.grid(True, axis='y', alpha=0.3)

    return save_chart(fig, "domain_risk_exposure")


def generate_ebitda_waterfall_chart(cyber_data: Dict[str, pd.DataFrame],
                                     ebitda_waterfall: Dict[str, Any]) -> str:
    """
    Generate enterprise-level EBITDA waterfall chart showing cybersecurity financial impact.

    Shows 7 components:
    1. Baseline EBITDA
    2. Regulatory Penalties (negative)
    3. Downtime Cost (negative)
    4. Reputational Impact (negative)
    5. OpEx Drag (negative)
    6. Remediation Investment (negative)
    7. Risk-Adjusted EBITDA (final)

    Returns:
        str: path to saved chart
    """
    setup_chart_style()

    if not ebitda_waterfall:
        return ""

    # Try new detailed format first, fall back to old format
    if "waterfall_components" in ebitda_waterfall:
        # Use structured waterfall components
        components = ebitda_waterfall["waterfall_components"]
        categories = [c["label"].replace(" ", "\n") for c in components]
        values = [c["value"] for c in components]

        # Extract baseline and final for coloring
        baseline = components[0]["value"]
        final = components[-1]["value"]

    else:
        # Fall back to old format
        baseline = ebitda_waterfall.get("baseline_ebitda_millions", 100.0)
        gross_exposure = ebitda_waterfall.get("gross_cyber_exposure_millions", 0.0)
        remediation = ebitda_waterfall.get("remediation_investment_millions", 0.0)
        residual = ebitda_waterfall.get("residual_risk_millions", 0.0)
        final = ebitda_waterfall.get("risk_adjusted_ebitda_millions", 100.0)

        categories = ['Baseline\nEBITDA', 'Gross Cyber\nExposure', 'Remediation\nInvestment',
                      'Residual\nRisk', 'Risk-Adjusted\nEBITDA']
        values = [baseline, -gross_exposure, -remediation, -residual, final]

    # Level each bar starts from: every deduction hangs from where the previous one ended.
    cumulative = []
    running_total = baseline if values else 0
    for i, val in enumerate(values):
        if i == 0 or i == len(values) - 1:
            cumulative.append(0)  # baseline and final bars stand on the axis
        else:
            cumulative.append(running_total)
            running_total += val

    fig, ax = plt.subplots(figsize=(14, 8))

    # Colors: green for baseline, red for penalties, orange for costs, yellow for investments, blue for final
    colors = ['#28a745', '#dc3545', '#fd7e14', '#f97316', '#fbbf24', '#fb923c', '#0ea5e9']

    # Ensure we have enough colors
    while len(colors) < len(categories):
        colors.append('#6c757d')

    # Draw waterfall bars
    for i in range(len(categories)):
        if i == 0:
            # Baseline bar (starts at 0)
            ax.bar(i, values[i], color=colors[i], edgecolor='white', linewidth=2)
            # Label
            ax.text(i, values[i]/2, f'${values[i]:.1f}M',
                    ha='center', va='center', fontweight='bold', fontsize=10, color='white')
        elif i == len(categories) - 1:
            # Final bar
            ax.bar(i, values[i], color=colors[i], edgecolor='white', linewidth=2)
            # Label
            ax.text(i, values[i]/2, f'${values[i]:.1f}M',
                    ha='center', va='center', fontweight='bold', fontsize=10, color='white')
        else:
            # Negative impact bars
            bar_height = abs(values[i])
            bar_bottom = cumulative[i]
            ax.bar(i, values[i], bottom=bar_bottom, color=colors[i],
                   edgecolor='white', linewidth=2)
            # Label: inside the bar when it is tall enough, otherwise just below it
            if bar_height >= 0.04 * baseline:
                ax.text(i, bar_bottom + values[i]/2, f'${bar_height:.1f}M',
                        ha='center', va='center', fontweight='bold', fontsize=10, color='white')
            else:
                ax.text(i, bar_bottom + values[i] - 0.012 * baseline, f'${bar_height:.1f}M',
                        ha='center', va='top', fontweight='bold', fontsize=10, color='#374151')

            # Connecting line to next bar
            if i < len(categories) - 1:
                next_level = cumulative[i] + values[i]
                ax.plot([i + 0.4, i + 0.6], [next_level, next_level],
                        'k--', linewidth=1, alpha=0.5)

    ax.set_xticks(range(len(categories)))
    ax.set_xticklabels(categories, fontweight='bold', fontsize=10)
    ax.set_ylabel('EBITDA ($M)', fontweight='bold', fontsize=12)
    ax.set_title('Cyber Financial Exposure: EBITDA Impact Waterfall', fontweight='bold', fontsize=14, pad=20)
    ax.grid(True, axis='y', alpha=0.3)
    ax.axhline(y=0, color='black', linewidth=1.5)

    # Add summary annotation
    total_impact = baseline - final
    reduction_pct = (total_impact / baseline * 100) if baseline > 0 else 0

    ax.text(0.98, 0.98, f'Total Impact: ${total_impact:.1f}M\nReduction: {reduction_pct:.1f}%',
            transform=ax.transAxes, ha='right', va='top',
            bbox=dict(boxstyle='round,pad=0.8', facecolor='#fff3cd', edgecolor='#ffc107', linewidth=2),
            fontsize=11, fontweight='bold')

    return save_chart(fig, "cyber_ebitda_waterfall")


def generate_mttr_by_severity_chart(cyber_data: Dict[str, pd.DataFrame]) -> str:
    """
    Generate MTTR by severity chart.

    Shows:
    - Mean Time to Resolve by incident severity
    - SLA target lines

    Returns:
        str: path to saved chart
    """
    setup_chart_style()

    if "security_incidents" not in cyber_data:
        return ""

    incident_df = cyber_data["security_incidents"].copy()

    if "Severity" not in incident_df.columns or "MTTR_Hours" not in incident_df.columns:
        return ""

    # Calculate MTTR by severity
    # Resolved incidents only: an open incident has no resolution time yet.
    if "Status" in incident_df.columns:
        incident_df = incident_df[incident_df["Status"].astype(str).str.strip().str.lower().isin(["resolved", "closed"])]
    mttr_by_severity = incident_df.groupby("Severity")["MTTR_Hours"].mean().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(10, 6))

    # Create horizontal bar chart
    bars = ax.barh(mttr_by_severity.index, mttr_by_severity.values,
                    color=[SEVERITY_COLORS.get(s, '#6c757d') for s in mttr_by_severity.index],
                    edgecolor='white', linewidth=1.5)

    # Add value labels
    for i, (severity, value) in enumerate(mttr_by_severity.items()):
        ax.text(value, i, f'  {value:.1f}h',
                va='center', fontweight='bold', fontsize=11)

    # Add SLA target lines
    # The incident log records no resolution SLA, so no target lines are drawn.

    ax.set_xlabel('Mean Time to Resolve (Hours)', fontweight='bold')
    ax.set_ylabel('Incident Severity', fontweight='bold')
    ax.set_title('Incident MTTR by Severity', fontweight='bold', fontsize=14)
    # No legend: the chart has no SLA lines to explain.
    ax.grid(True, axis='x', alpha=0.3)

    return save_chart(fig, "mttr_by_severity")


def generate_compliance_score_chart(cyber_data: Dict[str, pd.DataFrame]) -> str:
    """
    Generate compliance score chart by framework.

    Shows:
    - Compliance percentage for each framework (SOC2, ISO27001, NIST)
    - Maturity score overlay
    - Target compliance line (e.g., 80%)

    Returns:
        str: path to saved chart
    """
    setup_chart_style()

    if "compliance_status" not in cyber_data:
        return ""

    compliance_df = cyber_data["compliance_status"].copy()

    if "Framework" not in compliance_df.columns or "Compliant" not in compliance_df.columns:
        return ""

    # Calculate compliance percentage by framework
    framework_summary = compliance_df.groupby("Framework").agg({
        "Compliant": "sum",
        "ControlCount": "sum",
        "MaturityScore": "mean"
    })

    framework_summary["CompliancePct"] = (
        framework_summary["Compliant"] / framework_summary["ControlCount"] * 100
    )

    # Sort by compliance percentage
    framework_summary = framework_summary.sort_values("CompliancePct", ascending=False)

    fig, ax = plt.subplots(figsize=(10, 6))

    # Create grouped bar chart
    x_pos = np.arange(len(framework_summary))
    width = 0.35

    # Compliance percentage bars
    bars1 = ax.bar(x_pos - width/2, framework_summary["CompliancePct"],
                   width, label='Compliance %', color='#28a745', edgecolor='white', linewidth=1.5)

    # Maturity score bars
    bars2 = ax.bar(x_pos + width/2, framework_summary["MaturityScore"],
                   width, label='Maturity Score', color='#007bff', edgecolor='white', linewidth=1.5)

    # Add value labels
    for bar in bars1:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.1f}%', ha='center', va='bottom', fontweight='bold', fontsize=10)

    for bar in bars2:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.1f}', ha='center', va='bottom', fontweight='bold', fontsize=10)

    # Add target compliance line (80%)
    ax.axhline(y=80, color='#ffc107', linestyle='--', linewidth=2, alpha=0.7, label='Target (80%)')

    ax.set_xlabel('Compliance Framework', fontweight='bold')
    ax.set_ylabel('Score (%)', fontweight='bold')
    ax.set_title('Compliance Score by Framework', fontweight='bold', fontsize=14)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(framework_summary.index, rotation=15, ha='right')
    ax.legend(loc='lower left', framealpha=0.9)
    ax.grid(True, axis='y', alpha=0.3)
    ax.set_ylim(0, 105)

    return save_chart(fig, "compliance_score")


def generate_incident_funnel_chart(cyber_data: Dict[str, pd.DataFrame]) -> str:
    """
    Generate incident lifecycle funnel chart.

    Shows:
    - Incident progression through stages: Detected → Investigating → Contained → Resolved
    - Funnel shape shows drop-off at each stage
    - Color-coded by stage

    Returns:
        str: path to saved chart
    """
    setup_chart_style()

    if "security_incidents" not in cyber_data:
        return ""

    incident_df = cyber_data["security_incidents"].copy()

    if "Status" not in incident_df.columns:
        return ""

    # Counts by status. These partition the log; they are not stages every incident passes through.
    status = incident_df["Status"].astype(str).str.strip().str.lower()
    resolved = int(status.isin(["resolved", "closed"]).sum())
    funnel_stages = {
        "Detected": len(incident_df),
        "Resolved": resolved,
        "Still open": len(incident_df) - resolved,
    }

    # Handle empty stages
    stages = list(funnel_stages.keys())
    values = list(funnel_stages.values())

    # Ensure descending order (or at least non-increasing)
    # For funnel visualization, we want: Detected >= Investigating >= Contained >= Resolved
    # Adjust if needed based on actual data logic

    fig, ax = plt.subplots(figsize=(10, 6))

    # Funnel colors (gradient from red to green)
    colors = ['#dc3545', '#28a745', '#fd7e14']

    # Draw funnel using horizontal bars centered
    y_positions = np.arange(len(stages))[::-1]  # Reverse for top-down funnel
    max_width = max(values) if values else 1

    for i, (stage, value) in enumerate(zip(stages, values)):
        # Calculate bar width (narrower as we go down the funnel)
        bar_width = value / max_width * 0.8 if max_width > 0 else 0

        # Center the bar
        left = (1 - bar_width) / 2
        right = left + bar_width

        # Draw trapezoid shape (approximate funnel segment)
        ax.barh(y_positions[i], bar_width, left=left, height=0.6,
                color=colors[i], edgecolor='white', linewidth=2, alpha=0.9)

        # Add value labels
        ax.text(0.5, y_positions[i], f'{stage}\n{value} incidents',
                ha='center', va='center', fontweight='bold', fontsize=12, color='white',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='black', alpha=0.3))

        # Share of all incidents in the log
        if i > 0 and values[0] > 0:
            ax.text(0.02, y_positions[i] - 0.35, f'{value / values[0] * 100:.1f}% of detected',
                    ha='left', va='top', fontsize=9, style='italic', color='#6c757d')

    ax.set_xlim(0, 1)
    ax.set_ylim(-0.5, len(stages) - 0.5)
    ax.set_yticks([])
    ax.set_xticks([])
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.set_title('Incidents by Status', fontweight='bold', fontsize=14, pad=20)

    return save_chart(fig, "incident_funnel")


def generate_domain_maturity_chart(cyber_data: Dict[str, pd.DataFrame]) -> str:
    """
    Generate CISSP Domain Maturity bar chart.

    Shows:
    - Average maturity score per CISSP domain
    - Color-coded bars (green=healthy, yellow=at risk, red=failing)
    - Horizontal bars for better label readability

    Returns:
        str: path to saved chart
    """
    setup_chart_style()

    if "security_controls" not in cyber_data or cyber_data["security_controls"].empty:
        return None

    controls_df = cyber_data["security_controls"]

    # Ensure required columns exist
    if "CISPDomain" not in controls_df.columns or "MaturityScore" not in controls_df.columns:
        return None

    # Calculate average maturity per domain
    domain_maturity = controls_df.groupby("CISPDomain")["MaturityScore"].mean().sort_values()

    if domain_maturity.empty:
        return None

    # Create horizontal bar chart
    fig, ax = plt.subplots(figsize=(12, 7))

    domains = domain_maturity.index.tolist()
    scores = domain_maturity.values.tolist()

    # Assign colors based on score thresholds
    colors = []
    for score in scores:
        if score >= 85:
            colors.append('#10b981')  # Green (healthy)
        elif score >= 60:
            colors.append('#ffc107')  # Yellow (at risk)
        else:
            colors.append('#dc2626')  # Red (failing)

    # Plot horizontal bars
    y_pos = np.arange(len(domains))
    bars = ax.barh(y_pos, scores, color=colors, alpha=0.85, edgecolor='white', linewidth=2)

    # Add score labels on bars
    for i, (bar, score) in enumerate(zip(bars, scores)):
        width = bar.get_width()
        ax.text(width + 2, bar.get_y() + bar.get_height()/2,
               f'{score:.1f}%',
               ha='left', va='center', fontsize=11, fontweight='700')

    # Add threshold lines
    ax.axvline(x=85, color='#10b981', linestyle='--', linewidth=1.5, alpha=0.4, label='Mature (≥85%)')
    ax.axvline(x=60, color='#ffc107', linestyle='--', linewidth=1.5, alpha=0.4, label='Developing (60-84%)')

    # Styling
    ax.set_yticks(y_pos)
    ax.set_yticklabels(domains, fontsize=11, fontweight='600')
    ax.set_xlabel('Maturity Score (%)', fontsize=12, fontweight='700')
    ax.set_title('CISSP Domain Maturity Scores', fontsize=15, fontweight='700', pad=20)
    ax.set_xlim(0, 100)
    ax.grid(axis='x', alpha=0.3, linestyle='--')
    ax.legend(loc='lower right', frameon=True, shadow=True, fontsize=10)

    plt.tight_layout()

    return save_chart(fig, "domain_maturity")


def generate_all_cyber_charts(cyber_data: Dict[str, pd.DataFrame],
                               ebitda_waterfall: Dict[str, Any] = None) -> Dict[str, str]:
    """
    Generate all cybersecurity charts and return paths.

    Args:
        cyber_data: Dictionary of DataFrames keyed by data source name
        ebitda_waterfall: EBITDA waterfall data dictionary

    Returns:
        Dict[str, str]: Dictionary mapping chart name to file path
    """
    charts = {}

    print("  📊 Generating cybersecurity visualization charts...")

    # 1. Incident Trend
    try:
        chart_path = generate_incident_trend_chart(cyber_data)
        if chart_path:
            charts["incident_trend"] = chart_path
            print("    ✓ Incident trend chart generated")
    except Exception as e:
        print(f"    ✗ Error generating incident trend chart: {e}")

    # 2. Vulnerability Severity
    try:
        chart_path = generate_vulnerability_severity_chart(cyber_data)
        if chart_path:
            charts["vulnerability_severity"] = chart_path
            print("    ✓ Vulnerability severity chart generated")
    except Exception as e:
        print(f"    ✗ Error generating vulnerability severity chart: {e}")

    # 3. Control Health
    try:
        chart_path = generate_control_health_chart(cyber_data)
        if chart_path:
            charts["control_health"] = chart_path
            print("    ✓ Control health chart generated")
    except Exception as e:
        print(f"    ✗ Error generating control health chart: {e}")

    # 4. Patch Aging Histogram
    try:
        chart_path = generate_patch_aging_histogram(cyber_data)
        if chart_path:
            charts["patch_aging"] = chart_path
            print("    ✓ Patch aging histogram generated")
    except Exception as e:
        print(f"    ✗ Error generating patch aging histogram: {e}")

    # 5. Domain Risk Exposure
    try:
        chart_path = generate_domain_risk_exposure_chart(cyber_data)
        if chart_path:
            charts["domain_risk_exposure"] = chart_path
            print("    ✓ Domain risk exposure chart generated")
    except Exception as e:
        print(f"    ✗ Error generating domain risk exposure chart: {e}")

    # 6. EBITDA Waterfall
    if ebitda_waterfall:
        try:
            chart_path = generate_ebitda_waterfall_chart(cyber_data, ebitda_waterfall)
            if chart_path:
                charts["ebitda_waterfall"] = chart_path
                print("    ✓ EBITDA waterfall chart generated")
        except Exception as e:
            print(f"    ✗ Error generating EBITDA waterfall chart: {e}")

    # 7. MTTR by Severity
    try:
        chart_path = generate_mttr_by_severity_chart(cyber_data)
        if chart_path:
            charts["mttr_by_severity"] = chart_path
            print("    ✓ MTTR by severity chart generated")
    except Exception as e:
        print(f"    ✗ Error generating MTTR by severity chart: {e}")

    # 8. Compliance Score by Framework
    try:
        chart_path = generate_compliance_score_chart(cyber_data)
        if chart_path:
            charts["compliance_score"] = chart_path
            print("    ✓ Compliance score chart generated")
    except Exception as e:
        print(f"    ✗ Error generating compliance score chart: {e}")

    # 9. Incident Funnel (Lifecycle Stages)
    try:
        chart_path = generate_incident_funnel_chart(cyber_data)
        if chart_path:
            charts["incident_funnel"] = chart_path
            print("    ✓ Incident funnel chart generated")
    except Exception as e:
        print(f"    ✗ Error generating incident funnel chart: {e}")

    # 10. Domain Maturity (CISSP)
    try:
        chart_path = generate_domain_maturity_chart(cyber_data)
        if chart_path:
            charts["domain_maturity"] = chart_path
            print("    ✓ Domain maturity chart generated")
    except Exception as e:
        print(f"    ✗ Error generating domain maturity chart: {e}")

    print(f"  ✅ Generated {len(charts)} cyber visualization charts\n")

    return charts


if __name__ == "__main__":
    # Test chart generation with sample data
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent))

    from main_v2 import load_config, build_cyber_risk_program_context

    print("=" * 80)
    print("TESTING CYBER CHART GENERATION")
    print("=" * 80)

    # Load config and build context
    config = load_config()
    context = build_cyber_risk_program_context(config, "sentient_cyber_pmo")

    # Generate all charts
    chart_paths = generate_all_cyber_charts(
        context["cyber_data_frames"],
        context.get("ebitda_waterfall")
    )

    print("\n" + "=" * 80)
    print("GENERATED CHARTS")
    print("=" * 80)

    for chart_name, chart_path in chart_paths.items():
        print(f"  ✓ {chart_name}: {chart_path}")

    print("\n✅ Chart generation test complete!\n")
