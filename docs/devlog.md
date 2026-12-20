# 开发日志 / Development Log

> **项目**：中国标准动车组系列 / China Standard EMU Series
> **仓库**：待创建（GitHub: szgz1122）
> **本地根目录**：`K:\TF3Data\china-standard-emu-series`
> **约定**：
> - 每完成一段实质工作就追加一条日志，写清楚「做了什么 / 结论 / 产出物 / 下一步」
> - 所有对外文件（README / LICENSE / 开源声明 / mod 简介）必须**中英双语**
> - 开源立场：彻底开源，不做任何 DRM / 平台锁 / 验证

---

## 2026-12-05

### 01. 环境确认：确认工作区与游戏版本

- 确认 `K:\SteamLibrary\steamapps\common\Transport Fever 3` 为 **Transport Fever 3**（Steam AppID `3493540`，buildid `26643808`）根目录。
- 版本信息：Deluxe Upgrade Pack + Preorder Pack 两个 DLC；`base\` 为官方内容，`mods\release\` 为官方 mod，`api\tealdef\` 为 Teal 类型定义，`model_editor\` 为官方模型编辑器。
- 关键认知修正：官方 mod 结构是 `mod.json` + `strings.json` + `content/vehicle/train/<name>/`，**不是** `_metadata/modinfo.json` + `content/vehicles/rail/`（后者来自外部讨论的推测）。

### 02. 前置障碍：mod.io 路径修复

**问题**：游戏「加载游戏」界面的 mod 列表丢失正式名与缩略图，退化为 `modId (数字ID)`；而「模组中心」正常。

**诊断过程**：
1. 游戏日志（`<USERDATA>\crash_dump\stdout.txt`）显示每个 mod 都触发 `attempting to read legacy info from mod.json` 警告，数量按新旧日志对比为 **157 条**，且 `Multiple (2) mods with same id` 多达 **1099 条**。
2. 定位到 mod.io 元数据 `state.json` 的 `PathOnDisk` 全部记录为 `C:\Users\Public\mod.io\...`，而游戏实际扫描的是 `<game>\mods\mod.io\...`（K 盘），两者对不上。
3. 根因：用户曾用 `mklink /J "C:\Users\Public\mod.io" "<game>\mods\mod.io"` 把 mod 数据迁到游戏目录，导致数据同时被 `BuiltInMods`（扫 `<game>\mods\`）和 `Modio`（扫 `C:\Users\Public\mod.io`）两个来源各扫一遍，游戏选中了无元数据的那份。

**修复**：
- 数据真实位置迁至 `K:\TF3Data\mod.io`（同盘 rename，13 ms 完成）。
- `C:\Users\Public\mod.io` 重建为指向 `K:\TF3Data\mod.io` 的 junction。
- `<game>\mods\mod.io` 只留空壳（`10640` 下为空），使 BuiltInMods 扫不到任何 mod。

**验证**：重启游戏后日志 `legacy info` 警告 **157 → 0**，`Multiple (2)` **1099 → 1**（唯一命中是 mod 名 `diesel_multiple_unit` 的字面误报）；界面恢复正式名称与缩略图。

### 03. GitHub 账号与开源方向确认

- 账号 `szgz1122`（显示名 `xlszgz`），已有公开仓库 `DSH-plugins`。
- 自研 TF3 mod 源码计划开源到同一账号下（单开仓库）。
- 项目立场：公开高质量作品对冲社区「付费入群/私域分发」潜规则；不做技术锁，精力放在内容质量。

### 04. 项目定名与目录建立

- 中文名：**中国标准动车组系列**
- 英文名：**China Standard EMU Series**
- 本地根目录：`K:\TF3Data\china-standard-emu-series`
- 目录骨架：`docs/`（文档）、`reference/`（原始资料）、`notes/`（临时记录）

### 05. 首个练手项目敲定

- **目标**：官方 CR400AF 的**重联版本**——补上官方未启用的头车车钩。
- 意义：用最小改动跑通「建模 → 导出 → 定义 → 游戏内验证 → 上传」全链路，再谈原创车型。

### 06. 官方模型提取

- 资源来源：`base\content\vehicle\train\fuxing_hao.zip`（87.5 MB，239 个条目）。
- 解包到 `reference\official\fuxing_hao\`。
- 结构：
  - `.mdl` 3 个：`fuxing_hao_front.mdl`（28.6 KB）、`_middle1.mdl`（33.8 KB）、`_middle2.mdl`（40.9 KB）
  - `fuxing_hao.mu.lua`（627 字节）：8 节编组，仅 `forward = true/false`，**无 coupling 字段**
  - `mat/` 9 个 `.mtl` + 7 张 `.dds`（最大 22 MB）
  - `msh/` 76 `.msh` + 76 `.blob`
  - `ani/` 40 个车门动画
- 另解包 `toyama_8000.zip`（位于 `base\content\vehicle\tram\`）作为车钩范例。

### 07. 重联参考照片

- 来源：中国铁路公众号「复兴号"亲"上了」等报道。
- 下载 7 张到 `reference\photos\coupling\`，含：
  - `04-coupling-work.jpg`：**车钩对接特写**——鼻锥盖板打开、Scharfenberg 车钩露出
  - `02-side.jpg`：动车所内两列联挂侧面
  - `05-coupling.gif`：联挂作业动图
- 关键事实：重联后 **8 号与 9 号车厢之间无法相互通行**。

### 08. 车钩机制破解（技术链路核心）

- 范例 `toyama_8000.mdl` 中的车钩节点：
  ```lua
  {
      animations = {
          has_previous_off = { params = { id = "/vehicle/shared/ani/has_previous_off.ani" }, type = "FILE_REF" },
          has_previous_on  = { params = { id = "/vehicle/shared/ani/has_previous_on.ani" },  type = "FILE_REF" },
      },
      materials = { ... },
      mesh = "msh/front_coupler_lod0.msh",
      name = "front_coupler",        -- 引擎靠节点名识别
      transf = { 1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1 },
  }
  ```
- 收放机制：`has_previous_on.ani` 为单位矩阵（正常显示），`has_previous_off.ani` 为零矩阵（**缩放为 0 即隐藏**）。
- 结论：官方 CR400AF 头车 `.mdl` 26 个节点里**没有 `front_coupler` / `back_coupler`**，这就是全部缺口。

### 09. 网格格式解析

- `.msh` 是 **Lua 文本**（描述顶点/索引布局），`.blob` 是二进制数据。
- `front_body_lod0`：`position offset=0, count=42612, numComp=3` → float32 解析得 **14204 个顶点**（其中 120 行为填充值）。
- 实测几何：
  | 轴 | 范围 | 对应 |
  |---|---|---|
  | x | -12.577 ~ 15.348 | 车长 27.925 m |
  | y | -1.662 ~ 1.662 | 车宽 3.324 m |
  | z | -1.000 ~ 4.185 | 车高 ≈ 5.19 m |
- 鼻锥方向：x = +15.35 端截面 **1.96 × 1.62 m**（钝头）为**车头**；x = -12.58 端截面 3.31 × 3.85 m 为**车尾**。

### 10. 重联结合处渲染

- 用 Python + Pillow 直接从顶点画包络线，产出：
  - `env_pair_top.png` / `env_pair_side.png`：两车鼻锥对鼻锥的对接形态
  - `env_nose_top.png` / `env_nose_side.png`：单节鼻锥特写
- **视觉结论**：官方重联 = 两个钝头鼻锥直接贴合，中间没有任何车钩/连接件/鼻锥开合。

### 11. 工具链踩坑记录

- `ModelEditor.exe` 直接启动报 `找不到 alut.dll` → 需把游戏根目录加入 `PATH` 或作为工作目录。
- 首次运行会生成 `<USER_HOME>\AppData\Roaming\Transport Fever 3\model_editor_settings_v13.lua`，其中 `installPath` 与 `userDataPath` 为空，需填：
  - `installPath = "K:/SteamLibrary/steamapps/common/Transport Fever 3"`
  - `userDataPath = "D:/APP/steam/userdata/<STEAM_ID>/3493540/local"`
- `FbxImportPlugin` 加载失败（缺依赖，system:126）——Blender FBX 路线暂不可用，待修。
- ModelEditor 的 `Select file...` 自绘对话框不接受模拟点击，暂未能在其中打开模型。

### 12. 重联车钩：模型方案与渲染验证

**需求确认**：不做连挂动画，只需要一个**带常驻可见车钩的新头车模型**，两组及以上列车重联后车钩可见。

**网格格式最终修正**（重要）：
- `.msh` 中 `offset` 与 `count` 的单位是**字节**，各段加总恰好等于 blob 大小：
  `42612 + 52752 + 31260 + 118816 + 4×93000 = 617440` ✅
- `front_body_lod0` 的真实数据：**3551 顶点**、**46500 个 uint16 索引**（15500 三角形），索引最大值 3550 ✅
- 此前按 float32 连续读取 42612 个值，会把 uv0 数据误当成顶点（表现为大量拉伸三角形）。

**车钩几何**：程序生成 Scharfenberg 式样——颈部圆柱（r=0.115 m、长 0.60 m）+ 锁闭头（0.50×0.40×0.36 m）+ 前端面；共 58 顶点 / 104 三角形。安装位置：鼻锥尖端 `x = 15.348`、高度 `z = 1.02 m`。

**渲染**：自写软渲染器（旋转 + 正交投影 + flat shading + 画家算法），输出：
- `FINAL_coupled_coupler_side.png`：两车鼻锥对接侧视，车钩清晰可见（主图）
- `FINAL_coupled_coupler.png`：斜视视角
- `render_coupled_v2.png`：双车全景

**结论**：技术路线成立——从官方网格解析、到生成车钩、到可视化验证，全链路已打通。

### 13. 官方 ModelEditor 渲染尝试（受阻）

**目标**：用官方 ModelEditor 输出带 PBR 材质与光影的渲染图（非自写渲染器）。

**已解决的问题**：
- `alut.dll` 缺失：启动时把游戏根目录加入 `PATH` 即可。
- 首次运行生成 `%APPDATA%\Transport Fever 3\model_editor_settings_v13.lua`，需填写：
  - `installPath = "K:/SteamLibrary/steamapps/common/Transport Fever 3/"`
  - `userDataPath = "D:/APP/steam/userdata/<STEAM_ID>/3493540/local/"`
- 建立了本地开发 mod：`<game>\mods\china_standard_emu_dev\`
  - `mod.json`（modId / name / visible:false）
  - `content\vehicle\train\fuxing_hao` → junction → `reference\official\fuxing_hao`
- 编辑器能扫到该 mod（日志：`attempting to read legacy info from mod.json for mods/china_standard_emu_dev/`），文件浏览器能列出 `base > vehicle > train > fuxing_hao` 下的三个 `.mdl`。

**受阻点**：
- `Select file...` 是 ImGui 风格自绘对话框，**不响应合成鼠标/键盘事件**——单击、双击、方向键+回车、点击右下角 `Open` 按钮全部无效，`Open` 始终为灰色（未选中状态）。
- 编辑器启动时固定选择 `example_mod_1`，`lastOpenedMod` 配置项无法改变这一行为。

**结论**：界面交互必须由真人鼠标完成；命令行/配置注入这条路暂时走不通。

### 14. 车钩 Mod 打包完成（待游戏验证）

**产出**：`<game>\mods\china_standard_emu_dev\`（87.7 MB，230 个文件）

**组成**：
- `mod.json`：`modId = china_standard_emu_dev`，`visible: true`
- `content\vehicle\train\fuxing_hao\`：官方模型全量副本（227 文件），**非 junction**
- 新增网格：`msh\front_coupler_lod0.msh`（691 B）+ `.blob`（213,248 B），取自 `toyama_8000`

**mdl 修改**：在 lod0 的 `children` 末尾（`front_comp_grp` 之后）插入节点：

```lua
{
    animations = {
        has_previous_off = { params = { id = "/vehicle/shared/ani/has_previous_off.ani" }, type = "FILE_REF" },
        has_previous_on  = { params = { id = "/vehicle/shared/ani/has_previous_on.ani" },  type = "FILE_REF" },
    },
    materials = { "mat/fuxing_hao.mtl" },
    mesh = "msh/front_coupler_lod0.msh",
    name = "front_coupler",
    transf = { 1,0,0,0, 0,1,0,0, 0,0,1,0, 9.175, 0, 0.48, 1 },
}
```

**位置换算**：toyama 车钩原坐标 x 5.413~6.935、z 0.358~0.717；平移到鼻锥尖端外 0.76 m 处（x +9.175、z +0.48），车钩前端落在 `x ≈ 16.11`、高度 `z ≈ 1.02`。

**待验证**：
1. 游戏能否识别并加载该 mod（是否覆盖 base 的 `fuxing_hao`）
2. 重联时 `has_previous_on/off` 是否按预期缩放车钩
3. 车钩尺寸/位置是否需要微调

**回滚方式**：删除 `<game>\mods\china_standard_emu_dev\` 即可，不影响官方文件。

### 15. 首次实机测试失败与修正（关键教训）

**用户实测反馈**：
1. 游戏里出现**两个「复兴号」车型**（不应新增车型）
2. 编队里**多节车厢不渲染**，只剩头车
3. 重联结合处**没有车钩**

**根因（游戏日志证实）**：
```
Referenced sound set not found: china_standard_emu_dev::/vehicle/train/shared/sound/train_electric_modern.snd
Referenced transformator not found: china_standard_emu_dev::/vehicle/train/shared/default_train.trf
Texture error: Could not find texture 'china_standard_emu_dev::/vehicle/shared/mat/tex/dirt_albedo.dds'
```

**每个 mod 是独立的资源命名空间**（`<modId>::/...`），mdl 里写的 `/vehicle/shared/...` 会被解析为**该 mod 内部路径**，不会回退到 base。

因此「把官方 227 个文件全量复制进 mod」等于：
- 造出一辆独立的「新复兴号」（多车型）
- 但它引用的共享资源（声音、转向架、共享贴图、共享动画）在 mod 内不存在 → 中间车渲染失败

**修正方案**：mod 只放**改动的文件**，其余全部回落 base。

**当前 mod 内容（240 KB）**：
```
mod.json
content\vehicle\train\fuxing_hao\fuxing_hao_front.mdl      28.5 KB（已加车钩节点）
content\vehicle\train\fuxing_hao\mat\fuxing_hao.mtl          2.6 KB
content\vehicle\train\fuxing_hao\msh\front_coupler_lod0.msh      0.7 KB
content\vehicle\train\fuxing_hao\msh\front_coupler_lod0.msh.blob 208.2 KB
```
全量副本备份在 `notes\mod_full_backup\`。

**新的风险点**：mdl 引用的 `/vehicle/shared/ani/has_previous_on.ani` 等共享动画若同样被隔离，车钩将不显示。若实测仍失败，需把对应共享资源一并补进 mod。

### 16. 第二轮修正：资源要全，车辆定义要删

**第二轮实测**：车型重复问题解决（只剩一个复兴号）✅，但车钩仍不显示 ❌。

**原因（日志证实）**：mod 内 mdl 引用的 `msh/*.msh` 全部在自己的命名空间下解析：

```
- china_standard_emu_dev::/vehicle/train/fuxing_hao/msh/front_glass1_frt_lod0.msh
- china_standard_emu_dev::/vehicle/train/fuxing_hao/msh/front_interior_lod0.msh
...
```

即：**只放 mdl 不够，所有子资源必须在 mod 内齐备**；而全量复制又多车型——矛盾的根源是 **`.mu.lua` 车辆定义**。

**本轮方案**：
1. 恢复全量资源（229 文件，87.7 MB）
2. **删除 `fuxing_hao.mu.lua`** ← 车辆定义才是「多一种车型」的元凶
3. 补入共享动画 `vehicle/shared/ani/has_previous_on.ani` / `has_previous_off.ani`（从 `base\content\vehicle\shared.zip` 提取）

**待验证**：
- 车型是否仍只有一个
- 车钩是否随重联显示

### 17. 第三轮修正：补齐共享资源库（关键突破）

**第三轮实测**：仍无车钩。

**真凶（日志原文）**：
```
* china_standard_emu_dev::/vehicle/train/fuxing_hao/fuxing_hao_front.mdl was removed because the following resources were missing:
    - china_standard_emu_dev::/vehicle/shared/ani/back_backward_parts_off.ani
    - china_standard_emu_dev::/vehicle/shared/ani/front_forward_parts_on.ani
    - china_standard_emu_dev::/vehicle/train/emissive/train_all_lights.mtl
    - china_standard_emu_dev::/vehicle/train/emissive/train_red_lights.mtl
```

**mdl 被游戏直接剔除**，根本没进入渲染——所以怎么改都没反应。

**根因**：官方复兴号依赖 base 的**共享资源库**（动画、发光材质、转向架、声音），mod 独立命名空间里一个都没有，mdl 校验不过就被丢弃。

**本轮修正**：把三个共享包解进 mod（注意内部路径前缀不同）：
| 源包 | 内部前缀 | 目标 |
|---|---|---|
| `base\content\vehicle\shared.zip` | `shared/` | `content\vehicle\` |
| `base\content\vehicle\train\shared.zip` | `shared/` | `content\vehicle\train\` |
| `base\content\vehicle\train\emissive.zip` | `emissive/` | `content\vehicle\train\` |

**mod 现状**：460 文件 / 153.3 MB，`fuxing_hao.mu.lua` 已删（避免多车型）。

**教训**：TF3 的 mod 是**完全自包含**的命名空间，任何 mdl 的依赖（共享动画/材质/贴图/声音）都必须在自己包里备齐，否则整个 mdl 被静默剔除。

### 18. 转向独立车型方案：CR400AF 重联

**第四轮实测**：补齐共享资源后仍无车钩，说明「mod 覆盖 base 车辆」这条路在 TF3 上不成立。

**决定**：改为**独立新车型**，用户确认接受。

**命名**：`CR400AF 重联`（内部 ID `cr400af_coupled`；术语纠正：国铁称「重联」，非「重连」）

**实现**：
- 目录：`content\vehicle\train\cr400af_coupled\`（以官方 `fuxing_hao` 全量资源为底）
- 车辆定义：`cr400af_coupled.mu.lua`（8 节编组，与原版一致）
- 头车 mdl：`fuxing_hao_front.mdl`，含 `front_coupler` 节点（车钩网格 `msh/front_coupler_lod0.msh`）
- 双语字符串：`strings.json`
  - `VEHICLE_MULTIPLEUNIT_CR400AF_COUPLED_NAME` = `CR400AF 重联`
- 共享资源：`vehicle\shared\`、`vehicle\train\shared\`、`vehicle\train\emissive\` 均已补入

**mod 现状**：462 文件 / 153.3 MB。

### 19. 新车型加载成功，转向常驻车钩验证

**第五轮实测**：新车型出现但车钩仍不可见。

**日志关键信息**：
```
✅ Verify model: .../cr400af_coupled/fuxing_hao_front.mdl
✅ was removed because ... → 0 条（不再被剔除）
```
**模型这次真的加载成功了**（此前几轮都是被静默剔除）。所以问题只剩**动画层**：`has_previous_on/off` 在重联时未被触发，车钩被缩放到 0。

**本轮改动**：暂时移除 `animations` 块，让车钩**常驻可见**，用于分离「动画问题」与「位置/网格问题」。

**判断逻辑**：
- 常驻后车钩出现 → 之前是动画触发条件问题，改触发方式即可
- 常驻后仍不出现 → 位置变换或网格本身问题，需调 `transf` 或换车钩模型

### 20. 车钩模型重做（Scharfenberg 造型）

**第六轮实测**：车钩终于显示出来了 ✅，但：
1. 尺寸偏小、位置偏低，从鼻锥外侧斜插
2. 形态是 toyama 的电车车钩，不像高铁
3. **鼻锥整流罩仍闭合**（官方模型本身是封闭壳体）

**本轮改动**：
- 程序化生成 Scharfenberg 式车钩（58 顶点 / 104 三角形）：
  - 颈部圆柱 r=0.125、长 0.56（x 15.00–15.56）
  - 头部箱体 0.42×0.34×0.30（x 15.51–15.93）
  - 锁闭凸台 0.10×0.22×0.18（x 15.91–16.01）
  - 高度统一 z=1.03
- 编码为 TF3 `.msh`（Lua 描述）+ `.blob`（二进制），字节偏移自洽（5280 = 预期值 ✅）
- mdl 的 `transf` 改为单位矩阵（几何已含绝对坐标）

**遗留问题**：鼻锥整流罩打开——官方 `front_body_lod0` 是闭合网格，需要切开口。方案：删除鼻锥前端指定区域的三角形形成洞口，再让车钩从洞口伸出。

### 21. 崩溃修复：索引组长度不一致

**实机崩溃**：
```
Configuration error — Corrupted mesh indices: mesh index out of range.
File: mods/china_standard_emu_dev/content/vehicle/train/cr400af_coupled/msh/front_body_lod0.msh
```

**原因**：切网格后重新编码时，把 **position 的索引复制了 4 份**。

但四组索引指向的是**各自不同的顶点数组**：

| 属性 | 顶点数 | 索引上限 |
|---|---|---|
| position | 3551 | 3550 |
| uv0 | 6594 | 6593 |
| normal | 2605 | 2604 |
| tangent | 7426 | 7425 |

直接复制必然导致 uv/normal/tangent 越界。

**修复**：四组索引各自按同一个 `keep` 掩码切片，并校验每组最大值不超过其数组长度。

**验证**：`check pos: True  uv: True  nrm: True  tan: True`，15272 三角形，blob 611968 字节。

**另一条报错**（创建沙盒时）：
```
Error: Skipping corrupted terrain alignment (create_proposal_data.cpp:2070)
```
与 mod 无关，属地形对齐的独立问题，暂不处理。

### 22. 管线转向：Blender 建模 + 官方编辑器上材质

> **想法来源：桃粉达使**

**新流程**：
```
官方 .msh（二进制网格）
   ↓ 导出
Blender：车钩建模、鼻锥开口切割
   ↓ 导出 FBX 白模
ModelEditor：导入 FBX，挂官方材质参数
   ↓
导出 TF3 .msh
   ↓
打包 mod
```

**素材策略**：
- 第一个 mod 是改造官方车辆 → **复用官方贴图与材质数据**
- 后续原创车型 → 自己制作并导入贴图

**环境现状**：
| 项 | 状态 |
|---|---|
| Blender | **未安装**（需先安装） |
| `model_editor\plugins\FbxImportPlugin.dll` | 存在（2 MB） |
| `model_editor\plugins\libfbxsdk.dll` | 存在（7.8 MB） |
| 插件加载 | 失败，`boost::dll::shared_library::load()` → `system:126`（缺间接依赖） |

**待办**：
1. 安装 Blender
2. 修复 FBX 插件依赖（否则 ModelEditor 无法导入/导出 FBX）
3. 打通 `.msh → Blender` 的导入路径（可能需要写转换脚本或借助 ModelEditor 的导出功能）

### 23. 收尾：安全清理与仓库准备

**安全扫描结果**（对项目内全部文本文件）：
| 内容 | 位置 | 处理 |
|---|---|---|
| Steam ID `478348711` | `devlog.md` ×3 | 已替换为 `<STEAM_ID>` |
| 用户名 `Guoya` | `devlog.md` ×1 | 已替换为 `<USER>` |
| `C:\Users\...` 绝对路径 | `notes\*.txt` ×13 | 整个 `notes/` 排除出仓库 |
| AppID `3493540` | `devlog.md` ×4 | 保留（公开信息，非个人信息） |

**仓库准备**：
- `.gitignore`：排除 `notes/`（本机日志）、`reference/`（官方资源，版权与体积）、`export/*.fbx`（中间产物）
- `README.md`：中英双语，含项目立场、进度表、工具链、许可证、致谢（桃粉达使）

**环境阻塞**：
- 本机**未安装 git**（无 system / portable / IDE 自带）
- 无 GitHub 凭证（无 `.git-credentials`、无 SSH key、无 gh CLI）
- 因此无法从本机直接推送，需先安装 git 并完成认证

### 24. git 就绪与首次提交

**git 安装**（本机原先完全没有）：
- 来源：npmmirror 镜像 `registry.npmmirror.com/-/binary/git-for-windows/`
  （GitHub 直连失败，镜像可达）
- 版本：`PortableGit-2.56.1.2-64-bit`（66.4 MB）
- 位置：`D:\APP\PortableGit\`，免安装、免管理员权限
- 用法：`D:\APP\PortableGit\cmd\git.exe`

**仓库初始化**：
- 分支：`main`
- 首次提交：`d15e427 feat: initialize China Standard EMU Series project`
- 内容：9 个文件 / 877 行
- `.git` 体积：50 KB（`.gitignore` 正确排除了 notes/ 与 reference/）

**推送完成**：2026-12-05，`main` -> `origin/main`（`d15e427`），远端 9 个文件全部就位。认证方式：git 凭证管理器（浏览器授权，未使用 PAT）。

### 下一步

1. 在 GitHub 创建仓库并提供认证（PAT 或 SSH）
2. 推送 `main` 分支
3. 继续打通「官方材质回挂 → 导出 .msh」环节

1. 把车钩几何导出为游戏可用的 `.msh` + `.mdl` 节点（`front_coupler` / `back_coupler`）。
2. 验证 mod 覆盖 base 资源的方式（本地开发 mod 如何加载 / 替换官方 `fuxing_hao`）。
3. 决定车钩的材质与贴图方案（复用 `fuxing_hao.mtl` 还是新建）。
4. 修 `FbxImportPlugin` 或绕开，打通 Blender → TF3 的资产管线。
5. 创建 GitHub 仓库，放入双语 README 与开源声明。

---

### 25. Blender 管线打通（2026-12-05 晚，补记）

- **FBX 插件修复**：ModelEditor 日志报 `Could not load plugin name='FbxImportPlugin' ... system126`。PE 导入表确认插件依赖 `libfbxsdk`、`ICU61`、`MSVCP140` 等，DLL 都在 `model_editor\plugins\`，根因是 ModelEditor 启动时没把插件目录加入 DLL 搜索路径。解决办法：启动前 `$env:PATH = "$game;$game\model_editor\plugins;" + $env:PATH`，未复制/修改任何 DLL；日志确认 `Successfully loaded FbxImportPlugin`。
- **只读解析 → Blender**：`tools/tf3_import_msh.py` 读取官方 `front_body_lod0.msh/.blob` 导入 Blender，导出 `export\fuxing_hao_front_body.fbx`（3551 顶点）。`.msh` 是 Lua 数据表，`.blob` 小端；count/offset 单位是字节，四组索引各指各的属性数组。
- **Blender 脚本建模原型**（已被下面的 E3 套用方案取代，仅留档）：`tools/tf3_build_coupled.py` 先用 bmesh 删面但判据没命中（`cut faces: 0`）；改为重建 mesh 列表后成功 `CUT_FACES 228 / KEPT 15272`，加程序化方块车钩导出 `export\cr400af_coupled.fbx`（3607 顶点 / 15304 面 / 227.1 KB）。渲染图 `reference\renders\coupled_cut_v2.png`。
- 该阶段 mod 内旧的二进制切鼻锥/自造 `sch_coupler` 试验均视为作废（备份在 `notes\mod_backup_before_e3_20261220`）。

### 26. 套用 E3 现成整流罩 + 车钩及开关逻辑（2026-12-20）

**新规定（写入 `AGENTS.md` 与长期记忆）**：本工作区凡涉及建模的操作一律交给专业建模软件（Blender 等），不再直接改游戏二进制数据。`.blob` 仅可只读解析用于预览；写回几何必须经建模软件或原样复制现成资产。

**来源 mod**：`E3 Shinkansen`，modId `6583247`，目录 `K:\TF3Data\mod.io\10640\mods\6583247\content\vehicle\train\e3_neubau_test`（作者 e3_neubau_test_1）。

**逆向结论（E3 怎么做的）**：
- `msh\ew11_klappe_lod0.msh(.blob)` = 闭合状态鼻尖整流罩（1140 顶点，bbox x 12.21..12.72 / y ±1.05 / z 0.57..1.63，两个 submesh）。
- `msh\ew11_klappe_offen_lod0.msh(.blob)` = **开放整流罩 + 伸出的车钩，同一个网格**（3272 顶点，bbox x 11.01..12.61 / y ±1.04 / z 0.61..1.62；submesh0 3516 索引=内衬蓝色，submesh1 23754 索引=罩体+车钩等）。顶视投影可见中央方形车钩头突出。
- E3 头车 `e3nk_11.mdl` 在 lod0/lod1 放了 6 个节点：`FF_1_klappe`(front_forward)、`BB_1_klappe`(back_backward)、`FB_1_klappe`(front_backward)、`BF_1_klappe`(back_forward) 四个闭合罩；`IF_1_klappe_offen`(inner_forward，前向内侧)、`IB_1_klappe_offen`(inner_backward，反向内侧) 两个开放罩+车钩。材质 `mat/e3k_lack_11.mtl`（主漆，贴图在 `mat\tex\`）+ `mat/e3_palette_0.mtl`。
- 开关逻辑来自官方 `base\content\vehicle\train\shared.zip :: shared/transformator_train.script.tl` → `scripts\transformator_util.tl` 的 `addAnimationStatesRailVehicles(side, reversed, transfsOutput)`：
  - `side[1]/side[2]` 表示车辆两端在整列中是否暴露为端部；
  - `front_forward_parts_on`、`back_backward_parts_on` 等只在对应端为外露端且方向匹配时 on；
  - 两端都不外露（联挂后处于整列内部，即重联接口两侧的端车）时才点亮 `inner_forward_parts_on` 或 `inner_backward_parts_on`（取决于朝向）；
  - `has_previous_on/off`、`has_next_on/off` 则是「有没有前/后节车」的独立动画状态，E3 未用它们做这套罩子。
- 这些 `*_parts_on/off.ani` 都是缩放开关（on=单位矩阵，off=3×3 全零把节点缩到不可见）。本 mod 的 `content\vehicle\shared\ani` 里 12 个文件齐全。

**本次改动**：
1. 备份旧 mod → `notes\mod_backup_before_e3_20261220`（464 files）。
2. `mods\china_standard_emu_dev\content\vehicle\train\cr400af_coupled` 清空后从 `reference\official\fuxing_hao` 原样重建（227 files，`front_body_lod0.msh/.blob` 与官方 MD5 一致），保留自定义 `cr400af_coupled.mu.lua`（8 车：front T, m1 T, m2 T, m1 F, m1 T, m2 F, m1 F, front F）与 `strings.json`（CR400AF 重联）。
3. 原样复制 E3 资产进开发 mod（未改一字节）：`msh\ew11_klappe_offen_lod0.msh(.blob)`、`mat\e3k_lack_11.mtl`、`mat\e3_palette_0.mtl`、`mat\tex\` 下 6 张贴图（e3k_lack_11_albedo.dds 约 10.7MB、e3k_lack_11_mga.dds、e3n_white.dds、e3n_flat_normal.dds、e3_palette_farbe.dds、e3_palette_mga.dds）。闭合罩 `ew11_klappe_lod0` 未放入 mod。
4. `tools\apply_e3_cowl.py`：以官方 `fuxing_hao_front.mdl` 为输入，在 lod0、lod1 的 `children` 末尾各插入 `IF_1_klappe_offen`（绑定 `inner_forward_parts_on/off`）与 `IB_1_klappe_offen`（绑定 `inner_backward_parts_on/off`），材质/网格指向上面的 E3 文件；变换 `transf = { 1.15,0,0,0, 0,1.15,0,0, 0,0,1.15,0, 1.94,0,-0.342,1 }`（统一放大 1.15 并平移）。输出行数 977 → 1057。
5. 闭合态不挂 E3 小罩：Fuxing 鼻锥比 E3 罩大，Blender 预览里 E3 闭合罩 0.9 缩放被完全包在官方鼻锥内部、1.08 缩放仅露出一点，因此单组运行时保持官方原鼻锥即可；仅「联挂内侧」显示 E3 开放罩+车钩。

**验证**：
- Blender 只读预览 `tools\preview_e3_cowl.py` 输出在 `notes\e3fit\`：`e3fit_openA_side.png` / `_front.png` / `_topview.png` 显示 E3 开放罩+车钩套在 CR400AF 鼻尖外；`e3fit_closedD/E/F_side.png` 为闭合罩贴合试验（被包住，弃用）。预览中车身纯灰、E3 分色（蓝/橙）只为辨认部件；实际游戏使用 E3 自带贴图（蓝紫/橙涂装，与红神龙涂装不一致，属原型阶段已知问题）。
- 启动游戏（PID 41648，借 Steam 启动），加载存档「新日本」成功；`settings.lua` 的 `activeModsState` 已含 `china_standard_emu_dev`；stdout 中没有指向 `fuxing_hao_front.mdl` / `ew11_klappe_offen` / `e3k_lack_11` / `cr400af` 的错误或被移除记录；出现的 `referenced model not found` 属于 `MJ1989C_787PACK_1` 等其他 mod。
- **尚未验证**：游戏内实际购买/联挂两列 CR400AF 重联，肉眼确认内侧端亮起开放罩+车钩。用户已接手键盘，界面测试暂停。

**下一步**：
1. 在存档中购两列「CR400AF 重联」并挂接，确认仅接口两端出现 E3 开放罩+车钩；单列时不可见。
2. 若尺寸/位置不理想，只调 mdl 的 `transf`（Blender 预览迭代），不动网格。
3. 后续用 Blender 把开放罩换成 CR400AF 自身材质/配色，或制作 Fuxing 专用整流罩开合形态，替代 E3 涂装外观。
4. 将新脚本与文档提交并推送到 GitHub。

---

### 27. 实机确认整套 E3 方案 + 资源库/署名/二代调研（2026-12-20 晚）

**实机反馈**：用户截图确认两列 CR400AF 重联时接口处出现 E3 的蓝紫色开放整流罩+车钩，单列时不可见——`inner_forward_parts_on/off`、`inner_backward_parts_on/off` 套用成功。下一步按用户要求：删掉 E3 整流罩只保留车钩；重建 CR400AF 自己的展开整流罩；调研 TF2。

**新增文档**：
- `docs/通用调用资源库.md`：登记 china-emu.cn（附版权限制：头像有著作权、不接受投稿、不得用于短视频等；仅作技术资料查询入口）、本机工具路径、TF2 官方/工坊路径、TF3 E3 来源、引用署名规则。
- `CREDITS.md`（中英双语）+ `AGENTS.md` 新增规则：使用第三方素材/思路必须署名；仅借鉴思路而自建的几何标 **AI重建 / AI Rebuilt**；TF2 mod 走 Steam 创意工坊（AppID 1066780）。

**TF2 调研结论**：
- 安装 `E:\SteamLibrary\steamapps\common\Transport Fever 2`；工坊 `E:\SteamLibrary\steamapps\workshop\content\1066780\<id>`（416 个条目）。游戏目录 `mods\` 只有官方战役包，不是工坊 mod 位置。
- 官方 `res\models\model.zip` 有早期 `asia\fuxing_hao_front_v2.mdl`（仅车门动画、无车钩/开罩节点）；官方 `mesh.zip` 只有 `lm_68_v2` 等地车零部件。TF2 的朝向相关零件靠节点名约定（如 `FF_`/`IF_`），TF3 则用显式 `animations`。
- 工坊参考 **Fuxing Hao CR400AF-BZ（ID 2844084932，TravelWhale）**：头车 mdl 有 `FHead`(闭合鼻尖罩 .msh 约355顶点) / `FHeadO`(张开后的环形开口罩 .msh 约376顶点) / `coupler.msh`(独立车钩约636顶点)。其脚本/车身有编译字节码与混淆，仅只读观察。将 `FHeadO+coupler` 用 Blender 渲染参考图见 `notes\tf2_ref\renders_v2\`（提示：TF2 该模型文件同样是 uint32 索引，早期按 uint16 读会得到假的花瓣乱面）。
- 其它已勘察：TF2 工坊 2855857829（Gombe，E3/E4，独立 `E3_coupler_fr_lod0.msh` 等，坐标 x -10.225..12.224 是含长拉杆的总成，未取用）、2932814024/2946443355（TravelWhale，带 `OpenedheadF/B`）、2304974291（Johnny005611，旧 CR400AF 无开罩动画）。**未复制 TravelWhale/Gombe 的任何几何或贴图**，仅作造型与分件参考。

**真实参考**：
- 用户相册照片（已存 `notes\ref_real_cowl_photo.jpg` 及裁剪 `_crop.png`/`_zoom.png`）：站台实拍重联 CR400AF，鼻罩张开形成大口，露出深色机械腔、两车车钩与红色手柄。
- Wikimedia Commons：`201805 CR400AF-2053 & 2037 Coupling.jpg`（MNXANL，CC BY-SA 4.0，`notes\web_refs\wikimedia\cr400af_ref_0.jpg`）重联运行；`Couplers of CR400AF-0207 and CR400BF-0503 (20170307100652).jpg`（N509FZ，CC BY-SA 4.0，`cr400af_ref_1.jpg`）车钩正面特写。
- 人民日报/中国铁路 2019-03-11 文章（`notes\web_refs\peopleapp_...`）：CR400BF 开罩实拍与说明。所有外部图片只在 ignored 的 `notes/` 中作研究，不入库不进 mod。

---

### 28. 仅保留 E3 车钩总成（Blender 分离，2026-12-20）

**重要格式校正**：TF3 0.3（以及上述 TF2 工坊模型）的 `.msh` 索引是 **uint32**，不是 uint16。此前按 uint16 解析 E3 开放罩会得到“全部退化三角形”的假拓扑（也解释了早期 Blender 预览里的噪点/错误面）。改为 uint32 后：
- E3 `ew11_klappe_offen_lod0.msh`：3272 顶点，submesh0 586 三角面（e3k_lack_11 涂装材质）、submesh1 3959 三角面（e3_palette_0 材质），合计 144 个连通岛。官方 `front_body_lod0.msh` 同样应为 uint32：23250 索引=7750 三角面，且 position/normal/tangent/uv0 各有独立顶点池与索引流。
- ⚠️ `tools\tf3_import_msh.py`、`tools\tf3_build_coupled.py` 为早期按 uint16 写的探索脚本，结论作废，仅留档；现行脚本已用 uint32。

**Blender 分离**：`tools\e3_extract_coupler_blender.py`（在 Blender 3.6 `--background` 中运行，bmesh 建网格→按顶点邻接连通岛→删除非车钩岛→保存 .blend→导出）：
- 判据：仅保留整体落在中央带 `|y| <= 0.26 m` 的连通岛。结果：保留 **122 岛 / 1636 顶点 / 1976 三角面**，删除 22 岛（701 顶点外罩主壳、蓝色内衬板、侧边饰条、后端圆环等）。
- 输出（全部为 submesh1 的 palette 材质）：开发 mod `msh\e3_coupler_lod0.msh(.blob)`（632 B + 102240 B；uint32 索引；原法线/位置/切线/UV 按顶点重排保留）；`notes\e3_ref\e3_coupler_only.blend`。
- Blender 验证渲染 `notes\e3_ref\renders_coupler\e3coupler_side.png`（素模）与 `notes\e3_ref\renders_coupler_tex\e3coupler_tex_side.png`（调色板贴图）：可见独立拉杆、上方导向托架、钩头和风管/接头，确认为车钩总成，不再带任何紫色细长新干线罩壳。
- `tools\apply_e3_cowl.py` 更新：从官方原版 mdl 生成时只插入 `e3_coupler_inner_fwd` / `e3_coupler_inner_bwd`（后改为同时插入下面复兴号开罩节点），材质只用 `mat/e3_palette_0.mtl`，变换仍 `s=1.15, tx=1.94, tz=-0.342`。
- 从开发 mod 删除：`msh\ew11_klappe_offen_lod0.msh(.blob)`、`mat\e3k_lack_11.mtl`、`mat\tex\e3k_lack_11_albedo.dds`（约10.7MB）、`mat\tex\e3k_lack_11_mga.dds`。保留 E3 palette 材质与 4 张贴图（e3_palette_farbe/mga、e3n_white、e3n_flat_normal）。

---

### 29. 复兴号展开整流罩首版原型（AI重建，2026-12-20）

**性质**：自己动手的 Blender 程序化重建，**AI重建 / AI Rebuilt**，未取任何 mod 的顶点/贴图。造型启发来自 TravelWhale 的 FHeadO（环形开口罩）与用户/维基实拍（鼻尖罩张开露出深色腔与车钩）。**目前是 v0.1 简化原型：官方鼻锥壳前段外扩+前端开口+暗色内衬，并非实车多片连杆花瓣的精确复制。**

**脚本**：`tools\build_fuxing_open_cowl_blender.py`（Blender 3.6）。
- 读取官方 `reference\official\fuxing_hao\msh\front_body_lod0.msh`（7750 面）的四个属性池与索引流，按三角形角点统一属性。
- **外罩（submesh0，材质 `mat/fuxing_hao.mtl`）**：取三角面质心 x≥13.35 且不触及 x≥14.62 的面 → 508 三角面（1524 角点）；沿鼻轴 (y=0, z=0.96) 径向放大 `f=1.02+0.06*t^1.4`，t 从后端 0 到开口端 1，使外罩始终略大于原闭合车身，前端形成椭圆张口。保留官方 UV/法线/切线 → 游戏里直接显示官方红银涂装。
- **深色内衬（submesh1，材质 `mat/fuxing_cowl_cavity.mtl`）**：取质心 x≥13.30 的完整鼻尖壳 924 三角面（2772 角点），径向 `f=0.98+0.062*t^0.8`（后端藏于外罩内、开口处约1.024>原表面、尖端约1.042），遮住后面仍然闭合的官方鼻尖，形成暗色口腔。
- 导出统一顶点池格式 `.msh`（4296 角点顶点，uint32 索引，223392 B blob），同时保存真实 Blender 对象 `.blend`。
- 新材质：`fuxing_cowl_cavity.mtl` 基于 mod 已有的 `e3_palette_0.mtl` 结构，`map_albedo` 指向自绘纯深色 `mat\tex\cowl_cavity_dark.tga`（32×32 RGBA，4140 B），其余使用已有 e3n_white/e3_palette_mga/e3n_flat_normal 贴图。

**产物**：
- `notes\fuxing_ref\fuxing_open_cowl_proto.msh(.blob)`、`fuxing_open_cowl_proto.blend`
- 预览（原闭合车身灰模 + 新开罩 + E3 车钩按 mdl 变换摆放，EEVEE 纯色诊断图）：`notes\fuxing_ref\proto_renders_v4\openproto_side.png` / `_front34.png` / `_top.png`。颜色为诊断色（外罩浅灰、内衬深灰、车钩金属灰），游戏实际是官方红银涂装+深色腔+E3 灰白车钩。早期 v1~v3 因内衬/外罩径向次序与后缘锯齿暴露，均已弃用。
- **已接入开发 mod**（由 `tools\apply_e3_cowl.py` 从官方原版 mdl 重新生成）：
  - `msh\fuxing_open_cowl_lod0.msh(.blob)`、`mat\fuxing_cowl_cavity.mtl`、`mat\tex\cowl_cavity_dark.tga`。
  - `fuxing_hao_front.mdl` 的 lod0/lod1 各新增 `fuxing_open_cowl_inner_fwd`（`inner_forward_parts_on/off`）与 `fuxing_open_cowl_inner_bwd`（`inner_backward_parts_on/off`），identity 变换，materials={official fuxing_hao.mtl, fuxing_cowl_cavity.mtl}。
  - 最终 mdl 校验：4 类节点各出现 2 次（lod0/lod1），花括号 431/431，`ew11_klappe` 旧引用 0。
- **验证状态**：仅完成 Blender 预览和静态校验；我们启动游戏加载时，**用户明确表示“游戏内验证交给我”，因此新原型与 TGA 材质在游戏中的实际加载/着色/开罩外观尚未由 AI 确认**。用户可在游戏中重联查看：预期接口处不再有紫色 E3 罩，只剩 E3 灰白车钩 + 复兴号原涂装外罩围成的深色抽口。

**已知限制/后续**：
1. 首版原型只是环形开口，不是实车多片铰接/四连杆展开造型；下一步在 Blender 中按真实照片进一步细分罩板、加转轴/折边/内部结构。
2. 当前是静态开/关状态切换（沿用 E3 的 `inner_*_parts_on/off` 隐藏显示），无连续开合动画。
3. 外罩仅覆盖鼻尖前段并整体略外扩 2%→8%，后缘是原网格三角边界，可能有轻微接缝；只挂在 head mdl lod0/lod1，lod2 未做。
4. 若 TGA 内衬材质在引擎中不加载，可退回用已验证的 DDS/TGA 或改用现成深色材质。
5. E3 车钩仍是本地原型借用品，正式发布前替换为自建模型或取得原作者授权。

**下一步**：等用户游戏内截图反馈→调整开口尺寸/位置/配色；继续 Blender 细化复兴号展开罩；最后更新 README/CREDITS 状态并推送。

---

### 30. v0.1 实机反馈：仍是“合上的黑鼻头” → v0.2 真正凹入开口（2026-12-20 晚）

**用户实机反馈**：
- 截图 `C:\Users\Guoya\.dsh\attachments\v1\objects\20\20b2de...png` + 录屏 `D:\windows file\Videos\obs录屏\2026-12-20 18-13-10.mp4`（9.43 s，3440×1440 HEVC）。抽帧存于 `notes\tf3_video\`（`t2_full.png`、`t2_crop_interface.png` 等）。
- 实机中车钩与新网格已加载（说明 uint32 统一顶点格式与自绘 TGA 材质都被引擎接受），但两列车鼻尖各变成一个**前凸的深灰/黑色圆钝帽**，在接口处顶在一起，看起来仍然是闭合的，只是把原厂涂装换成了黑鼻头。用户评价：「只差展开的效果，实际还是合上的」。

**根因**：v0.1 是**叠加原型**——原官方闭合车身一直可见，深色内衬做成一个比原鼻锥更大的完整凸穹顶来遮住它。该凸穹顶从开口里鼓出来并盖过外罩唇沿，视觉上必然是闭合鼻头。只要原闭合车身还在后面，遮挡物就不可能后缩。必须改为**整套车身状态切换**。

**真实结构参考再确认**：
- TravelWhale 的 FHeadO 用正确 uint32 重读渲染（`notes\tf2_ref\renders_v2\cr400afbz_HeadO,coupler_side.png` 等）：是一整个带前端开口的环形壳，深色/开口内部凹入，车钩独立伸出。我们先前将其误读为乱面花瓣。
- 用户照片与 Wikimedia 特写显示：开口是大口暗腔，车钩在其后/其中。

**v0.2 Blender 建模**（`tools\build_fuxing_open_body_blender.py`，AI重建）：
- 不再只做叠加鼻尖，而是导出**完整备用车身** `fuxing_open_body_v2.msh(.blob)`：统计 base 6846 + outer 508 = 7354 涂装三角面（22062 角点），暗腔 856 三角面（2568 角点），合计 24630 顶点，blob 1280760 B。
- **连续变形修正**：所有彩色外壳角点只要原位置 x≥13.35 都套用同一个 `outer_point()`（t=clamp((x-13.35)/(14.62-13.35))；径向 `f=1+0.10*t^1.4`；沿 x 略向后拉 `x'=x-0.06*t^1.6`），距边界不足的顶点 t=0 恒等，从而与未变形基体共用位置、不产生裂缝。分类上 base 取质心 x<13.35 的全部三角形（包含 13.30~13.35 带），避免与 liner 分类互斥时漏掉一圈三角形产生锯齿暗缝。
- **暗腔内缩**：liner 只取质心 x≥13.50 的鼻尖三角面，**不再径向鼓出**（IN_SWELL=0），仅沿 x 向车尾压缩：`x'=13.50+(x-13.50)*0.50`，尖端 x 15.348→14.424。删去与 base 重合的后段无效面并避免 z-fighting。暗穹顶最高点退到彩色外罩唇沿之后约 0.2 m，从前方/斜前方看形成有深度的凹入口腔，而不是凸出的黑帽。
- 调参历程（预览 v1→v6 均在 `notes\fuxing_ref_v2\renders_v*`）：v1 后缘裂齿 → 连续变形仍因分类带缺口/liner 半径鼓出而锯齿 → 减小/取消 liner 径向膨胀并把 liner 起点移至13.50 后，**v6 预览干净**：官方涂装浅灰外罩向前外翻成大口，深灰内凹凸腔在后，E3 灰白车钩从腔内向前伸出。预览图为纯色诊断色（真实游戏是官方红银 UV 贴图+近黑腔体+金属灰车钩）。
- v0.1 文件 `fuxing_open_cowl_lod0.msh(.blob)`、节点 `fuxing_open_cowl_inner_fwd/bwd` 已从开发 mod 删除；旧脚本 `build_fuxing_open_cowl_blender.py` 留档但不参与新流程。

**mdl 状态切换（`tools\apply_e3_cowl.py` 重写）**：
- 原始 `front_body` 三个 LOD 节点各加**反向动画映射**：只声明 `inner_forward_parts_on` → `/vehicle/shared/ani/inner_forward_parts_off.ani`（零缩放）和 `inner_backward_parts_on` → `inner_backward_parts_off.ani`。端车时这两个 on 状态都不激活，节点无激活动画→保持原样显示（原厂红银闭合）；成为重联内侧车时对应 on 状态激活→原闭合车身整体缩为 0 隐藏。
- 新增两个备用车身节点 `fuxing_open_body_inner_fwd`（普通 inner_forward on/off）与 `fuxing_open_body_inner_bwd`（普通 inner_backward on/off），在 lod0/lod1/lod2 **三个 LOD 都插入**，identity 变换，materials={official fuxing_hao.mtl, fuxing_cowl_cavity.mtl}，mesh=`msh/fuxing_open_body_lod0.msh`。仅内侧状态显示。
- 车钩节点 `e3_coupler_inner_fwd/bwd` 仍在 lod0/lod1，状态同前。
- 开发 mod 新文件：`msh\fuxing_open_body_lod0.msh`(937 B)+`.blob`(1280760 B)；沿用 `mat\fuxing_cowl_cavity.mtl` + `cowl_cavity_dark.tga`。
- 静态校验：`e3_coupler_inner_fwd/bwd` 各2（lod0/1）；`fuxing_open_body_inner_fwd/bwd` 各3（lod0/1/2）；原始 `front_body` 节点3个均含 inner_forward/backward on→off.ani 反向映射；花括号462/462；`fuxing_open_cowl` 旧引用0。

**验证状态**：Blender v6 纯色诊断预览 `notes\fuxing_ref_v2\renders_v6\openproto_side.png` / `_front34.png` / `_top.png` 显示凹入张口。**实机尚未验证**：由用户接手在游戏中重载 mod 查看（单列仍应为原厂闭合；重联接口应为外翻彩色罩沿+凹入暗腔+E3车钩）。若引擎对“原始 front_body 仅声明 on 键并映射到零动画”的行为与预期有差异，需查看实机截图调整。

**下一步**：用户实机反馈 v0.2；若开口效果成立，再继续在 Blender 里从简化连续外翻升级为更接近实车的分片式罩板/铰链造型，并考虑开合过渡动画；同步更新 README/CREDITS（已先更新为 v0.2 文案）并提交推送。

---

### 31. v0.2 实机确认 + v0.3 收紧连挂间距（2026-12-20 晚）

**实机确认（用户反馈）**：两张实机截图（`C:\Users\Guoya\.dsh\attachments\v1\objects\e2\e2059f4b...png` 原截图、`2c\2c756289...png` 为用户的 PS 修改目标图）显示 v0.2 成功：重联两侧原厂红银涂装鼻罩前段外翻成张开嘴沿，内部是凹入深色腔体，E3 车钩位于接口中间；端车仍闭合原厂。用户评价「效果终于对了」「祝贺我们两个」。v0.2 的动画状态切换（原 front_body 反向 on→zero 隐藏、开罩完整车身替换）与 Blender 导出格式均实机通过。

**新需求**：把两车纵向间距拉近，如图2（用户用 PS 将右侧车整体左移，使两罩沿几乎贴近、车钩结构在中间相接；图2非游戏原图）。

**依据**：TF3 Wiki Model Definition `.mdl` → Metadata → **Extent**：`extent` 是模型用于模拟的尺寸，例如车辆长度，使车钩正确挂接（"dimensions of the model for simulation purposes, e.g. the length for the simulation of vehicles, so the couplers attach properly"）。官方头车 `metadata.extent.bbMax.x = 15.3484` 对应原厂闭合鼻尖；我们的开罩彩罩实际最前到 `x = 14.5344`（由 mod 网格解析得到；暗腔内缩尖端 max x=14.424；E3 车钩按 s=1.15,tx=1.94,tz=-0.342 变换后世界范围 x=14.629..16.44、y±0.299、z0.455..1.268）。官方 extent 比可见罩沿每端多约0.814m；若连挂中心距由两车相对端 extent 相加，则原罩沿间隙=2×(15.3484-14.5344)=1.628m。后部 `bbMin.x=-12.5766` 及中间车 extent 不动，车内编组间距不受影响。

**v0.3 改动**（`tools\apply_e3_cowl.py`）：
- 新增常量 `COUPLING_EXTENT_X = 14.5644`，`tighten_coupling_extent()` 从官方 mdl 精确定位并替换 `metadata.extent.bbMax.x`（原值15.3484只匹配一次）。开发 mod 的 `fuxing_hao_front.mdl` 第710–711行现为 `extent = { bbMax = { 14.5644, 1.66176, 4.18534, }, ... }`；y/z和bbMin及中间车均未动。
- 预计连挂中心距 = 2×14.5644 = 29.1288 m；两罩沿合计跨度 = 2×14.5344 = 29.0688 m → **罩沿间隙约0.06m**（原约1.628m，每车向中心靠拢约0.784m，两车合计缩短约1.568m）。给嘴沿留0.06m余量避免穿模抖动。
- 取舍：单列闭合状态实际鼻尖 x=15.3484，声明 simulation extent 到14.5644 会少计约0.784m/端（总车长约少1.57m，约0.75%），仅影响模拟长度/车钩挂接点，不影响网格显示；`boundingInfo.bbMax.x=37` 足够大仍渲染。若实机发现车长/位置异常可回调该常量。
- 重新生成后校验：mdl 无15.3484残留；相对官方版本 diff 243 insertions/1 deletion（1 deletion 即 extent.x）；花括号仍配对。未修改任何二进制或 Blender 网格。
- **验证状态**：数值推算与静态校验完成；**实机间距效果待用户重载 mod 验证**。若间距还不够近/太近，只需调 `COUPLING_EXTENT_X`（eg. 减到14.5344左右即理论贴合）；也可后续把罩沿/车钩前伸做造型微调。

**下一步**：等用户 v0.3 实机截图；满意后继续细化实车分片式活动罩（铰链/花瓣结构、真正的开合动作）或推进自建车钩替换 E3 借用品；提交推送 v0.3。

---

### 32. v0.3 实机确认 + 阶段收尾与工作区 Token 记录（2026-12-20 晚）

**v0.3 实机确认**：用户截图（`C:\Users\Guoya\.dsh\attachments\v1\objects\dc\dc758e71...png`，1674×811）显示两列 CR400AF 重联后两侧张开的彩罩嘴沿已明显贴近，车钩结构在接口中间相接，间距调整达到参考 PS 图效果；用户回复「可以，同步完开发进度先结束吧」。确认 `metadata.extent.bbMax.x = 14.5644` 对模拟连挂间距生效，v0.3 实机通过。

**已知遗留（暂缓，不阻塞收尾）**：当前接口中间的车钩仍是临时借用 E3 Shinkansen 的灰白总成，其构型/尺寸/材质并非 CR400AF 真车车钩，可能还有套用第三方模型带来的外观或版权问题；用户明确「这个先不着急解决了」。后续正式发布前应改为自建车钩（Blender）或取得原作者授权，并进一步把简化连续外翻罩细化成真实分片铰接式整流罩及开合过渡动画。

**工作区 Token 用量记录**：
- 用户小想法：把本工作区累计使用的总 Token 记录下来并同步上传仓库。
- 数据源：DeepSeek Harness 本地会话投影缓存 `C:\Users\Guoya\.dsh\storages\session_projcache\sessions\session-efe69a5f-650b-4fdc-8b42-1305c3e7a48e.json` → `record.rows.tokenUsage.val.totals`。本工作区 `sessions\` 下只有这一个会话目录（创建于 2026-12-05，含全部历史与压缩续接）。
- 快照时间 **2026-12-20T18:43:42+08:00**，`seq=5024`，会话统计 47 turns / 632 steps / decodeTokens 712814。
- 累计值：
  - `uncachedInputTokens` = 2,645,639（未缓存输入，约0.93%）
  - `cacheReadTokens` = 282,158,208（缓存读取输入，约98.82%）
  - `cacheWriteTokens` = 0
  - `outputTokens` = 712,814（输出，约0.25%）
  - 输入合计 = 284,803,847；**总计 = 285,516,661 tokens（约2.855亿 / 285.52M）**
- 口径：四项算术相加；长会话每步重复上下文导致缓存读取占绝对多数。是 token 统计不是费用账单；快照之后（包括本条日志与收尾回复）的新增用量不计入该快照。
- 产出：`docs\token-usage.md`（中英双语，含表格、口径、英文摘要），README 进度表增加条目并链接。无敏感内容：未记录提示词、凭据或账号信息。

**阶段收尾**：README / CREDITS / AGENTS / devlog / 资源库 / Token 快照全部落盘并推送到 GitHub；游戏内验证由用户完成。下一阶段可继续的方向：自建车钩替换 E3 借用品、分片式复兴号整流罩与开合动画、更多车型/长编组、正式发布许可整理。

---

### 33. 桃粉达使赠车钩模型与 PBR 贴图：仅入库封存（2026-12-20 晚）

**背景**：阶段收尾后，另一位创作者 **桃粉达使**（也是本项目「Blender 建模」思路的最初提出者）提供了自制的车钩建模文件与三张 PBR 贴图，经用户微信转交。用户指示：**先都不着急处理，只是存起来，等以后有时间再加上去。**

**本次只做的动作（封存，未处理）**：
- 从用户提供的源路径原样复制 4 个文件到项目 `reference\third_party\taofendashi_coupler_cg01_2026-12-20\`（`reference/` 已在 `.gitignore`，与官方素材、运行日志一样只留本地，不进公开仓库）。
- 逐文件比对复制前后 SHA-256 完全一致，未打开/解析/转换/改名/改贴图；生成该目录 `INTAKE.md` 封存清单（提供者、收到日期、大小、哈希、状态与初步文件名含义）。

| 文件（原名） | 大小 | SHA-256 | 备注 |
|---|---:|---|---|
| `cg01.fbx` | 113,680 B | `655D8A5B…F9E396` | 车钩建模文件（FBX） |
| `cg_m_r_ao.dds` | 2,796,344 B | `1748D78F…155A7` | 金属粗糙度/AO（Metal-Roughness-AO）贴图 |
| `cg_normal.dds` | 5,592,560 B | `6A8111AB…29019` | 法线贴图 |
| `cg_coior.dds` | 2,796,344 B | `823801B1…7002` | 颜色贴图；保留原作者拼写 `coior` |

（完整哈希见本地 `INTAKE.md` 与 `CREDITS.md`。）

**状态与后续**：全部 **封存未用**——未导入 Blender、未替换 E3 车钩、未改任何 `.msh/.mtl/.mod.json`，游戏 mod 与 v0.3 保持结束时的状态。`CREDITS.md` 新增「2B. 已收到、待后续使用的第三方素材」注明版权归桃粉达使，后续启用时在此署名并在本日志继续记录。等用户有空再做：导入 Blender 检查模型/朝向/尺度 → 合规接入贴图与材质 → 替换临时 E3 车钩并实机验证。
