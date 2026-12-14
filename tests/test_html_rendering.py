"""The Markdown-to-HTML converters that build the report pages."""

from html.parser import HTMLParser

import pytest

REPORT = """# Weekly Program Status

{h} 1. AT-A-GLANCE DASHBOARD

| Area | Status | Key Metric |
|---|---|---|
| **Platform** | 🟢 On Track | 10K users |

> **Overall:** steady.

---

{h} 2. EXECUTIVE HIGHLIGHTS

- **SSO** ships Nov 1
- Uses `feature flags`

{h} 3. TOP RISKS & MITIGATIONS

| Risk | Owner |
|---|---|
| Rate limits <peak> | Backend |

{h} 4. KEY WINS

- Load test passed

{h} 5. STAKEHOLDER PULSE

| Function | Sentiment |
|---|---|
| Sales | 🔥 Urgent |

{h} 6. NEXT WEEK / EXECUTIVE ACTIONS

**Top 3 Priorities:**

1. Deploy replicas
2. Launch SSO

**Decisions Needed:**

- Approve spend

{h} 7. METRICS SNAPSHOT

| Metric | Current |
|---|---|
| Uptime | 99.97% |
"""

SECTION_TITLES = [
    "1. AT-A-GLANCE DASHBOARD", "2. EXECUTIVE HIGHLIGHTS", "3. TOP RISKS &amp; MITIGATIONS",
    "4. KEY WINS", "5. STAKEHOLDER PULSE", "6. NEXT WEEK / EXECUTIVE ACTIONS", "7. METRICS SNAPSHOT",
]


class TagBalance(HTMLParser):
    """Collects mis-nested or unclosed tags."""

    def __init__(self):
        super().__init__()
        self.open_tags = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag not in ("br", "hr", "img"):
            self.open_tags.append(tag)

    def handle_endtag(self, tag):
        if self.open_tags and self.open_tags[-1] == tag:
            self.open_tags.pop()
        else:
            self.errors.append(tag)


def problems(html):
    checker = TagBalance()
    checker.feed(html)
    return checker.errors + checker.open_tags


@pytest.fixture(params=["##", "###"], ids=["two-hash headings", "three-hash headings"])
def page(request, main_v2):
    """The same report with each heading level a model might use."""
    return main_v2.markdown_to_html_sections(REPORT.format(h=request.param))


def test_every_section_title_is_rendered(page):
    for title in SECTION_TITLES:
        assert f"<h3>{title}</h3>" in page


def test_tags_are_balanced(page):
    assert problems(page) == []


def test_inline_markdown_is_converted_not_printed(page):
    assert "**" not in page
    assert "<strong>Platform</strong>" in page
    assert "<strong>SSO</strong>" in page
    assert "<code>feature flags</code>" in page


def test_horizontal_rules_are_not_printed_as_text(page):
    assert "---" not in page


def test_the_line_after_a_list_is_kept(page):
    assert '<div class="sub">Top 3 Priorities:</div>' in page
    assert '<div class="sub">Decisions Needed:</div>' in page


def test_lists_close_with_their_own_tag(page):
    assert page.count("<ol") == page.count("</ol>") == 1
    assert page.count("<ul") == page.count("</ul>")


def test_model_text_is_escaped(page):
    assert "<peak>" not in page
    assert "&lt;peak&gt;" in page


def test_status_cells_get_a_badge(page):
    assert '<span class="badge ok">🟢 On Track</span>' in page


def test_basic_converter_is_balanced_and_converts_bold(main_v2):
    html = main_v2.markdown_to_html_basic(REPORT.format(h="##"))
    assert problems(html) == []
    assert "<strong>Platform</strong>" in html
