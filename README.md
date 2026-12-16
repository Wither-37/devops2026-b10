# DevOps 构建依赖自动诊断、修复与质量门禁

本仓库保存 A10-B10 从接口契约、可重复构建、依赖错误检测到四服务集成、微服务可观测性与容错的课程项目成果。期末提交入口、完成范围与复现说明见 [`SUBMISSION.md`](SUBMISSION.md)，期末报告和汇报材料见 [`docs/final/`](docs/final/README.md)。

## E4 B10 DRAFT 可重复工程环境

本仓库在 E4 中建立可重复环境，E5 起在 `services/draft/` 中实现论文方法。

## E5 B10 DRAFT 复现基线

E5 使用 E4 的固定环境和 E3 的 `fixtures/draft` 样例，真实构建缺少 GNU Make 的 Dockerfile。执行：

```sh
make e5
```

预期 Docker 构建在 `RUN make` 处失败，日志包含 `make: not found`，构建退出码非 0；`make e5` 自身返回 0，表示已正确取得这个预期失败。证据保存在 `work/<时间>/e5/iter-01/`，包含：

- `Dockerfile`：实际构建输入。
- `build-retry.log` 和 `result-retry.json`：完整原始日志与退出码。
- `error-localization.json`：从真实日志提取的错误行。
- `prompt-error-driven.txt` 和 `prompt-context-driven.txt`：错误驱动与加入项目说明的两份提示词。

E5 只到“复现失败、生成提示、保存两份模型原始回复与候选”。候选的构建、验证由 E6 完成，归档见 [`devops-e5-deliverables/b10/`](devops-e5-deliverables/b10/README.md)。

## E6 B10 DRAFT MVP

E6 在 `services/draft/` 中实现 `autobuild`：校验 E5 选定的候选，执行两轮真实构建，再用同一镜像在 `--network none` 下运行并校验输出。

```sh
make e6
# 换候选
make e6 CANDIDATE=devops-e5-deliverables/b10/evidence/20261103-133150/iter-01/candidates/candidate-02.Dockerfile
```

判定口径：第一轮必须失败且分类为 `MISSING_MAKE`；候选只允许新增 `RUN`，FROM 的 digest 固定不变；第二轮构建成功；同一镜像 ID 运行退出码 0 且输出 `hello E3`。证据保存在 `work/<时间>/e6/`，`make e6` 末尾自动运行 `scripts/verify_e6_b_evidence.py` 复核。方法、差异与当前状态见 [`docs/e6/B10_MVP.md`](docs/e6/B10_MVP.md)。

2026-11-04 已在课程云主机（Ubuntu 22.04.5 / Docker 29.1.3）执行通过：第一次构建 `MISSING_MAKE`，第二次构建 exit 0，同一镜像 `sha256:ec0abd28…` 运行输出 `hello E3`，证据见 [`devops-e6-deliverables/b10/evidence/20261104-232948-e6/`](devops-e6-deliverables/b10/evidence/20261104-232948-e6/)。

## E7 B10 DRAFT 验证

E7 用 `scripts/run_e7_b_gate.py` 逐场景注入受控故障，在容器内调用 `draft e6`，再按 `draft.gate.evaluate` 判定并留证：`success`、`wrong-output`、`invalid-candidate`、`build-failed`、`runtime-timeout`，另有容器内服务测试。

```sh
make e7
```

产出 `work/<时间>/e7/gate-result.json` 与 `results.csv`；`--inject-bad-oracle` 可故意让 `success` 失败，演示门禁会拦截。方法、判定口径与差异见 [`docs/e7/B10_VERIFICATION.md`](docs/e7/B10_VERIFICATION.md)。

2026-11-13 已在课程云主机（Ubuntu 22.04.5 / Docker 29.1.3）执行通过：容器内 41 项测试、五个场景全部 `passed=true`，`gate-result.json` 为 `passed=true`；门禁自检按预期返回 1。证据见 [`devops-e7-deliverables/b10/evidence/20261113-211219-e7/`](devops-e7-deliverables/b10/evidence/20261113-211219-e7/)。
## C05/C06 GitLab 流水线与合并门禁

`.gitlab-ci.yml` 在项目已有的 `linux-docker` 运行器上执行 `unit-tests` 与 `secret-scan`；正常、失败、恢复三次真实运行与合并门禁现状见 [`docs/cicd/B10_C05_C06.md`](docs/cicd/B10_C05_C06.md)。

## E13–E14 交叉测试与候选发布

E13 新增 A→B 当次报告交接、传输哈希校验和运行证据密钥扫描；E14 新增 BuildChecker、EChecker、DRAFT、MDFixer 四服务 Compose 编排。先运行不依赖 Docker 的契约门禁：

```sh
python3 -m py_compile labs/e11e12/pipeline.py labs/e13e14/*.py
python3 -m unittest discover -s labs/e11e12 -p 'test_*.py' -v
python3 -m unittest discover -s labs/e13e14/tests -p 'test_*.py' -v
```

四服务固定样例在已完成 E11–E12 `build` 和 `prepare` 的 Linux 仓库中运行：

```sh
export E14_ROOT="$PWD" E14_IMAGE=course-e11e12:241250085
docker compose -f labs/e13e14/compose.yaml -p e14-241250085 up -d --wait
python3 labs/e13e14/orchestrate.py \
  --request data/integration-sample/e12.json \
  --out work/e14-compose-sample-01
python3 labs/e13e14/scan_runtime_logs.py work/e14-compose-sample-01
docker compose -f labs/e13e14/compose.yaml -p e14-241250085 down
```

固定样例只用于流程回归。B10 已在提交 `b9d356dadf722d7a00e82f7dfa1203244f9f25e2` 上完成 A10 实际项目的 C1–C8 复验和 E14 四服务编排；GitLab 流水线 [#364810](https://git.nju.edu.cn/devops2026/devops2026/-/pipelines/364810) 的 `unit-tests`、`e13e14-contracts`、`secret-scan` 均通过。GitHub Actions [运行 #48103115196](https://github.com/Wither-37/devops2026-e7-b10/actions/runs/48103115196) 又在提交 `c3164ee` 上完成契约检查和真实四服务 Docker E2E，两个作业均成功并生成证据包。当前仍需完成教师隐藏测试、正式 MR Review 与合并，之后才能创建 `v0.9-rc`。

精选 E13–E14 证据归档在 [`devops-e13e14-deliverables/b10/`](devops-e13e14-deliverables/b10/README.md)。`work/` 仍作为本地完整原始证据目录，不直接提交。

## 微服务可观测性与故障恢复

[课程对照实验](labs/microservice/README.md) 使用 API 和 Worker 验证正常、停机、恢复及超时。[本组监控实验](labs/e13e14/README.md) 用异步 API 调用四个角色，使用 A10 项目核对补丁、复查、停机和恢复。两套配置都包含 Prometheus 和 Grafana。参见 [本组运行记录](devops-microservice-deliverables/b10/README.md)。

提交 `eda0067` 对应的 [GitHub 第 5 次运行](https://github.com/Wither-37/devops2026-e7-b10/actions/runs/49762486412) 三个作业均成功。监控捕获了 DRAFT 停机和恢复，A10 新任务复查无缺失项。

离线演示可运行 `python devops-e13e14-deliverables/b10/verify.py`，无需 Docker、Git 或网络。

## 第一次使用

```sh
mkdir -p ~/<学号> && cd ~/<学号>
git clone <本组仓库地址> && cd <仓库>
git config user.name  "<学号>"        # 统一用学号；服务器账号是共用的，不要加 --global
git config user.email "<学号>@localhost"  # E4 不推送，填本地示例值即可
make all
```

`git remote -v` 应指向真正的本组远程仓库。课堂试跑所用的 `/root/E4实验包/B-draft` 只是本地模板；从它克隆不会自动同步到课程平台。共享服务器上的学号目录与 Git 身份只隔离个人工作和标记未来的提交，运行 `make all` 本身不会产生 Git 提交。

## 命令

| 命令 | 作用 | 证据（work/<时间>/） |
| --- | --- | --- |
| `make doctor` | 服务器与 Git 身份自检 | env.json |
| `make build` | 构建服务镜像 | build.log、image.json、toolchain.lock |
| `make test` | 容器内运行单元测试 | test.log |
| `make smoke` | 用 E3 样例做冒烟测试 | smoke.json |
| `make e5` | 复现 DRAFT 缺少 make 的构建失败并准备提示 | build-retry.log、result-retry.json、error-localization.json、两份 prompt |
| `make e6` | 候选校验、两轮构建与同镜像运行验证 | iter-01/、iter-02/、verify.log、result.json、e6-verify.json |
| `make e7` | 五个真实场景 + 服务测试的质量门禁 | gate-result.json、results.csv、各场景日志 |
| `make scan` | 密钥检查（工作区、Git 历史、镜像） | secret-scan.txt |
| `make all` | 以上五步 | 同一个证据目录 |
| `make shell` | 进入服务容器；仓库的 `work/` 挂到容器的 `/app/work`，在那里保存的文件退出后仍保留 | — |
| `make lock` | 修改 requirements-dev.in 后重新生成锁文件 | requirements-dev.lock |

预期：`make test` 全部测试通过（当前代码 41 个）；`make smoke` 输出 `"passed": true`，`Dockerfile.broken` 故意构建失败，`build_exit_code` 非零，`make_error_line` 保留含 `make: not found` 的关键行；`make e6` 返回 0 且 `result.json` 为 `SUCCEEDED`；`make scan` 显示"未发现问题"。`log_tail` 只保留末尾几行，不保证包含这条关键行。

## 约定

- Python 基础镜像、Docker 客户端镜像和冒烟样例均通过镜像站按 digest 固定；更换时须核验 digest 与架构，并在提交说明里写明来源。服务镜像从 `docker:cli` 复制客户端，不在容器里另装 Docker 引擎；`docker_server` 记录的是宿主机引擎版本。
- 新增 Python 依赖：写进 `requirements-dev.in`，执行 `make lock`，两个文件一起提交。
- 密钥只放在 `.env`（权限 600），不提交、不进镜像、不打印到日志。
- E4 每名组员各自在学号目录运行一次 `make all`，记录成功的 `work/<时间>/` 和所测源码 SHA，再与另一名组员对照。`work/` 默认不提交；E4 不要求个人创建分支、提交或合并。后续课程若要求提交原始证据，另按当时要求处理。
- 服务容器通过挂载的 `/var/run/docker.sock` 使用宿主机 Docker。这等同于宿主机 root 权限；容器的资源限制管不到它发起的构建。只构建课程指定的项目。

## E2 与 E3 历史成果

- 配对组：A10、B10
- GitLab：https://git.nju.edu.cn/devops2026/devops2026
- E2 接口契约与验证材料位于 [`devops-e2-deliverables/`](devops-e2-deliverables/README.md)。
- E3 的 A10 与 B10 基线位于 [`devops-e3-deliverables/`](devops-e3-deliverables/README.md)。B10 已保存 DRAFT 和 MDFixer 的固定输入、预期结果与运行证据。
- E2 阶段原始提交总览可在 [旧版 SUBMISSION.md](https://github.com/Wither-37/devops2026-e7-b10/blob/eda0067bf431d6109e91f6c19fdcfee2722fee94/SUBMISSION.md) 中查阅。
- 根目录 [`SUBMISSION.md`](SUBMISSION.md) 汇总期末提交范围、验证结果和未闭合事项。
