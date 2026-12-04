# 怎样选一个值得贡献的仓库

用户指定项目时，检查它当前是否接受这类改动、目标能不能验证。需要自行寻找时，先看用户有过合并记录、熟悉产品或能拿到测试环境的项目，再搜符合用户领域和平台要求的候选。优先找实际有人使用、能独立验证的工作。

## 1. 门槛

| 判断的问题 | 看什么 |
|---|---|
| 项目活着吗 | 近期人类提交、发布、维护者对 Issue 和 PR 的实际回复。机器人批量更新或无关的最近 push 只算背景。 |
| 维护者会审什么 | 读最近和候选问题相近的社区 PR。看是否获得实质回复、什么改动被接受、拒绝是因范围不符还是项目没有维护人力。 |
| 有事可做吗 | 找一个具体问题，核对当前版本、复现资料、现有 PR 或认领，以及维护者有没有同意这个方向。尽量指出下一步应跑的验证。 |
| 能持续吗 | 核对许可、支持平台、外部凭据或服务、构建依赖和维护活跃度。推测不能替代实际验证。 |

自行挑选时的默认硬门槛（可按用户目标调整，调整要说明理由）：未归档、非 fork、非模板、开启 issue、有 SPDX 许可；7 天内有 push 且 30 天内至少 2 次人类提交；README 呈现真实产品并给出构建或测试方式；本机能跑那个构建或测试；至少有一个维护者可能合并修复的社区 issue。写明「只接受插件」「不接受外部功能 PR」或对贡献者有敌意条款的项目跳过。

只做 App（移动、桌面、Web、人们实际运行的 CLI）或 AI 产品（agent 运行时、模型应用、推理应用、被其他软件依赖的库）。名单、教程、书籍、路线图、面试笔记、提示词或规则包、starter、boilerplate、薄封装 API 的仓库直接排除；名称或描述含 `awesome`、`教程`、`tutorial`、`interview`、`面试`、`roadmap`、`boilerplate`、`starter`、`笔记`、`curated`、`prompt list`、`cheat sheet`、`学习笔记` 的先在本地丢掉，不必逐个查 API。

## 2. 用同一观察窗口量化

比较提交机会时给候选用同一观察窗口，例如近 90 天。以已经结束的外部人类 PR 为样本，包含已合并和未合并就关闭的 PR。报告样本数、已合并数，以及已合并样本从打开到合并的中位时间。记录实际窗口与分页截断。排除明确属于机器账号及项目团队的 PR，身份无法确认时单独标明。样本少时给具体例子和定性判断。星标可用于发现项目，不能证明会审查。

两个容易算错的地方：不翻到很久以前的历史去抬高通过率，机器人自动合并会污染比率；`author_association` 为 null 时不能当成外部贡献者，先抽样用 `gh pr view` 确认身份。已合并样本少于 3 条时不要用中位耗时下判断。

```bash
# 元数据：搜索结果的计数会过期，topics/license/fork/template 只有这里有
gh api "repos/OWNER/REPO" --jq '{stars: .stargazers_count, has_issues: .has_issues, archived: .archived, fork: .fork, is_template: .is_template, license: .license.spdx_id, default_branch: .default_branch, pushed_at: .pushed_at}'

# 近期关闭 PR 的社区人类合并率与中位合并耗时（只看第一页）
gh api "repos/OWNER/REPO/pulls?state=closed&per_page=100" --jq '
  if any(.[]; .author_association == null) then {error: "no author_association"}
  else
    [.[] | {merged: (.merged_at != null), assoc: .author_association,
            bot: ((.user.type == "Bot") or (.user.login | endswith("[bot]"))),
            days: (if .merged_at then (((.merged_at | fromdateiso8601) - (.created_at | fromdateiso8601)) / 86400 | floor) else null end)}]
    | map(select((.assoc | IN("NONE","FIRST_TIMER","FIRST_TIME_CONTRIBUTOR","CONTRIBUTOR")) and (.bot | not)))
    | {external: length, merged: (map(select(.merged)) | length),
       median_days: ([.[] | select(.days != null) | .days] | if length == 0 then null else (sort | .[(length / 2) | floor]) end)}
    | . + {pass_rate: (if .external > 0 then ((.merged * 100 / .external) | floor) else null end)}
  end'

# 活着 = 人类提交，不是 push 时间戳
SINCE_30D=$(date -u -v-30d +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date -u -d '30 days ago' +%Y-%m-%dT%H:%M:%SZ)
gh api "repos/OWNER/REPO/commits?since=$SINCE_30D&per_page=100" --jq '
  [.[] | select(.author != null and .author.type != "Bot" and (.author.login | endswith("[bot]") | not))] | length'

# 可做的事：社区未认领、非 PR 的 issue（第一页 100 条内）
gh api "repos/OWNER/REPO/issues?state=open&per_page=100" --jq '
  [.[] | select((.pull_request == null) and (.assignee == null) and ((.author_association // "NONE") | IN("NONE","FIRST_TIMER","FIRST_TIME_CONTRIBUTOR","CONTRIBUTOR")))] | length'
```

## 3. 交付候选

给用户能做决定的表，每行：项目链接、活跃与审查证据（样本数、已合并数、中位耗时）、可做的一项具体工作、验证条件、主要代价。推荐最合适的一项并说明理由。不通过门槛的近邻候选单独列出失败的那一项，不要用失败项凑数。

例如两个仓库里，一个近期只有机器人更新、近几次同类社区改动无人回应；另一个更新不频繁，但维护者刚复现了一个尚无 PR 的导入问题。这时更值得深查后者。若这个问题需要本机没有的硬件，说明缺哪项验证，继续找同仓库能验证的任务。

候选不够时最多加宽三轮：换一组检索方向 → 放宽星标区间 → 放宽最近 push 与合并耗时。产品真实性、人类提交、许可和合并率下限不放松。

多会话确实在并行搜同一批项目时，用 `scripts/claim-repo.sh seen OWNER/REPO` 避免重复核对：exit 0 表示本进程负责核对，exit 1 表示别的进程已接手。seen 记录会保留到手动删除。

用户已允许直接挑选并开展贡献时，可以按授权推进。
