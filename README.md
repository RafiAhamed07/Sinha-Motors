# Sinha Motors — Website Project Docs

Documentation pack for building the **Sinha Motors** car showroom website with **Antigravity**.

## How to use this pack with Antigravity
1. Create a new project folder and copy **everything in this pack** into it (keep the folder structure).
2. Put the assets in `assets/`: `logo.png` (included) and `hero1`, `hero2`, `hero3` … `heroN` images.
3. Open the folder in Antigravity and give the agent this first prompt:

> Read `AGENTS.md` fully, then `docs/08-TASKS.md`. Build the project phase by phase, starting with Phase 0.
> Follow `.agent/rules/project-rules.md` and `.agent/workflows/build-phase.md`. After each phase, summarize what you built, tick the checklist, and continue to the next phase. Don't ask questions unless something is irreversible; log decisions in `docs/DECISIONS.md`.

   Tip: for best results run **one phase per agent session** (e.g. "Do Phase 1 only"), review, then continue.

## Stack in one line
Python 3.12 · Django 5 (server-rendered) · PostgreSQL · django-unfold admin · HTMX + Alpine + Embla + Lenis · Tailwind · Redis · Docker · Cloudflare.

## Files
```
AGENTS.md                    master brief (read first)
.agent/rules/…               always-on coding rules
.agent/workflows/…           per-phase workflow
docs/01-PRODUCT-SPEC.md      pages & features
docs/02-ARCHITECTURE.md      stack & structure
docs/03-DESIGN-SYSTEM.md     colors, fonts, components, motion
docs/04-DATA-MODEL.md        models
docs/05-ADMIN-DASHBOARD.md   admin spec
docs/06-SEO.md               SEO spec
docs/07-PERFORMANCE.md       speed budgets
docs/08-TASKS.md             phased checklist
docs/09-DEPLOYMENT.md        hosting & ops
docs/10-ASSETS-AND-CONTENT.md  assets & seed content
docs/DECISIONS.md            decision log
assets/logo.png              provided logo
```

## Things you still need to provide (not in the brief)
Showroom address, email, opening hours, Google Maps location, domain name, real car stock/photos, real stats and testimonials. They're admin-editable, so they can be added after the build.
