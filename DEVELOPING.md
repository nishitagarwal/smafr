# Developing with Claude Code on the Web

Tips for getting the most out of the remote (cloud container) setup.

## 1. Start sessions from the web/app, not the CLI
Pick a source (repo + base branch). Each session gets its own ephemeral
container with a fresh clone. Sessions are isolated, so you can run several
in parallel on different branches without stepping on each other.

## 2. Use a SessionStart hook to pre-warm the container
The container starts empty (no deps installed). Configure a SessionStart hook
to run install/build/test setup so Claude can run linters and tests
immediately instead of waiting for setup on the first request.
The `session-start-hook` skill can scaffold this.

## 3. Commit + push early and often
The container is reclaimed on idle/session end. Anything uncommitted is gone.
Treat the remote branch as the source of truth, not the working tree.

## 4. Configure the network policy intentionally
Outbound network is governed by the policy chosen at environment creation.
If the build needs npm/pip/private registries/etc., make sure the policy
allows them — otherwise installs will silently fail.

## 5. Use PR subscriptions instead of polling
Once a PR is open, ask Claude to `subscribe_pr_activity` and it will wake on
CI failures, review comments, etc., and respond automatically. Much better
than asking it to "check on the PR".

## 6. Use `/ultrareview` before merging
Multi-agent cloud review of the branch. The user triggers it (Claude can't);
good last-mile check.

## 7. Parallelize with multiple sessions
Independent tasks → independent sessions. Each one has its own container
and branch. The web UI lets you switch between them.

## 8. Keep `CLAUDE.md` in the repo
Project-level instructions, conventions, common commands. Claude reads it on
every session start, so it's the durable way to provide context without
retyping. Run `/init` to scaffold one.

## Reference
- Docs: https://code.claude.com/docs/en/claude-code-on-the-web
