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
| `.msh` ↔ Blender 管线（自写解析脚本） | ✅ |
| ModelEditor FBX 插件修复 | ✅ |
| 鼻锥开口 + 车钩建模（Blender 脚本化） | ✅ |
| 官方材质回挂 → 导出 `.msh` | 🚧 进行中 |

第一版目标：**CR400AF 重联**——官方头车基础上开口、装车钩、重联可见。

---

## 目录结构 / Layout

```
docs/       开发日志与设计文档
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
- `tools/tf3_import_msh.py` —— 解析 TF3 网格并导入 Blender
- `tools/tf3_build_coupled.py` —— 切鼻锥开口 + 生成车钩 + 导出 FBX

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

- **桃粉达使** —— 提出「Blender 建模 + 官方编辑器上材质」的管线思路
- Urban Games / Transport Fever 3 社区

---

## 声明 / Disclaimer

本项目与 Urban Games、Paradox Interactive、中国国家铁路集团均无隶属关系。
游戏原始资源版权归 Urban Games 所有，仅在本机作学习与兼容性研究使用。
