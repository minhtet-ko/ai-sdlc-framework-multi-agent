# File-only ChatGPT

A chat with supplied files has no assumed access to your repository and cannot write it unless a separate connected tool actually provides that capability. Supply current files, not just descriptions, and remove secrets as appropriate.

## Checklist

- `SDLC.md`, `PROJECT.md`, `FRAMEWORK.md` and the relevant native instructions if applicable.
- The requested `.sdlc/workflows/<slug>.md` and any shared procedures it references.
- Relevant phase `SDLC.*.md` files and their indexes, affected artifacts and templates.
- Relevant `COMPONENT.md`, task tracker, verification indexes, decisions and decision histories, and implementation logs when needed.
- Any changed source files and test output needed to verify the request.

## Starter prompt

> Follow the supplied SDLC rules and workflow for [request]. First list the files you received and the additional current files or evidence needed. Do not assume missing content. Ask for missing inputs before proposing changes that depend on them. Identify approval gates. Once sufficient context is supplied, produce reviewable proposed edits with paths, supporting evidence, and related index and state updates. Distinguish observations from assumptions and say which checks were actually run. Do not claim repository writes.

When files are missing, stop the dependent work and request exact paths. You may explain what can be assessed from supplied evidence. Present changes as a per-file patch or complete replacement with enough context to apply and review, including any state, index, decision and verification changes. The user applies the edits and supplies new files or test results for further review. Do not report tests as passing without evidence.
