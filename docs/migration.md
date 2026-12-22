# Migrating an adopted v1.0.0 project

Use the [original inventory](baseline.md) and the [new ownership manifest](../FRAMEWORK.md) for review. A fresh export is only for new projects. Keep the original project and its Git history intact.

## Prepare a separate candidate

1. Freeze writers, save a clean commit and a private backup including relevant untracked files. Record the phase, progress counts, decisions, indexes, open assessments and test evidence. Work with a separate clean checkout of the project. Exclude secrets and build caches from the rehearsal copy. The tool copies even ignored files present there except the root Git metadata.
2. Use a full Git clone of this framework fork with the original v1 commit available. The tool retrieves baseline files through local Git. Use Python 3.10 or later and Git. The source must be an adopted pangon v1.0.0 project with the maintenance skill removed.
3. From the framework clone, run the commands below with a new destination outside the source. The source is never edited. The destination is a review copy with no Git history.

```sh
git cat-file -e '5299e5c1bdde158669410ad49aec04f83e8091c2^{commit}'
python3 tools/migrate.py ../project-v1 ../project-review
python3 tests/check_framework.py ../project-review
diff -ru -x .git ../project-v1 ../project-review
```

Differences are expected. Review privately. Running the migration on an already migrated candidate reports that no change is needed.

## What moves

| Original | Candidate |
|---|---|
| Project Overview including Current State | `PROJECT.md` |
| Root framework policies | `SDLC.md` |
| Extra root instructions | Marked regions of `CLAUDE.md` and `AGENTS.md` |
| Four phase files and their live indexes | `SDLC.<phase>.md` in the original directories |
| Component `CLAUDE.md` | Component `COMPONENT.md` with two native entry files |
| Framework skills and shared rules | `.sdlc/` with native wrappers in both skill locations |

The tool merges mixed files against the original commit. It updates relative links and explicit paths in active artifacts. It leaves seeded files, logs and decision histories alone. Review their old references manually, especially links to `CLAUDE.deploy.md` in infrastructure notes and workflow names in architecture. The structural checker skips project-owned seeded documents in downstream copies.

If migration stops, check the named path. Resolve conflicting target names, modified original instructions, linked files, nested repositories or missing baseline files in a separate copy. Keep custom rules in marked regions and preserve project-specific skills under names outside the reserved prefixes. A manual migration can apply the table above one row at a time. Do not replace populated indexes with blank templates.

## Verify and roll back

Compare original and candidate project data, including custom instructions, component boundaries, task IDs, verification rows and dates. Run the status and validation workflows in fresh sessions. Review any history-dependent checks again after applying changes to a branch with the project's actual history. Run the project's own tests.

Apply the reviewed changes, including intentional renames and deletions, as one isolated commit on a project migration branch. Never replace the project's Git directory. Before adoption, rollback means discarding only the candidate and reopening the original checkout. After adoption, revert the migration commit on a recovery branch, restore relevant untracked data from the backup and compare the inventory. Preserve any later user work.
