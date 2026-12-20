# 致谢、来源与署名 / Credits, Sources & Attribution

最后更新 / Last updated: 2026-12-20

本项目坚持公开署名。以下区分**实际借用/改编的资产**、**AI 重建的原创几何**、以及**仅参考了思路或造型的资料**。

This project credits openly. Below we distinguish **assets actually borrowed/adapted**, **AI-rebuilt original geometry**, and **references used only for ideas or visual research**.

---

## 1. 当前内含的第三方资产（仅限本地原型验证）/ Third-party assets currently in the dev prototype

### E3 Shinkansen — 车钩总成与材质
- **来源 / Source**：Transport Fever 3 mod.io，*E3 Shinkansen*，ID **6583247**，内部 modId `e3_neubau_test_1`
- **作者/上传者 / Author**：mod.io 用户 **tearded**（portal 显示名 **Max**，https://mod.io/u/max8041）
- **链接 / Link**：https://mod.io/g/transportfever3/m/e3-shinkansen1
- **使用了什么 / What was used**：
  - 原始网格 `msh/ew11_klappe_offen_lod0.msh` 中的**车钩总成**（中央 `|y| ≤ 0.26` 的 122 个连通岛）。在 Blender 中与整流罩分离后导出为开发 mod 的 `msh/e3_coupler_lod0.msh`（1636 顶点 / 1976 三角面），保留了原始顶点属性与 UV。
  - 材质 `mat/e3_palette_0.mtl` 及 `mat/tex/` 下所需贴图（`e3_palette_farbe.dds`、`e3_palette_mga.dds`、`e3n_white.dds`、`e3n_flat_normal.dds`）。
  - 开关状态命名思路：`IF_1_klappe_offen / IB_1_klappe_offen` 节点绑定 `inner_forward_parts_on/off`、`inner_backward_parts_on/off`（由 TF3 官方 `transformator_util.tl` 驱动）。
- **已移除 / Removed**：E3 的 `ew11_klappe_offen_lod0` 外层整流罩网格、`e3k_lack_11.mtl` 与大幅涂装贴图已不再包含在开发 mod 中。
- **许可状态 / License status**：上述车钩几何与材质的版权归 E3 原作者所有。当前仅用于**本地开发验证**，未声明可再分发；正式公开发布前须取得原作者许可，或替换为自建车钩模型（届时更新本节）。

---

## 2. AI 重建的原创几何 / AI-Rebuilt original assets

> **AI重建 / AI Rebuilt** 在本项目中的含义：由 AI（昔涟 / Cyrene）在 Blender 中自行生成或改造几何，没有复制第三方的顶点、网格或贴图；只借鉴了公开的机械原理、真实照片或他人作品的设计思路，并在下方致谢。

### CR400AF 展开式整流罩原型（v0.2 完整开罩车身）
- **文件 / Files**：`msh/fuxing_open_body_lod0.msh(.blob)`（完整备用车身：官方原车身 + 外翻的彩色整流罩外罩，共 7354 三角面；后缩的深色内腔 856 三角面；统一角点属性共 24630 顶点），材质 `mat/fuxing_hao.mtl`（官方涂装）+ `mat/fuxing_cowl_cavity.mtl` + 自绘纯深色 `mat/tex/cowl_cavity_dark.tga`。
- **生成脚本 / Generator**：`tools/build_fuxing_open_body_blender.py`（Blender 3.6，可复现）。初版 `tools/build_fuxing_open_cowl_blender.py` 为仅叠加鼻尖的 v0.1 原型，已进化并被取代。
- **做法 / Method**：以 Urban Games 官方 CR400AF `front_body_lod0.msh` 的表面为素材，在 Blender 中自行生成完整车身变体：未受影响的底盘/车身三角面保持原样；鼻锥前段沿径向逐渐外翻、唇沿略向后收，切出大张口；另将鼻尖曲面沿 x 向后压缩成内凹的深色腔体，使口腔有真实深度；重联时隐藏原闭合车身并显示此变体。不包含任何第三方 mod 的几何。
- **状态 / Status**：**结构原型 v0.2**。已从“深色凸鼻头叠加”改为真正可见的凹入式张口 + 外翻涂装罩沿；仍为简化连续的壳体变形，未细化为实车的独立分片铰接/四连杆花瓣式整流罩，也没有连续开合动画。外罩材质直接使用官方 `mat/fuxing_hao.mtl` 与原 UV。
- **AI重建 / AI Rebuilt**：是 / Yes（几何改造、外翻/内缩造型、内衬材质与原型的 Blender 处理均由 AI 完成）。

### 其余自研代码与文档
- Blender/Python 工具脚本、`.msh` 导出器、开发日志、资源库与核查脚本：本项目原创，采用 CC BY-NC-SA 4.0（见 `README.md`）。

---

## 2B. 已收到、待后续使用的第三方素材 / Received for future use (not integrated yet)

### 桃粉达使 — 车钩建模与 PBR 贴图礼赠（2026-12-20 收到）
- **贡献者 / Contributor**：**桃粉达使**（另一位创作者，亦为本项目 Blender 管线思路的最初提出者）
- **收到日期 / Received**：2026-12-20 傍晚，经微信传输，由用户转交
- **本地归档位置 / Local archive**（`reference/` 已被 `.gitignore` 排除，未上传到公开仓库）：
  `reference/third_party/taofendashi_coupler_cg01_2026-12-20/`（含 `INTAKE.md` 清单与原文件 SHA-256）
- **文件 / Files**（原名原样保存，仅复制未改动）：

| 文件 | 大小 | SHA-256 | 用途（按文件名，尚未打开验证） |
|---|---:|---|---|
| `cg01.fbx` | 113,680 B | `655D8A5BD089BB77D6721189AC9124C7BF87E4F87AAE1D10EF913C2427F9E396` | 车钩建模文件（FBX） |
| `cg_m_r_ao.dds` | 2,796,344 B | `1748D78FDDC6ECB42559448E75B3C90055B7CE70DEFA86342731A019041155A7` | 金属粗糙度 / AO（Metal-Roughness-AO）贴图 |
| `cg_normal.dds` | 5,592,560 B | `6A8111AB4736F6233FC13C351D63675CD95C5D48915AB5F2E3F05EDAE5129019` | 法线贴图 |
| `cg_coior.dds` | 2,796,344 B | `823801B14F98E133D1E95A1513A0AEA3132BB4BC9B60B77DC2680F7F7CB07002` | 颜色贴图（保留原作者文件名拼写 `coior`） |

- **当前状态 / Status**：**已封存，待用户日后有时间再处理/加入 mod**。目前没有导入 Blender、没有转换格式、没有修改或使用于任何网格/材质/游戏文件。版权归桃粉达使所有；日后启用时继续在此处及开发日志中署名。

---

## 3. 仅参考思路或造型的资料（未复制其资产）/ References for ideas & looks only

| 来源 | 作者 | 借鉴了什么 | 是否使用其几何/贴图 |
|---|---|---|---|
| **桃粉达使** | — | 提出「Blender 建模 + 官方编辑器/官方材质」的改造管线思路 | 否 |
| **Fuxing Hao CR400AF-BZ**（TF2 创意工坊 ID [2844084932](https://steamcommunity.com/sharedfiles/filedetails/?id=2844084932)） | **TravelWhale** | 官方复兴号头车可分出闭合罩 `FHead`、张开罩 `FHeadO`、独立车钩 `coupler` 的分件思路；张开罩呈前置开口的环形壳体，启发了原型的外罩造型与遮挡方案 | **否**。仅只读解析/Blender 渲染其文件作观察，未取顶点、UV、贴图、脚本或名称进成品 |
| **JP train - Shinkansen E3 / E4**（TF2 创意工坊 ID [2855857829](https://steamcommunity.com/sharedfiles/filedetails/?id=2855857829)） | **Gombe** | 车体、鼻尖罩、张开罩与车钩拆成独立网格/节点的组织方式；TF2 内置朝向命名（`FF_/BB_/IF_/IB_`） | 否（本项目 E3 车钩取自 TF3 版 E3 模组，未使用 Gombe 的文件） |
| **China Railway CR400-AF TPF2**（TF2 创意工坊 ID [2304974291](https://steamcommunity.com/sharedfiles/filedetails/?id=2304974291)） | **Johnny005611** | 调研用途；确认旧版复兴号只有车门动画 | 否 |
| **Wikimedia Commons**：*201805 CR400AF-2053 & 2037 Coupling.jpg* | **MNXANL**（CC BY-SA 4.0） | 重联运行实拍：开罩后的整体轮廓与车钩外露位置 | 否（仅本地 `notes/` 作研究，不入库/不进 mod） |
| **Wikimedia Commons**：*Couplers of CR400AF-0207 and CR400BF-0503 (20170307100652).jpg* | **N509FZ**（CC BY-SA 4.0） | 车钩正面特写：暗色腔体、机械钩头与管线比例 | 否（仅本地 `notes/`） |
| **人民日报客户端 / 中国铁路**《二月二“龙抬头”，你的新头型有没有它酷》（2019-03-11） | 中国铁路（中国铁路总公司） | 开罩实拍（CR400BF 重联）与“盖板下藏车钩、吸能/防爬装置”的说明 | 否（公开报道仅阅读） |
| **用户本人相册照片**（2026-12-20 提供） | 用户 | CR400AF 重联站台实拍：展开后的罩板、中央深色开口与红色解钩手柄；用于确定“张口可见车钩”的目标 | 否 |
| **[china-emu.cn](https://www.china-emu.cn/)** | 慧伊创新科技（北京）有限公司 | 动车组技术参数、车钩中心高度/编组等背景资料 | 否（仅作资料查询入口；遵守站内版权条款） |
| **Urban Games** — Transport Fever 3 官方 CR400AF/Fuxing Hao 资源 | Urban Games | 改造基础车身、官方涂装材质与 UV；官方 `transformator_util.tl` 动画状态机 | 官方原版游戏素材在游戏许可范围内使用；仓库不重新分发，见 `reference/`（已 gitignore） |

---

## 4. 说明 / Notes
- TF2 工坊作者名来自 Steam `GetPublishedFileDetails` 的 creator 及社区资料；其中 TravelWhale 的 `mod.lua` 亦带有 `Travelwhale` 署名线索。
- 本文件随开发进展更新。若权利人对某处署名或使用有异议，请通过仓库 issue 联系，我们会立即更正或移除。
- 所有外部链接仅作署名与来源记录，内容归各自作者所有。
