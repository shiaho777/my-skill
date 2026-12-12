# My Skill

这四个 Skill 帮你把开发任务交给编程助手，从确定首版范围、检查 PR，到提交暂存改动、同步 fork。

[![最近提交](https://img.shields.io/github/last-commit/shiaho777/my-skill)](https://github.com/shiaho777/my-skill/commits/main/)

[English](README.md) · 简体中文 · [使用示例](#使用示例) · [手动安装](#安装单个-skill)

[![只读 Git 示例。本地 main 落后 origin/main 两个提交，可以快进。](docs/upstream-sync.zh-CN.png)](#快速上手)

- **规划首版**，列出最需要先验证的功能。
- **检查 PR**，找出未解决的评审意见和失败的检查。
- **控制 Git 操作范围**，明确告诉助手做到哪一步就停。

## 快速上手

在当前分支已设置跟踪分支的 Git 仓库中，用 Node.js 自带的 `npx` 给支持 Agent Skills 的编程助手安装一个 Skill。

```sh
npx skills add shiaho777/my-skill --skill upstream-sync
```

在仓库里新开一个助手会话，试着问：

> 用 upstream-sync 只读比较当前分支和本地保存的上游跟踪引用。分别领先和落后几个提交？能快进吗？不要 fetch、合并或推送。

助手应根据上次拉取的记录给出两个数字和建议。图中本地分支没有独有提交，落后两个提交，可以快进。

## 为什么用这些 Skill？

一句「同步我的 fork」没说明要同步哪条分支，也没说是否要推送。upstream-sync 会先核对目标分支，再单独确认推送权限。

## 使用示例

每个 Skill 都用中文编写。你可以直接读它的说明，也可以只安装需要的那一个。

| Skill | 适用场景 | 可以这样问 |
|---|---|---|
| [issue-pr-ci-delivery](skills/issue-pr-ci-delivery/SKILL.md) | 在 GitHub 上提交、推送或跟进 PR，做到你要求的阶段。 | 「只提交目前暂存的改动，提交留在本地。」 |
| [product](skills/product/SKILL.md) | 验证开源产品选题，或深化已有产品：产品判断、现代 UI、工程契约、文档与发布准备。 | 「帮我判断这个开源应用想法值不值得做，首版需要做到什么程度？」 |
| [repo-maintenance](skills/repo-maintenance/SKILL.md) | 找值得做的开源贡献，复现并修复，提交上游 PR，并跟进评审与 CI。 | 「帮我检查这个 PR 能不能发，列出还有哪些地方卡着。」 |
| [upstream-sync](skills/upstream-sync/SKILL.md) | 把 Git 仓库或 fork 的指定分支和上游对齐。 | 「把 fork 的默认分支同步到上游，保留我现在的功能分支。」 |

## 安装单个 Skill

先克隆仓库，再复制整个 Skill 目录。这样引用的资料和脚本也会一起安装。以 `repo-maintenance` 为例：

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

安装其他 Skill 时，把命令里两处 `repo-maintenance` 都换成对应名称。如果你的工具用别的用户 Skill 目录，改一下目标路径即可。[Agent Skills 格式](https://agentskills.io/specification)

## 维护

每个 Skill 在 [`skills/`](skills/) 下有单独目录。维护时把 `SKILL.md` 引用的资料和脚本放在同一目录树里。更新本地副本前，先看看仓库里的改动，尤其是你在本地做过修改时。

遇到说明看不懂或步骤失效，欢迎提 Issue。写上 Skill 名称、你想完成的任务，以及实际发生了什么。
