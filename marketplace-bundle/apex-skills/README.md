# Apex Skills

Apex Skills brings 75 workflows into one Claude plugin. Use them to edit writing,
research search demand, run a local service business, plan an app, sell through a
marketplace, or work through appliance inspection and repair. Ask Claude for the
task as you normally would, or choose the relevant skill by name.

## Install

In Claude, open **Customize > Plugins**, add the Apex Skills Free marketplace
from https://github.com/cimbolicproductions/apex-skills-free, then choose **Apex Skills**.

In Claude Code, run:

```text
/plugin marketplace add cimbolicproductions/apex-skills-free
/plugin install apex-skills@apex-skills-free
```

To try a local ZIP for just one session, use `claude --plugin-dir ./apex-skills.zip`.
For example, ask for `/apex-skills:anti-slop` and paste a short draft.

## What the plugin reads and runs

Claude loads the skill instructions and their bundled reference files when a task
matches. A workflow may instruct Claude to read the files, pages, or data you
provide and to use tools you grant it for that task. The plugin includes no MCP
servers, hooks, agents, commands, startup programs, or background services.
The following optional scripts run only when a workflow calls for them:

- `skills/aeo-and-geo/scripts/audit.py`
  Reads a local HTML file or fetches the page URL you supply. It reports checks for extractable answers and page structure.
- `skills/context-vault-architect/scripts/bootstrap_context_vault.py`
  Creates starter folders and missing templates in the vault location you supply.
- `_shared/scripts/bootstrap_context_vault.py`
  The context vault pack's shared copy of the same bootstrap script.

## Licensing

The files retain their original terms. [LICENSE](LICENSE) carries MIT, and
[LICENSE-APEX.md](LICENSE-APEX.md) carries the Apex Personal and Commercial Use
License 1.0. The following list gives the applicable license by skill.

### MIT (62 skills)

- `aeo-and-geo`
- `ai-handoff-brief-builder`
- `anti-slop`
- `appliance-age-recall-checker`
- `appliance-inspection-guide`
- `appliance-repair-triage`
- `blocker-snag-triage`
- `brand-voice-engine`
- `competitor-pain-intelligence`
- `content-repurposing-engine`
- `context-hygiene`
- `context-vault-architect`
- `cost-optimizer`
- `fail-loud`
- `first-principles-thinking`
- `guided-brain-dump-capture`
- `hook-setup`
- `local-b2b-property-manager-outreach`
- `local-crm-automation`
- `local-gbp-optimizer`
- `local-good-better-best-pricing`
- `local-lead-followup-sequence`
- `local-missed-call-textback`
- `local-negative-review-response`
- `local-quote-followup`
- `local-retention-referral`
- `local-review-generation`
- `marketplace-listing-optimizer`
- `marketplace-negotiation-scripts`
- `marketplace-photo-coach`
- `marketplace-pricing-comps`
- `marketplace-scam-safety`
- `mcp-server-builder`
- `mcp-setup`
- `perfect-tweet-socratic`
- `personal-operating-system-map`
- `pr-review`
- `project-context-captain`
- `prove-its-done`
- `reducer-lens`
- `saas-activation-analytics`
- `saas-aso`
- `saas-customer-interviews`
- `saas-founder-notes`
- `saas-landing-page`
- `saas-launch-playbook`
- `saas-mvp-stack`
- `saas-onboarding-flow`
- `saas-pmf-engine`
- `saas-pricing-strategy`
- `saas-stripe-setup`
- `saas-validate-before-build`
- `seo-bing-places`
- `seo-keyword-research`
- `seo-longtail-keywords`
- `seo-search-console`
- `session-handoff`
- `skill-creator`
- `the-craft-lens`
- `vault-ingestion-router`
- `weekly-context-review`
- `worktree-parallel-setup`

### Apex Personal and Commercial Use License 1.0 (13 skills)

- `asset-generator`
- `browser-automation`
- `copywriting-mastery`
- `ecommerce-listing`
- `local-audit`
- `podcast-wisdom`
- `product-naming`
- `project-closeout`
- `seo-keyword-fix`
- `upwork-hunter`
- `web-design-foundations`
- `website-landlord`
- `yt-content-engine`
