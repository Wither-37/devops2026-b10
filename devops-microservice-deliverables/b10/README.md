# B10 微服务实验记录

2026 年 12 月 16 日，[GitHub Actions 第 5 次运行](https://github.com/Wither-37/devops2026-e7-b10/actions/runs/49762486412) 在 Ubuntu 24.04 上验证了提交 `eda0067bf431d6109e91f6c19fdcfee2722fee94`。三项作业都成功。见 [GitHub API 作业记录摘录](evidence/49762486412/github-jobs.json)，保留作业名、提交、结论、分步时间和原始链接。归档根目录为 [evidence/49762486412](evidence/49762486412/)，时间按 UTC 记录。课程包 11 月 19 日的预置结果未计入本组验证。

## 1　部署

| 服务 | 镜像或标识 | 端口与核对方式 |
| --- | --- | --- |
| 课程 API / Worker | python:3.13-slim | 宿主 18080 访问 API。sample/compose-final.txt 显示两个服务均为 healthy |
| 业务 API / 四角色 | course-e11e12:241250085，ID 026d0a696856 | API 在 18085，角色在 18081–18084，分别提供 /health 和 /metrics |
| Prometheus | prom/prometheus:v3.5.1 | 业务端口 19091，每 4 秒采集 5 个端点 |
| Grafana | grafana/grafana:13.3.0 | 业务端口 13001，面板配置见 labs/e13e14/dashboards/ |

[课程样例](../../labs/microservice/README.md)和[本组四服务](../../labs/e13e14/README.md)各有独立 Compose 项目。参考 [工作流](../../.github/workflows/e13e14.yml) 复跑。下表列出编号前缀，完整 job_id 和 trace_id 在各场景的 status.json 中。

## 2　课程样例的四个场景

[微服务作业](https://github.com/Wither-37/devops2026-e7-b10/actions/runs/49762486412/job/153300605583) 用固定集合验证协议。目录为 [sample](evidence/49762486412/sample/)，每个子目录保留 request、submitted、repeated、status、check 和 metrics。正常与恢复的 report.json 摘要均以 f977fd00 开头。

| 时间 | 场景 | job / trace 前缀 | 终态、尝试次数与耗时 | 累计成功 / 失败 / 超时 |
| --- | --- | --- | --- | --- |
| 09:19:43 | 正常 | d23ac566 / b32dcf06 | SUCCEEDED，1 次，14 ms | 1 / 0 / 0 |
| 09:19:47 | 停 Worker | b7538225 / 4f0c0551 | FAILED，DOWNSTREAM_UNAVAILABLE，3 次，1016 ms | 1 / 1 / 0 |
| 09:19:51 | 恢复 | 179af7d4 / 1712987a | SUCCEEDED，1 次，3 ms | 2 / 1 / 0 |
| 09:19:51 | 慢响应 | 82e83154 / c85ed7de | TIMED_OUT，DOWNSTREAM_TIMEOUT，3 次，7009 ms | 2 / 1 / 1 |

## 3　A10 项目接入与故障定位

[四服务作业](https://github.com/Wither-37/devops2026-e7-b10/actions/runs/49762486412/job/153300605551) 总用时 133 秒，端到端步骤 84 秒。监控目录为 [observed-20261216T092023Z](evidence/49762486412/observed-20261216T092023Z/)。各行时间为 Prometheus 取样时间，状态与累计计数来自同目录下对应场景的 status.json 和 prometheus.json。

| 取样时间 | 场景 | job / trace 前缀 | 实际结果 | DRAFT up | 累计成功 / 失败 |
| --- | --- | --- | --- | --- | --- |
| 09:20:35 | normal | bf61e41d / 9a44e849 | SUCCEEDED，DRAFT 1 次，10673 ms | 1 | 1 / 0 |
| 09:20:51 | down | 1615fe0e / 7dd93af9 | FAILED，DRAFT 3 次，1032 ms | 0 | 1 / 1 |
| 09:21:03 | recovered | c75a3d17 / a0a9a445 | SUCCEEDED，DRAFT 1 次，2094 ms | 1 | 2 / 1 |

脚本在独立的 e14-ci 项目中执行 `dc stop draft`，等待采集值为 0 后提交。按 [故障任务日志](evidence/49762486412/observed-20261216T092023Z/job-1615fe0ec28d46269c2690b65936beba.log) 可定位三次连接失败，错误码为 DOWNSTREAM_UNAVAILABLE。该任务没有进入后续阶段。脚本用 `dc up -d --wait --no-deps draft` 恢复服务，待采集值回到 1 后以新键提交。dc 的定义见复跑说明。此记录验证了实验脚本控制的恢复，没有验证无人值守自愈。

## 4　集成与回滚

输入来自 [A10 E3 bundle](../../devops-e3-deliverables/evidence/20261009-175307-177907/baseline.bundle)。基线 C0 为 `d7b80ca46543a012b0a4161a87db1164505fcd43`，目标 C1 为 `ab7f38f676d8d63f5c8ce7d51b0bd53cf64cd2cb`。在 [e14-jobs](evidence/49762486412/e14-jobs/) 中按成功任务编号进入 evidence/，用监控目录对应的 result.json 核对五份文件摘要。

| 阶段 | 提交 | 文件与验证 |
| --- | --- | --- |
| DRAFT | C1 | draft.json 和 draft-build/verify.log。缺少 Make 的失败重现后，候选镜像 90640a1a… 输出 12 |
| BuildChecker | C0 与 C1 | full-check.json 以 C0 标识基线，保留两份全量检查结果 |
| EChecker | C1 | incremental-check.json 识别 main.o 缺少 feature.h |
| MDFixer | C1 | repair.json 和 repair-work/candidate.patch。补丁应用、构建、运行、头文件变更和无缺失五项检查均通过 |
| 复查 | C1 | recheck.json 和 final-full/findings.json 的 findings 为空 |

before.json 与 after.json 的 HEAD 和工作区状态一致。错误补丁拒绝与回滚使用 [E13 C5](../../devops-e13e14-deliverables/b10/evidence/20261208-b9d356d/e13-c5/c5-result.json) 作独立对照。

## 5　失败记录与证据边界

- [第 3 次运行](evidence/49709351398/) 在下载 GCC 时达到 600 秒预算。[第 4 次运行](evidence/49760492621/) 遇到镜像代理元数据错误。两次均保留 A10 失败状态与构建日志，Worker 作业单独成功。
- 第 5 次改用官方源，镜像摘要和测试要求不变。下载后核对过 GitHub 返回的两份 ZIP 摘要。样例制品为 `c1a1f4494c73ed0b28e749c92d790ec0c731ed33d1fe6cd16f307621297f0e63`，四服务制品为 `911eb20446d524a1aeb4592cc88622fba5fee38a0f301a91bb41d80e4f75ac5e`。随包只保存选取的文件，摘要对应原始下载件。
- 现有证据证明 GitHub 运行器部署、Prometheus 实际采样和任务恢复。组内云主机的新版部署与 Grafana 面板截图尚未取得。
