---
name: seo
description: "Use when the user types /seo or asks for SEO or LLM-search (GEO) work on a site: audit, implement approved fixes, benchmark, or measure outcomes. Read-only audit by default."
metadata:
  author: Enzo Vezzaro
  tags: "hstack,layer3"
---

# SEO

One front door for search work. It picks the route, keeps the default read-only, and hands specialist work to the right skill. It works the same in Codex, Claude Code and OpenCode.

Shared rules (bundled in `references/`): [execution contract](references/skill-contract.md), [V5 roles](references/hstack-v5.md), [model routing](references/model-routing.md). Links to other H Stack skills and the specialist skills below are **optional companions**, not installed with this skill. Nothing here installs them for you.

## HStack V5 role

Layer 3 ranks the issues and decides which fixes are worth doing; Layer 4 applies only the fixes the owner agreed to. See [hstack-v5.md](references/hstack-v5.md).

**Model tier:** T0 collects page data, crawl results and measurements; T2 ranks issues and decides the plan. See [model-routing.md](references/model-routing.md).

## Pick the route

| Task | Default action scope | What it does |
| --- | --- | --- |
| `audit <site>` (default) | `inspect`, read-only | Finds and ranks issues. Changes nothing. |
| `implement <site>` | `local`, only after approval | Applies the specific fixes the owner approved. |
| `benchmark <site>` | `inspect` | Runs SEO Skill Bench and Lighthouse before and after. |
| `measure <site>` | `inspect` | Sets the before/after baseline in Search Console and AI citation tests. |

Decision flow:

1. No task named, or the request is vague ("check our SEO") → `audit`.
2. The owner names specific fixes from an audit and says to apply them → `implement`. A general "fix SEO" is not approval; run `audit` first and ask which fixes to apply.
3. The owner asks whether a skill, tool or change finds problems better → `benchmark`.
4. The owner asks whether traffic, indexing or AI citations changed → `measure`.

Resolve `<site>` first: the live URL, the repository that builds it (name it as `<project>`), and the branch or deploy being checked. Do not assume the current directory is the site.

## `audit <site>` (default, read-only)

Delegate the technical portion to [seo-audit](../seo-audit/SKILL.md), then add the LLM-search checks. Do not edit files or settings.

1. Crawl or read the pages in scope: titles, meta descriptions, canonical tags, headings and internal links.
2. Check robots.txt, the sitemap, structured data validity and indexability (noindex, status codes, redirect chains, canonical conflicts).
3. Check which AI crawlers robots.txt allows or blocks (for example GPTBot, ClaudeBot, PerplexityBot, Google-Extended) and whether `/llms.txt` exists and is well-formed.
4. Check Core Web Vitals only when a real measurement is available (Lighthouse run, field data, PageSpeed). Otherwise list it as not measured.
5. Rank every issue by impact × effort.

Strategy and prioritisation follow the approach of Corey Haines' `seo-audit` ([marketingskills](https://github.com/coreyhaines31/marketingskills)) when it is installed; otherwise use the bundled [seo-audit](../seo-audit/SKILL.md) steps.

## `implement <site>` (after explicit approval)

Start only when the owner has approved a named list of fixes. Apply that list and nothing else.

- Technical fixes (schema, meta, canonicals, sitemap, E-E-A-T signals, WebMCP, llms.txt): route to `claude-seo` ([AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo)) when it is installed and reviewed.
- LLM search / GEO work (AI citability, crawler access, brand mentions, structured data for AI answers): route to `geo-seo-claude` ([zubair-trabzada/geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude)) when it is installed and reviewed.
- If a specialist is not installed, do the fix with the tools at hand and say which specialist was substituted.
- Keep any copy or content edit in line with [humanize](../humanize/SKILL.md).
- Re-run the relevant `audit` checks on the changed pages and report the before and after evidence. Committing is `local`; pushing or deploying needs its own approval.

## `benchmark <site>`

1. Run [SEO Skill Bench](https://github.com/aleclindz/seo-skill-bench) and Lighthouse before the change and again after it, on the same pages and settings.
2. Report detection rate, trap avoidance and Lighthouse scores side by side.
3. Treat results as defect-detection evidence only. The published bench is a controlled test: SEOAgent detected 81% of seeded defects with 100% trap avoidance; Agentic SEO Skill detected 71%, only slightly above the no-skill baseline; runs vary by roughly ±8 points. A higher score is not evidence of ranking or citation gains.

## `measure <site>`

Real outcomes come from search and AI-answer data, not from audits or benchmarks.

1. In Google Search Console, record the baseline: indexed pages, organic clicks, impressions and conversions, with the date range.
2. Run a fixed set of AI citation tests: the same prompts in the same assistants, recording which answers cite or link the site. Count only citations you verified.
3. After the change, repeat both on a comparable date range and report the difference. Name seasonality, other launches and short windows as confounders.
4. If Search Console access or the assistants are not available, say so and stop; do not estimate.

## Specialist installation (documented, not run)

These commands are for the owner to run after a dependency and security review. Do not run them as part of this skill.

```sh
# Requires dependency + security review before integration.
npx skills add coreyhaines31/marketingskills --skill seo-audit
npx skills add resciencelab/opc-skills --skill seo-geo
```

The larger `claude-seo` and `geo-seo-claude` suites ship many sub-skills and agents. Review their code, permissions and network calls before installing them.

## Evidence rules

- `llms.txt` is an experimental discovery aid, not a proven ranking factor. Report its presence; do not promise results from it.
- GitHub stars measure a skill's popularity, not its SEO performance.
- Label each finding as observed, agent-reported, not checked or blocked.

## Report

- Route used and action scope.
- Issues ranked by impact × effort, each with page, evidence and proposed fix.
- For `implement`: the approved list, what changed, and the re-check result.
- For `benchmark` / `measure`: the before and after numbers with dates and settings.
- What was not measured (for example Core Web Vitals without a measurement, Search Console without access) and which specialists were missing or substituted.
