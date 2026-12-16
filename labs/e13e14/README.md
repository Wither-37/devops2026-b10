# B10 E13–E14 支持工具

本目录在 E11–E12 实现上增加 E13 报告交接与运行日志密钥扫描，并提供 E14 四角色 Compose 编排入口。

## E13

- `handoff_a_to_b.py`：核验 A 当次结果、目标提交和产物哈希，再生成 B 可消费的 `fixed-md` 报告。
- `pipeline.py` 中的 `load_fixed_report`：请求带 `fixed_report_sha256` 时先核对接收字节；旧请求未带摘要时保持兼容。
- `scan_runtime_logs.py`：扫描指定文本证据，命中值只输出掩码；退出码 0 表示无命中、1 表示命中、2 表示输入缺失或不可读。
- `tests/`：学生可见的交接和报告传输哈希测试。教师隐藏测试不在本目录。

## E14 四服务与监控

在 Linux x86_64 的独立 Git 工作副本根目录执行。需要 Docker Engine、Compose v2、Python 3 和 OpenSSL。Git 本地 user.name 应设为本人数字学号。ZIP 副本可先在解压后的 B10 目录运行 `git init`，再设置 `git config --local user.name 本人数字学号`。全程只使用课程指定的输入。四个角色中只有 DRAFT 挂载 Docker socket。

```sh
python3 run_e11e12.py build
python3 run_e11e12.py prepare
export E14_ROOT="$PWD" E14_IMAGE="course-e11e12:$(git config --local user.name)"
export E14_USER="$(id -u):$(id -g)" COMPOSE_PROJECT_NAME=e14-b10-demo
export GRAFANA_ADMIN_PASSWORD="$(openssl rand -hex 24)"
mkdir -p work/e14-jobs
docker run --rm --network none --user "$E14_USER" -e HOME=/tmp \
  -e PYTHONPATH=/course/labs/e11e12:/course/labs/e8e10:/course/labs/e11e12/vendor:/app \
  -v "$PWD:/course" -w /course "$E14_IMAGE" python3 labs/e11e12/prepare_a10.py
dc() { docker compose -p "$COMPOSE_PROJECT_NAME" -f labs/e13e14/compose.yaml -f labs/e13e14/monitoring.yaml "$@"; }
dc config --quiet
dc up -d --wait
dc ps
```

上述命令默认使用课程云主机的镜像配置。GitHub 运行器改用 Docker Hub、Debian 和 PyPI 官方源，具体命令见 [工作流](../../.github/workflows/e13e14.yml)。两种配置使用相同的镜像摘要和依赖锁。

按顺序核对本机端口。18081–18084 分别对应 BuildChecker、EChecker、DRAFT 和 MDFixer。API 使用 18085 的 /health、/metrics 和 /v1/jobs。Prometheus 在 19091，查询 `up{job="e14"}` 和 `lab_jobs_total{job="e14"}`。Grafana 在 13001，使用 admin 和本次生成的环境变量值，打开预置面板。远程演示使用 SSH 端口转发。请勿在录屏或日志中显示密码。

```sh
python3 labs/e13e14/orchestrate.py --request data/integration-sample/e12.json --out work/e14-sample-01
python3 labs/e13e14/resilience.py
python3 labs/e13e14/scan_runtime_logs.py work/e14-sample-01 work/e14-jobs work/observed-*
```

第二条命令会停止并重启当前 Compose 项目的 DRAFT，只在专用实验实例运行。脚本以 A10 的真实提交完成正常、停机和恢复三个任务，等待 Prometheus 的 DRAFT 采集值先降至 0 再恢复为 1。预期停机时连接尝试三次后返回 DOWNSTREAM_UNAVAILABLE，正常和恢复两次复查均无剩余发现。同键重复提交只计一次。输出目录不可覆盖，重复运行固定样例时请更改 --out。

在 `work/observed-*/` 对照三次 status.json、prometheus.json、按任务筛选的日志及 before.json 和 after.json。在 `work/e14-jobs/<job_id>/evidence/` 查看五阶段报告及 repair-work/candidate.patch。保存覆盖故障前后的面板截图后，在同一终端执行 `dc down` 和 `unset GRAFANA_ADMIN_PASSWORD`。

固定样例用于回归。A10 项目的历史复验可在仓库根目录运行 `python3 devops-e13e14-deliverables/b10/verify.py` 离线核对。教师隐藏测试与配对方独立验收另计。
