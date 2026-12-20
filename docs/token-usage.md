# 工作区 Token 使用记录 / Workspace Token Usage Record

> 记录对象：Transport Fever 3 工作区（`K:\SteamLibrary\steamapps\common\Transport Fever 3`）下本项目的 DSH 会话。
> Subject: DSH session(s) of the China Standard EMU Series project in the Transport Fever 3 workspace.

## 最新快照 / Latest snapshot

- **统计截止（Asia/Shanghai）**：2026-12-20 18:43:42
- **会话数**：1（本工作区 `sessions\` 下仅有一个会话目录：`session-efe69a5f-650b-4fdc-8b42-1305c3e7a48e`，创建于 2026-12-05，含此前全部上下文与压缩续接）
- **截至该时刻的统计**：第 47 轮（turns）、632 步（steps）、累计输出解码 712,814 tokens
- **数据来源**：DeepSeek Harness 本地会话投影缓存 `/storages/session_projcache/sessions/<session>.json` → `record.rows.tokenUsage.val.totals`（自 `tokenMeasurement` / 各步 usage 汇总的权威累计值）；快照行序号 `seq = 5024`。

| 分类 / Bucket | 字段 / Field | Token 数 / Tokens | 占比 / Share |
|---|---|---:|---:|
| 未命中缓存的输入 / Uncached input | `uncachedInputTokens` | 2,645,639 | ≈0.93% |
| 缓存读取的输入 / Cache-read input | `cacheReadTokens` | 282,158,208 | ≈98.82% |
| 缓存写入 / Cache-write | `cacheWriteTokens` | 0 | 0% |
| 输出（含推理与回复）/ Output (reasoning + replies) | `outputTokens` | 712,814 | ≈0.25% |
| **输入合计 / Total input** | uncached + cache-read + cache-write | **284,803,847** | — |
| **总计 / Grand total** | input + output | **285,516,661** | 100% |

**约 2.855 亿 tokens（285.52 M）** —— 其中绝大多数（约 98.8%）是长对话每步重复送上下文产生的**缓存读取**；真正未缓存输入约 265 万，输出约 71.3 万。这是 token 用量口径，不等同于账单金额（缓存命中通常按更低费率计费，以服务商账单为准）。

## 说明 / Notes

1. **动态值**：Token 随对话继续增长；本表是截至上述时间点的快照。生成本记录后的收尾回复等新增 tokens 不计入本快照。
2. **统计范围**：只计入本工作区的 DSH 会话（当前工作区仅这一个会话，包含 2026-12-05 起的全部开发对话、工具调用上下文及压缩前的累计值）。本次收尾未派生额外的子代理会话；若未来工作区新增会话或子代理，应另行合并统计。
3. **复现方式**：读取该会话的 DSH `tokenUsage.val.totals`，四项相加即总计。`uncachedInputTokens + cacheReadTokens + cacheWriteTokens = 输入合计`，再加 `outputTokens` 得总计。
4. **隐私**：本文件只保存用量数字与公开可复用的会话标识，不含提示词原文、凭据或账号信息。

## English summary

As of **2026-12-20 18:43:42 (Asia/Shanghai)**, the single DSH session of this workspace (started 2026-12-05, 47 turns / 632 steps recorded) had consumed:

- **2,645,639** uncached input tokens
- **282,158,208** cache-read input tokens
- **0** cache-write tokens
- **712,814** output tokens
- **Total: 285,516,661 tokens** (input subtotal 284,803,847 + output 712,814)

Source: DeepSeek Harness local session projection cache, `record.rows.tokenUsage.val.totals` (snapshot sequence 5024). This is a live snapshot from token accounting, not a billing statement; tokens after this snapshot (e.g. the closing reply) are not included.
