# B10 期末项目提交总览

## 基本信息

- 项目名称：DevOps 构建依赖自动诊断、修复与质量门禁
- 配对组：A10-B10
- B10 成员：苗子轩（241250074）、韩笑（241250079）、吴雨泽（241250085）、茶子奕（241250089）
- GitLab：<https://git.nju.edu.cn/devops2026/devops2026>
- GitHub 镜像：<https://github.com/Wither-37/devops2026-e7-b10>
- E13-E14 功能提交：`b9d356dadf722d7a00e82f7dfa1203244f9f25e2`
- GitLab 流水线：[#364810](https://git.nju.edu.cn/devops2026/devops2026/-/pipelines/364810)，三个作业均通过
- GitHub 四服务 E2E：[运行 #48103115196](https://github.com/Wither-37/devops2026-e7-b10/actions/runs/48103115196)，提交 `c3164ee`，两个作业均通过
- 最近一次完整验证在 [GitHub 候选分支](https://github.com/Wither-37/devops2026-e7-b10/tree/codex/final-submission) 的 [eda0067](https://github.com/Wither-37/devops2026-e7-b10/commit/eda0067bf431d6109e91f6c19fdcfee2722fee94) 上执行。报告和运行证据另随本地提交包提供。

## 快速核验

解压到本机，在 B10 目录运行下列命令。仅需 Python 3，不访问网络。输出应包含 5 行 SHA256 OK、PASS accepted=true findings=[] 和 PASS C5。详见[演示检查单](docs/final/演示检查单.md)。

```sh
python devops-e13e14-deliverables/b10/verify.py
```

## 项目完成范围

| 能力 | 状态 | 主要证据 |
| --- | --- | --- |
| 统一异步任务与产物契约 | 完成 | `devops-e2-deliverables/` |
| DRAFT 与 MDFixer 基线 | 完成 | `devops-e3-deliverables/` |
| 可重复构建与依赖锁定 | 完成 | `docs/e4/`、根目录构建脚本 |
| 失败复现与候选准备 | 完成 | `devops-e5-deliverables/b10/` |
| 两轮构建和同镜像验证 | 完成 | `devops-e6-deliverables/b10/` |
| 五类故障质量门禁 | 完成 | `devops-e7-deliverables/b10/` |
| 增量检测、候选验证与回滚 | 完成 | `labs/e8e10/`、个人 E10 报告 |
| E11-E12 五阶段集成 | 完成 | `labs/e11e12/`、个人 E11-E12 报告 |
| E13 C1-C8 交叉测试 | 完成，隐藏测试待教师执行 | `docs/students/241250085/e13-e14/交叉测试记录.md` |
| E14 四服务编排 | 完成 | `labs/e13e14/`、精选证据归档 |
| 平台 CI | 完成 | GitLab 流水线 #364810 |
| GitHub Docker E2E | 完成 | GitHub Actions #48103115196 |
| 微服务可观测性与容错 | GitHub 验证通过，组内云主机验收待完成 | [四场景与 A10 停机恢复](devops-microservice-deliverables/b10/README.md) |
| MR Review 与正式合并 | 待完成 | 当前尚未创建最终 MR |
| `v0.9-rc` 发布 | 待门禁闭合 | 隐藏测试、Review、最终 SHA 未固定 |

## 主要验证结果

- 2026 年 12 月 16 日，基础 CI、E8–E10、E11–E12 和 [E13–E14](https://github.com/Wither-37/devops2026-e7-b10/actions/runs/49762486412) 四条 GitHub 工作流均成功。最后一条含契约、Worker 样例与四服务作业。GitLab #364810 仅证明早期提交的单测、契约和扫描通过。
- [本地复验](docs/final/本地复验.txt) 记录了 17 项 E11–E12、8 项 E13–E14 和 41 项 DRAFT 测试。C8 原始 HTTP 请求和响应未随云端副本归档。
- [E13 和 E14 精选文件](devops-e13e14-deliverables/b10/README.md) 支持核查旧报告和摘要变化、故障隔离、错误补丁回滚及 A10 依赖修复。第 5 次 GitHub 运行另有 DRAFT 停机、三次连接失败和新任务恢复的实际采样。
- [四服务部署](labs/e13e14/README.md) 与 [课程微服务样例](labs/microservice/README.md) 使用独立的 Compose 项目。CI 使用官方源，课程环境保留原有镜像配置。

## 材料入口

- [期末报告 PDF](docs/final/output/B10_DevOps期末项目报告.pdf) 和 [可编辑 Word](docs/final/output/B10_DevOps期末项目报告.docx)
- [逐页讲稿](docs/final/汇报大纲与讲稿.md) 与 [演示检查单](docs/final/演示检查单.md)
- [证据索引](docs/final/证据索引.md)、[Git 日志](docs/final/提交记录.txt) 和 [AI 使用说明](AI_USAGE.md)

本包为课程提交候选。教师隐藏测试、正式 MR 评审与合并尚未完成，没有创建 `v0.9-rc`。
