# Shared Procedure: Design Gap

_Included by `execute-task` and `fix`. Read when the including skill directs here._

A design gap is a divergence between **design documents** and what implementation requires. When updating design artifacts as part of this procedure, follow the procedures and instructions in [`.sdlc/workflows/design.md`](../workflows/design.md) — in particular the **Modifying Existing Design Documents** section (downstream effect checks, present changes, wait for confirmation), **Decision Triggers** (record new decisions when design choices are approved), **Current State Tracking** (update `PROJECT.md`), and the cross-skill artifact procedures defined in `SDLC.md`.

**Minor divergence** (field renamed, type made more specific, optional field added): update the relevant `2-design/` file following the `design` modification procedures, continue.

**Significant divergence** (new endpoint/entity, invalid architectural assumption, requirement that cannot be implemented as designed):

1. **Stop** — do not write implementation code.
2. **Surface** the gap: what the design says, what implementation needs, why they differ.
3. **Present options**: update design first, simplify to stay within design, or accept and record deviation as a decision.
4. **Wait for explicit approval** before proceeding.
5. **Act**: update `2-design/` using the `design` workflow and `1-spec/` using the [`elicit` workflow](../workflows/elicit.md) as needed. Apply downstream effect checks, record decisions, reconcile Current State, and then implement.
