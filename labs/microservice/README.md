# 微服务可观测性与容错实验

本目录基于课程 Microservice_Lab 实验包，保留固定依赖样例和监控配置。B10 的实际项目使用 [E14 监控入口](../e13e14/README.md)，两套实验互相独立。

|文件|用途|
|---|---|
|[docs/01_样例操作.md](docs/01_样例操作.md)|部署、采集、停机和恢复|
|[docs/02_本组项目接入.md](docs/02_本组项目接入.md)|提交真实 Git 项目，核对构建、检测、补丁与复验|
|[docs/03_验收与排错.md](docs/03_验收与排错.md)|本组服务接入、验收和排错口径|
|`compose.yaml`、`app/`|样例的部署配置、服务代码和两份依赖集合|
|`monitoring/`|Prometheus 抓取配置、Grafana 数据源和面板|
|`scripts/lab.py`、`scripts/project.py`|提交任务，保存并核对结果|
|[templates/实验记录.md](templates/实验记录.md)|填写本组的实验记录|

在仓库根目录执行：

```sh
cd labs/microservice
python3 scripts/lab.py init
docker compose up -d --wait --wait-timeout 90
python3 scripts/lab.py target 1
python3 scripts/lab.py run normal
```

完整停机、恢复和超时步骤见 [样例操作](docs/01_样例操作.md)，已有仓库可跳过上传 ZIP 的步骤。退出时运行 `docker compose down`。本机 Windows 回环停进程时观测到 DOWNSTREAM_TIMEOUT，目标环境 Linux Compose 的 Worker 停机场景要求 DOWNSTREAM_UNAVAILABLE。两类错误不混用。

课程包随附的 11 月 19 日 work/ 使用 integration-sample，不作为本组执行结果。B10 的独立样例复跑见 [GitHub 作业](https://github.com/Wither-37/devops2026-e7-b10/actions/runs/49709351398/job/153125769094)。
