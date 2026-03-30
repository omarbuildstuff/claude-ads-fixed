<p align="center">
  <img src="assets/banner.png" alt="Claude Ads — Paid Advertising Audit Skill for Claude Code" width="100%">
</p>

# Claude Ads — Paid Advertising Audit Skill for Claude Code

Comprehensive paid advertising audit, optimization, and competitive intelligence skill for Claude Code. Covers Google Ads, Meta Ads, YouTube Ads, LinkedIn Ads, TikTok Ads, Microsoft Ads, and Apple Search Ads with 190+ audit checks, industry-specific templates, parallel subagent delegation, and Playwright-based competitor ad scraping.

[![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-blue)](https://claude.ai/claude-code)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-2.1.0-green)](CHANGELOG.md)

## Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Commands](#commands)
- [Features](#features)
- [Architecture](#architecture)
- [How It Analyzes Your Ads](#how-it-analyzes-your-ads)
- [FAQ](#faq)
- [Requirements](#requirements)
- [Uninstall](#uninstall)
- [License](#license)

## Installation

### One-Command Install (macOS/Linux)

```bash
curl -fsSL https://raw.githubusercontent.com/omarbuildstuff/claude-ads-fixed/main/install.sh | bash
```

### One-Command Install (Windows PowerShell)

```powershell
irm https://raw.githubusercontent.com/omarbuildstuff/claude-ads-fixed/main/install.ps1 | iex
```

### Manual Install

```bash
git clone https://github.com/omarbuildstuff/claude-ads-fixed.git
cd claude-ads-fixed
./install.sh          # macOS/Linux
```

```powershell
.\install.ps1         # Windows PowerShell
```

## Quick Start

```bash
# Start Claude Code
claude

# Run a full multi-platform audit
/ads audit

# Deep analysis for a single platform
/ads google
/ads meta
/ads linkedin

# Scrape competitor ads from Meta Ad Library
/ads competitor

# Strategic planning by business type
/ads plan saas
/ads plan ecommerce
/ads plan info-products

# Cross-platform creative audit
/ads creative

# Budget and bidding strategy review
/ads budget
```

## Commands

| Command | Description |
|---------|-------------|
| `/ads audit` | Full multi-platform audit with 6 parallel subagents |
| `/ads google` | Google Ads deep analysis (Search, PMax, Display, YouTube, Demand Gen) |
| `/ads meta` | Meta Ads deep analysis (FB, IG, Advantage+ Shopping) |
| `/ads youtube` | YouTube Ads specific analysis (Skippable, Shorts, Demand Gen) |
| `/ads linkedin` | LinkedIn Ads deep analysis (B2B, Lead Gen, TLA) |
| `/ads tiktok` | TikTok Ads deep analysis (Creative, Shop, Smart+) |
| `/ads microsoft` | Microsoft/Bing Ads deep analysis (Copilot, Import validation) |
| `/ads apple` | Apple Search Ads deep analysis (campaign structure, bids, MMP, TAP) |
| `/ads creative` | Cross-platform creative quality audit and fatigue detection |
| `/ads landing` | Landing page quality assessment for ad campaigns |
| `/ads budget` | Budget allocation and bidding strategy review |
| `/ads plan <type>` | Strategic ad plan with industry-specific templates |
| `/ads competitor` | Competitor ad intelligence — scrapes Meta Ad Library + analyzes messaging |
| `/ads dna <url>` | Extract brand DNA (colors, fonts, voice) from any website |

### `/ads audit`
**Full Multi-Platform Audit**

Spawns 6 parallel subagents to analyze your ad accounts simultaneously:
- **audit-google** — 74 checks across Search, PMax, Display, YouTube, Demand Gen
- **audit-meta** — 46 checks across Pixel/CAPI, Creative, Structure, Audience
- **audit-creative** — 21 cross-platform creative quality checks
- **audit-tracking** — 7 conversion tracking health checks
- **audit-budget** — 24 budget and bidding strategy checks
- **audit-compliance** — 18 compliance and regulatory checks

Generates a unified **Ads Health Score (0-100)** with prioritized action plan.

### `/ads competitor`
**Competitor Ad Intelligence**

Automatically scrapes the Meta Ad Library using a Playwright headless browser — no manual copy-paste needed. Extracts ad copy, status, date ranges, creative variant counts, and messaging themes for any advertiser or keyword.

```
# What it produces:
COMPETITOR-INTELLIGENCE-REPORT.md  — per-competitor messaging analysis, offer comparison, spend estimates
COMPETITIVE-GAPS.md                — platform gaps, messaging opportunities, creative format gaps, priority actions
```

### `/ads plan <business-type>`
**Strategic Ad Planning**

Industry-specific templates with platform mix, campaign architecture, creative strategy, targeting, budget guidelines, and KPI targets. Includes automated competitor research via Meta Ad Library scraping.

**Supported business types:**
- `saas` — Trial/demo focus, Google + LinkedIn primary
- `ecommerce` — Shopping/PMax, ROAS-focused, seasonal
- `local-service` — Google Search + LSA, call tracking, geo radius
- `b2b-enterprise` — LinkedIn ABM, long sales cycle, pipeline metrics
- `info-products` — Meta + YouTube, webinar/VSL funnels
- `mobile-app` — Meta + Google UAC, MMP required, LTV:CPI
- `real-estate` — Special Ad Category (housing), buyer/seller campaigns
- `healthcare` — HIPAA compliance, LegitScript, restricted targeting
- `finance` — Special Ad Category (credit), required disclosures
- `agency` — Multi-client management, reporting framework
- `generic` — Universal template with platform selection questionnaire

## Features

### 190+ Audit Checks
Comprehensive coverage across all platforms with weighted severity scoring:

| Platform | Checks | Key Areas |
|----------|--------|-----------|
| Google Ads | 74 | Search, PMax, Display, YouTube, Demand Gen |
| Meta Ads | 46 | Pixel/CAPI, Creative, Structure, Audience |
| LinkedIn Ads | 25 | B2B targeting, TLA, Lead Gen forms |
| TikTok Ads | 25 | Creative-first, Smart+, TikTok Shop |
| Microsoft Ads | 20 | Google import, Copilot, MSAN |
| Apple Search Ads | 35 | Campaign structure, bids, Creative Sets, MMP, TAP |

### Playwright-Powered Competitor Research

Two built-in Playwright scripts handle web research that WebFetch can't:

**`meta_ad_library.py`** — scrapes Meta Ad Library without login
- Bypasses bot detection and JS rendering that blocks standard HTTP requests
- Searches by advertiser name, keyword, or domain
- Returns structured JSON: ad copy, status (active/inactive), date range, variant count
- Auto-retries with broader search if initial query returns no results

**`fetch_page.py`** — renders any JS-heavy website
- Handles React, Next.js, Vue SPAs that return blank pages via standard fetchers
- Returns structured JSON: full text, H1/H2 headings, CTAs, meta tags, inline CSS, Google Fonts
- Used by `/ads landing` for JS-heavy landing pages and `/ads dna` for SPA brand sites

### Ads Health Score (0-100)
Weighted scoring algorithm with severity multipliers:

| Grade | Score | Action Required |
|-------|-------|-----------------|
| A | 90-100 | Minor optimizations only |
| B | 75-89 | Some improvement opportunities |
| C | 60-74 | Notable issues need attention |
| D | 40-59 | Significant problems present |
| F | <40 | Urgent intervention required |

### Industry Detection
Auto-detects business type from ad account signals (product feeds, conversion events, platform mix, targeting patterns) and loads industry-specific benchmarks and templates.

### Quality Gates
Hard rules enforced during every audit:
- Never recommend Broad Match without Smart Bidding (Google)
- 3x Kill Rule: flag CPA >3x target for immediate pause
- Budget sufficiency: Meta ≥5x CPA/ad set, TikTok ≥50x CPA/ad group
- Learning phase protection: no edits during active learning
- Compliance: auto-check Special Ad Categories (housing/credit/finance)

### Reference Data
12 built-in reference files with 2026-current benchmarks, bidding decision trees, platform specifications, compliance requirements, and conversion tracking implementation guides.

## Architecture

```
~/.claude/skills/ads/               # Main orchestrator + 12 reference files
~/.claude/skills/ads/scripts/       # 5 Python scripts (scraping, screenshots, image gen)
~/.claude/skills/ads-*/             # 17 sub-skills
~/.claude/skills/ads-plan/assets/   # 11 industry templates
~/.claude/agents/                   # 10 agents (6 audit + 4 creative)
```

### Scripts

| Script | Purpose |
|--------|---------|
| `meta_ad_library.py` | Playwright scraper for Meta Ad Library competitor research |
| `fetch_page.py` | Playwright renderer for JS-heavy landing pages and brand sites |
| `capture_screenshot.py` | Desktop/mobile/tablet screenshots of any URL |
| `generate_image.py` | AI image generation for ad creatives (Gemini/OpenAI/Stability) |
| `analyze_landing.py` | Landing page quality analysis |

### How It Works

1. **Orchestrator** (`/ads`) routes commands to specialized sub-skills
2. **Sub-skills** provide deep single-domain analysis with structured output
3. **Agents** run in parallel during full audits for maximum speed
4. **Scripts** handle web scraping and AI generation that LLM tools can't do directly
5. **References** load on-demand (RAG pattern) — only what's needed per analysis
6. **Templates** provide industry-specific strategy frameworks

## How It Analyzes Your Ads

**For audits** — Claude Ads works with data you provide: exports, screenshots, or pasted metrics from your ad platform dashboards. It does not connect to ad platform APIs automatically.

**To get accurate, account-specific audit recommendations:**
1. Export your account data (last 30 days recommended)
2. Run the relevant command: `/ads google`, `/ads audit`, etc.
3. Claude will ask for your industry and budget context first
4. Paste or share your data when prompted

**For competitor research** — `/ads competitor` works automatically. It uses Playwright to scrape the public Meta Ad Library and competitor landing pages directly. No data export or manual copy-paste needed.

### Live Data Integration (Optional)

For direct API access without manual exports, install the [Google Ads MCP](https://github.com/googleads/google-ads-mcp) alongside Claude Ads. This MCP server connects Claude directly to your Google Ads account via the API.

## FAQ

**Can Claude Ads log into my ad manager automatically?**
No — audits analyze data you provide. However, `/ads competitor` scrapes the public Meta Ad Library automatically using a headless browser. No login required.

**Does it use real account data or generic benchmarks?**
Benchmarks are based on industry research (WordStream, Triple Whale, etc.) covering 16,000+ campaigns. They're averages — always provide your industry and monthly spend when running audits for the most relevant comparisons.

**Is ad posting or campaign creation still manual?**
Yes. Claude Ads is an audit and strategy tool. It finds issues, recommends fixes, and builds campaign plans — but creating, editing, or posting ads remains manual in your ad platform.

**Why do some recommendations seem off for my account size?**
Benchmarks differ significantly between a $500/month account and a $50k/month account. Always give Claude your budget upfront: *"I spend $2k/month on Google Ads for a local plumbing business"* gives much better results than running `/ads google` without context.

**Does it support [platform] ads?**
Currently supported: Google, Meta (Facebook/Instagram), YouTube, LinkedIn, TikTok, Microsoft/Bing, and Apple Search Ads. Pinterest and other platforms are on the roadmap.

**Why does Meta Ad Library scraping work without login?**
Meta's Ad Library is publicly accessible — it just requires JavaScript rendering to display results, which standard HTTP requests can't do. The Playwright script runs a real headless Chromium browser that renders the page normally.

## Requirements

- Claude Code CLI
- Python 3.10+
- Playwright (installed automatically by install script)
- Chromium (installed automatically via `playwright install chromium`)

The install script handles all Python dependencies automatically.

## Uninstall

### macOS/Linux

```bash
curl -fsSL https://raw.githubusercontent.com/omarbuildstuff/claude-ads-fixed/main/uninstall.sh | bash
```

### Windows PowerShell

```powershell
irm https://raw.githubusercontent.com/omarbuildstuff/claude-ads-fixed/main/uninstall.ps1 | iex
```

## License

MIT License — see [LICENSE](LICENSE) for details.

---

Built on [claude-ads](https://github.com/AgriciDaniel/claude-ads) by [@AgriciDaniel](https://github.com/AgriciDaniel) · Extended with Playwright scraping by [@omarbuildstuff](https://github.com/omarbuildstuff)
