# 中国标准动车组系列 / China Standard EMU Series

> 一个**彻底开源**的中国标准动车组（复兴号）Transport Fever 3 模组项目。
> A fully open-source China Standard EMU (Fuxing) mod project for Transport Fever 3.

---

## 关于本项目 / About

**中文**

本项目的起点是一个很具体的缺口：TF3 本体只收录了 CR400AF（红神龙）8 节编组，没有 CR400BF（金凤凰），也没有 16/17 节长编组，更没有一个「重联时车钩可见」的完整形态。

国内社区的现状是把国铁模型锁进付费群、私域分发。我们选择另一条路——**公开、高质量、可协作**，所有源码与资产工作流全部开源。

**English**

The project starts from a concrete gap: Transport Fever 3 ships only the CR400AF (8-car), with no CR400BF, no 16/17-car long formation, and no complete depiction of coupled operation (重联) with visible couplers.

We choose the opposite of the domestic community's paywalled, private-group distribution model: **public, high quality, collaborative**.

---

## 当前进度 / Status

| 阶段 | 状态 |
|---|---|
| 项目立项、环境调查 | ✅ |
| 官方模型提取与格式解析 | ✅ |
| 车钩机制逆向（节点名 + 缩放动画） | ✅ |
| E3 整流罩+车钩整套套用，重联内侧可见车钩 | ✅ 实机确认（用户验证） |
| 仅保留 E3 车钩总成（Blender 分离 + 导出） | ✅ 已写入 mod，待实机复验外观 |
| 复兴号展开式整流罩（AI重建） | ✅ v0.2 凹入式张口+外翻彩罩实机确认；✅ v0.3 `metadata.extent.bbMax.x = 14.5644` 收紧间距实机确认（用户截图）。仍待细化真实分片铰接造型 |
| 工作区 Token 用量快照 | ✅ 见 [`docs/token-usage.md`](docs/token-usage.md)（截至 2026-12-20 18:43，总计 285,516,661 tokens） |
| `.msh` ↔ Blender 管线（自写解析/导出脚本） | ✅（2026-12-20 校正为 32 位索引） |
| ModelEditor FBX 插件修复 | ✅ |
| 官方材质回挂 → 导出 `.msh` | ⏸ 暂由 Blender 内导出器承担；ModelEditor 回挂仍待做 |

第一版目标：**CR400AF 重联**——官方头车基础上开口、装车钩、重联可见。

---

## 目录结构 / Layout

```
docs/       开发日志与设计文档
            （含 通用调用资源库.md、CREDITS 见根目录）
tools/      Blender / Python 工具脚本（均为可复现的开源脚本）
export/     中间产物（FBX 等，体积大者不入库）
notes/      本机运行日志（不入库）
reference/  官方游戏资源（不入库，受版权保护）
```

---

## 工具链 / Toolchain

- **Blender 3.6** —— 建模与几何处理
- **ModelEditor**（游戏自带）—— 材质与 `.msh` 导出
- **Python** —— `.msh`/`.blob` 格式解析、批量处理
- **Teal** —— 游戏逻辑脚本（后续阶段）

关键脚本：
- `tools/e3_extract_coupler_blender.py` —— 在 Blender 中按连通岛从 E3 开放罩网格分离车钩总成并导出独立 `.msh`
- `tools/apply_e3_cowl.py` —— 从官方原版 `fuxing_hao_front.mdl` 生成带联挂内侧车钩/开罩节点的头车 mdl
- `tools/build_fuxing_open_body_blender.py` —— AI重建复兴号展开整流罩 v0.2：完整开罩车身变体（Blender；官方曲面外翻张口 + 后缩深色内腔）；`tools/build_fuxing_open_cowl_blender.py` 为已被取代的 v0.1 叠加原型留档
- `tools/preview_e3_cowl.py` —— Blender 只读预览/摆位脚本
- `tools/tf3_import_msh.py`、`tools/tf3_build_coupled.py` —— 早期探索脚本（按旧 uint16 索引解析，已废弃，仅留档）

---

## 开源声明 / License

代码与原创资产采用 **CC BY-NC-SA 4.0**：

- ✅ 允许修改、再分发
- ✅ 需署名（Attribution）
- ✅ 衍生作品需相同协议
- ❌ **禁止任何形式的付费墙、私域售卖**

> 若你看到本项目的资产被锁在付费群中，那是违反许可证的。

---

## 致谢 / Credits

完整署名、许可与「AI重建」说明见 **[CREDITS.md](CREDITS.md)**；资料入口见 **[docs/通用调用资源库.md](docs/通用调用资源库.md)**。
Full attribution, licenses and the **AI Rebuilt** label are documented in [CREDITS.md](CREDITS.md).

- **E3 Shinkansen**（TF3 mod.io ID 6583247，作者 **tearded / Max**）—— 车钩总成几何、材质与联挂内侧动画思路；当前仅本地原型验证，发布前需授权或替换
- **TravelWhale** —— TF2 创意工坊 *Fuxing Hao CR400AF-BZ*（ID 2844084932）：闭合罩/张开罩/独立车钩分件的**思路启发**，未使用其几何或贴图；复兴号开罩为 **AI重建**
- **Gombe**（TF2 工坊 E3/E4 车模）、**Johnny005611**（TF2 工坊 CR400-AF）—— 结构调研参考，未取用素材
- **桃粉达使** —— 提出「Blender 建模 + 官方材质」的管线思路
- **MNXANL / N509FZ**（Wikimedia Commons，CC BY-SA 4.0）与 **中国铁路**公开报道、用户本人照片 —— 仅作造型参考，未打包图片
- [china-emu.cn](https://www.china-emu.cn/)（慧伊创新科技（北京）有限公司）—— 动车组技术资料查询入口
- Urban Games / Transport Fever 3 社区

---

## 声明 / Disclaimer

本项目与 Urban Games、Paradox Interactive、中国国家铁路集团均无隶属关系。
游戏原始资源版权归 Urban Games 所有，仅在本机作学习与兼容性研究使用。
