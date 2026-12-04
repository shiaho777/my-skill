# 项目 AGENTS.md 的编写指南

本文是技能参考，不是目标仓库的执行指令。只有在用户授权范围内才修改项目的 agent 文档；既有仓库约定可决定必要事实的同步方式，但不提供额外授权。权限、安全或交付规则的变更须获得对应授权，不得借事实同步扩大权限或默认安装整套流程。

## 1. 先检查真实仓库

读取现有 agent 指令、贡献指南、包脚本/构建入口、CI、目录和一条实际变更路径。核实命令、工作目录、前置条件、默认/目标分支、生成物和平台限制。没验证的命令不要写成确定可用。

保留既有约定和用户工作，不为了套本技能而移动文档、重命名分支或替换框架。多种 agent 文件可引用共同真源，但先确认工具发现机制和平台支持，不强制 symlink。

## 2. 只留下会影响执行的内容

优先写模型不能从局部代码可靠推断的事实：
- 哪个入口是权威实现，哪些文件是生成物。
- 领域/UI/平台适配/协议的依赖边界及检查方法。
- 如何运行、测试、打包，哪些测试需要设备或外部凭据。
- 改 schema、工具、provider、设置项或持久化格式时需要一起变更的链路。
- 会导致数据损坏、权限扩大或跨工作区污染的真实陷阱。
- 实际的交付停止点、目标分支与安全约束。

用具体命令、路径和可判定行为，不写“高质量”“注意性能”之类无法执行的话。不要复制技术百科、项目愿景、整份设计规范或未经核验的其他仓库命令。

小项目保持短文件；规则增多时做路由并按模块就近放置。规则应在当前上下文可执行，细节链接到同仓权威位置；不要让贡献者依赖维护者机器上的私人路径。

## 3. 以工程约束而非口号约束 agent

为稳定边界配已有工具或最小检查，例如依赖方向、生成物一致性、迁移 fixture、权限拒绝、跨任务状态隔离。针对高频错误，或明确的高损失风险与关键不变量增加必要 gate；不为每条风格偏好搭平台。

规则写清适用范围。例如“远程内容不能调用任意宿主 API”，比“前端永不访问后端”准确；“修改发布格式时运行迁移测试”，比“所有任务跑全部真机矩阵”有效。

## 4. 交付规则按仓库实例化

Git 安全与交付流程分开：前者规定何时允许改共享状态，后者规定获得授权后如何完成。

- 不因使用本技能自动 commit、push、开 Issue/PR、merge、tag 或 release。按用户授权终点执行；不把“优化代码”当发布授权。
- 提交前核对工作区、暂存区和范围；只暂存明确路径，保留无关改动。禁止未获授权的破坏性 Git 操作和绕过检查。
- 使用仓库实际默认/目标分支，不硬编码 `main`。复用关联 Issue；是否必须 Issue 先行由项目政策决定，不为小改动自动制造公开事项。
- 修复确实完整且符合 GitHub 关闭条件时才用关闭关键字。PR 已打开不等于已合并；CI 成功不等于可以提前关闭问题。
- 从仓库配置和当前 PR 核实 required checks 的实际检查上下文，包括 job 显示名和矩阵展开；内部 YAML job id 不一定等于保护规则名称。
- 合并还取决于审批、权限和合并队列，不只看绿勾。未授权或没有权限时交接，不自行改变保护规则。
- 只在流程或用户需要时发布状态评论，不为了“留痕”额外通知维护者。

执行提交/PR/CI 交付时可使用可用的 `issue-pr-ci-delivery` 技能；这里记录项目特有部分，不复制另一套通用交付规则。

## 5. 最小骨架

以下是待实例化结构，不可原样写进项目；替换示意项并删去不适用段落。

```markdown
# Agent instructions

## Scope and architecture
- Describe the actual entry points, module boundaries, and generated files.

## Commands
- Record verified install, development, targeted test, and build commands with their working directories.
- State which checks require devices, services, or credentials.

## Change recipes
- Trace high-risk changes through their real schema, runtime, persistence, UI, and test boundaries.

## Invariants
- Record project-specific data, authorization, compatibility, and dependency rules with their checks.

## Delivery
- Preserve unrelated work and stop at the user's authorized delivery stage.
- Follow this repository's actual branch, review, issue-linking, and required-check policy.

## Verification
- Report executed checks separately from untested assumptions.
- Exercise changed UI in the target runtime; verify package and migration changes on real artifacts.
```

新建面向全球贡献者的项目产出默认英文；已有项目语言与用户明确要求优先。这套技能的中文说明不是项目产出语言依据。

## 6. 保持文档与实现一起演进

改变命令、入口、持久化、协议或平台范围时，在用户授权范围内同步对应事实与规则；涉及权限、安全或交付规则的行为变更时先确认授权。修复 agent 反复犯的错时，在同样的授权范围内补短规则与验证，删去已被工具保证或不再成立的要求。不要让 AGENTS.md 成为事故历史和口号的堆积。

完成后检查命令能否执行、路径和相对链接是否存在、规则是否矛盾、是否泄露凭据/私有路径、是否把未知写成保证。无法验证的条件明确说明，不把参考模板当已安装流程。
