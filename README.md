# My Skill

Four skills for coding agents to scope a first release, review a PR, commit staged changes, and sync a fork.

[![Last commit](https://img.shields.io/github/last-commit/shiaho777/my-skill)](https://github.com/shiaho777/my-skill/commits/main/)

English · [简体中文](README.zh-CN.md) · [Examples](#examples) · [Manual install](#install-one-skill)

[![Read-only Git example. Local main is two commits behind origin/main and can fast-forward.](docs/upstream-sync.png)](#quick-start)

- **Plan a release** with a shortlist of features to test first.
- **Review a PR** for unresolved feedback and failing checks.
- **Control Git changes** by specifying where your agent should stop.

## Quick start

In a Git repository with a tracking branch, use Node.js and `npx` to install one skill for a compatible coding agent.

```sh
npx skills add shiaho777/my-skill --skill upstream-sync
```

Open a new agent session in the repo and ask:

> Use upstream-sync to compare my branch with its local tracking ref. How far ahead or behind am I? Can I fast-forward? Don't fetch, merge, or push.

Expect two commit counts and a recommendation based on the last fetch. In the example above, the local branch has no unique commits and can fast-forward by two.

## Why use these skills?

A request like “sync my fork” leaves the target branch and permission to push unclear. The upstream-sync skill checks which branch you mean and treats pushing as a separate decision.

## Examples

Read the instructions directly or install just the skills you need. The skill files are written in Chinese.

| Skill | What it helps with | Example prompt |
|---|---|---|
| [issue-pr-ci-delivery](skills/issue-pr-ci-delivery/SKILL.md) | Commit, push, or follow a GitHub PR to the requested point. | “Commit just the staged changes. Keep the commit local.” |
| [product](skills/product/SKILL.md) | Evaluate an open-source idea or deepen an existing product: product judgment, modern UI, engineering contracts, docs, and release readiness. | “Help me evaluate this open-source app idea and figure out what the first release needs.” |
| [repo-maintenance](skills/repo-maintenance/SKILL.md) | Find work worth contributing, reproduce and fix it, submit an upstream PR, and follow it through review and CI. | “Check whether my PR is ready to send and tell me what still blocks it.” |
| [upstream-sync](skills/upstream-sync/SKILL.md) | Sync the intended branch of a Git repository or fork with upstream. | “Sync the fork’s default branch with upstream. Keep my feature work where it is.” |

## Install one skill

Clone the repository, then copy the whole skill folder so its references and scripts stay with it. For example:

```sh
git clone https://github.com/shiaho777/my-skill.git
cd my-skill
my_skill_target="$HOME/.agents/skills/repo-maintenance"
if [ -e "$my_skill_target" ] || [ -L "$my_skill_target" ]; then
  printf 'Skill already exists at %s\n' "$my_skill_target"
else
  mkdir -p "$HOME/.agents/skills" && cp -R skills/repo-maintenance "$my_skill_target"
fi
```

Replace `repo-maintenance` in both places to install a different skill. If your agent uses a different user skills directory, change the destination. [Agent Skills format](https://agentskills.io/specification)

## Maintenance

Each skill lives in its own folder under [`skills/`](skills/). Keep any linked references or helper scripts alongside `SKILL.md`. To update an installed copy, review the changes in the repository first, especially if you have local edits.

If an instruction is unclear or a step no longer works, open an issue with the skill name, the task you tried, and what happened.
