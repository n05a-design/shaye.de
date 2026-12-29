# AGENTS.md — SHAYE.DE (vor Übernahme Root und Scope prüfen)

- Read project brief, active architecture ADR, status and acceptance criteria before work. Preserve existing user changes.
- Never modify Listing Desk, Job-Profil, Musik-Scanner or other protected applications, their data, configs, server routes or deployment. Keep scope explicit; never follow symlinks into protected paths.
- Keep legacy source and original assets separate from generated output. No automatic public push, deployment, DNS change, destructive cleanup or license changes. No credentials in logs or source.
- Use semantic HTML, real links and native controls; preserve accessible navigation, natural scrolling and no-JS access to core content. Avoid duplicating markup per viewport.
- Use central typed content and reusable components. Do not invent personal claims or publish assets without clearance.
- Before each change inspect status; after change run relevant checks and inspect diff. Record actual commands/results, blockers and next action. Do not claim tests were run if they were not.
- Respect approved license boundaries. New dependencies need justification and license review. No blanket git add or force push.
