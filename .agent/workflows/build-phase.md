# Workflow: Build a Phase

Use this for each phase in `docs/08-TASKS.md`.

1. **Plan** — Re-read `AGENTS.md`, the phase in `08-TASKS.md`, and the specs it references. List the slices.
2. **Implement slice by slice** — model → migration → admin → service → view → template → test.
3. **Verify**
   - `ruff check . && black --check .`
   - `pytest -q`
   - `python manage.py check --deploy` (with prod settings)
   - Run the dev server, open the pages in a mobile viewport (390×844) and desktop (1440×900).
   - Run Lighthouse (mobile) on the pages touched; fix anything below 95.
4. **Admin check** — For every piece of content the phase introduced, edit it in `/admin/` and confirm the public page updates.
5. **Document** — Tick the checklist in `docs/08-TASKS.md`; record any deviation in `docs/DECISIONS.md`.
6. **Commit** — Conventional Commit message summarizing the phase.
7. **Report** — Short summary: what was built, what to check manually, what's next.
