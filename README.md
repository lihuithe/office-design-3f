# 1 号厂房三楼 · 服装直播基地

在另一台电脑上修改布局，请直接打开 [三楼服装直播基地.blend](三楼建模/三楼服装直播基地.blend)。源文件用 Blender 4.5 LTS 制作，按区域分集合，单位为米。建议先另存一个版本。

![三楼鸟瞰标注](三楼建模/三楼鸟瞰标注.png)

## 下载完整项目

登录有权访问这个私密仓库的 GitHub 账号，并在电脑上安装 GitHub CLI、Git 和 Git LFS。首次设置后可运行下面的命令。

```sh
git lfs install
gh repo clone lihuithe/office-design-3f
cd office-design-3f
git lfs pull
git lfs fsck
```

仓库使用 Git LFS 保存 Blender Python 包的一个大文件。需要全量副本时，请使用上面的克隆方式。

## 文件位置

| 位置 | 内容 |
| --- | --- |
| [三楼建模](三楼建模/) | 可编辑的 Blender 工程、通用 GLB、离线互动网页、PDF 图册及鸟瞰图 |
| 项目根目录 | 原建筑竣工图与三楼风水选址分析 |
| [work/3d](work/3d/) | 模型生成脚本、数据、浏览器代码、渲染文件、测试及本机依赖 |
| [Codex工作区](Codex工作区/) | 本次会话的工作目录快照，含图纸分析过程及当时导出的成品 |

## 修改提示

- 预览请把仓库克隆到本机，用浏览器打开 `三楼建模/三楼互动模型.html`。
- Blender 工程可以单独编辑。手动编辑不会自动更新网页、GLB 或图册。重新执行生成脚本前先备份修改，避免覆盖成品。
- 要改参数化布局，可在 `work/3d` 中修改 `plan.py`，它读取 `parts.json` 并生成 `data.json`。随后可用 `build.py` 重新生成模型，用 `app.js`、`viewer.html` 和 `bundle.sh` 生成互动版。
- `venv`、`runtime` 和 `node_modules` 均保留自原 Mac，含 Apple 芯片二进制文件与本机绝对路径。跨电脑运行脚本时应另建匹配当地系统的环境。原模型环境为 Python 3.11、bpy 4.5.15、NumPy 1.26.4 和 Pillow 13.0.0。图册脚本另用 ReportLab 与 macOS 中文字体。
- 若需自行生成，在 `work/3d` 下设置环境变量 `OUT=../../三楼建模` 和 `PY`（指向新 Python 解释器）。网页构建前使用 Node.js 和 `npm ci` 恢复适用本机的依赖。图册脚本的字体路径和测试脚本的浏览器路径需按本机调整。

本项目为三层空间概念方案，面积按轴线或地面分区估算。施工前需另行复核用途、荷载、消防及机电条件。
