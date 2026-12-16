# B10 交叉测试与四服务复验

本目录从 B10 云端工作目录副本中选取 31 个原始文件，保留文件字节。目录名使用归档日期和 E13/E14 代码版本。完整工程副本、构建缓存、假密钥探针及其原始日志不随包提供。

在仓库根目录运行 `python3 devops-e13e14-deliverables/b10/verify.py`。该命令离线检查已归档的文件，不会重新编译或连接服务器。

- `e14-a10/` 中五份阶段报告保留原文件名。为便于查阅，将原 incremental/incremental-check.json 另存为 input-report.json，repair-work/candidate.patch 另存为 candidate.patch，final-full/findings.json 另存为 final-findings.json。
- `e13-c5/c5-result.json` 包含拒绝原因和回滚前后摘要。C6 只保留脱敏扫描结果。C7 的两次运行分别命名为 failed-result.json 和 success-result.json。
- C8 的原始 HTTP 报文缺失。可运行 `cd labs/e11e12` 后执行 `python3 -m unittest test_contract.Contracts.test_same_key_same_request_same_job -v`，复核同键复用及冲突。
- 总清单中还列出了未随精选包复制的中间产物。核验脚本仅检查随包提供的证据，不对未提供的文件作出结论。

脚本末尾还会读取同一提交包中的 [第 5 次 GitHub 运行](../../devops-microservice-deliverables/b10/README.md)，复核三次任务与采样。请保留两个证据目录的相对位置。预期末行为 PASS A10 normal / DRAFT unavailable / recovered。
