# 1 号厂房三楼 · 服装直播基地

在另一台电脑上修改布局，请直接打开 [三楼服装直播基地.blend](三楼建模/三楼服装直播基地.blend)。源文件用 Blender 4.5 LTS 制作，按区域分集合，单位为米。建议先另存一个版本。

![三楼鸟瞰标注](三楼建模/三楼鸟瞰标注.png)

## 工业风装修与选址说明

当前采用 A 方案。墙面与梁柱做暖灰色无缝微水泥，选款区、接待室和休息区的砖红色背景换成错缝铺贴的哑光长条陶砖。外露钢架用深灰哑光涂层，风管为拉丝金属。原有木色、皮革、墨绿软装及灯光保持不变。

- 在线预览有 [第一人称漫游](http://office-design.qitingai.com/) 和 [整层 3D 模型](http://office-design.qitingai.com/model/) 两种模式。首页点地面行走，拖动画面转头。点「看设计」可浏览全部 37 张效果图。
- 离线版可打开 [第一人称漫游](三楼建模/三楼第一人称漫游.html) 或 [整层 3D 模型与 37 个室内视角](三楼建模/三楼互动模型-37视角.html)。原有 [17 视角互动版](三楼建模/三楼互动模型.html) 仍单独保留。在整层模型的「室内效果图」中可用左右方向键翻页。页面包含图片和预览贴图，可离线使用。「灯具管线」用于查看顶部布置。
- 点「选址与朝向」或第 03 个视角，切换老板办公室和财务室。图上箭头分别表示主座朝向和财务入口路线。传统解释沿用 [项目风水选址分析](三楼风水选址分析.pdf)，方向按图纸近似表示。窗外景色使用环境贴图，仅作采光展示。
- [图册](三楼建模/三楼平面与建模图册.pdf)第 1 至 4 页为整层与南侧设计，第 5 至 6 页为选址说明，第 7 页为材质样板，第 8 至 42 页为其他室内效果。第 43 页的俯视图和机位索引可以跳转到全部 37 张室内图，第 44 页为整层剖视，第 45 至 52 页分别展示老板办公室、财务室、直播间、经理室 A 和 B、拍摄间、员工茶水台和员工休息区的三视图和轴测图。
- Blender 工程打包了纹理和环境图。为便于从上方编辑，视口默认隐藏顶板、管线和灯具，按 Alt/Option + H 可显示。F12 默认渲染老板办公室，相机 01 至 08 为俯视，09 至 45 为室内视角。GLB 采用开顶展示，包含灯具几何、基础色与法线贴图，新饰面带金属度与粗糙度贴图。全部材质与灯光请用 Blender 查看。交互网页使用简化材质。
- 明装风管、照明点位、装饰构造及窗外环境为概念表现。照度、管线走向与检修空间需要现场复核。

## 北侧管理区

- 楼梯西侧从西向东依次为老板办公室、[财务室](http://office-design.qitingai.com/#finance)、[经理室 A](http://office-design.qitingai.com/#manager)。三间各约 60.8 ㎡，面向走廊的一侧齐平。
- 财务室设两组四人桌，保留交单屏风及南侧入口，票据柜移至东墙。经理室 A 北侧办公、西侧会客，南侧独立开门。
- [经理室 B](http://office-design.qitingai.com/#managerB)位于楼梯东侧、会议室西侧，约 43.7 ㎡。保留东北侧卫生间。

## 南侧拍摄间与员工配套

打开互动模型后按 `9` 查看南侧，或从视角列表选择房间。[图册第 4 页](三楼建模/三楼平面与建模图册.pdf#page=4) 标出了餐位、入口与排水位置。Blender 中对应的相机为 07 和 08。

- [拍摄间](http://office-design.qitingai.com/#studio)向东并入原东南卫生间，与员工休息区之间为直墙。矩形场地约 24 × 7.8 m，共 187.2 ㎡。北墙保留 2.6 m 双扇门，中间留空。
- [东端湿景位](http://office-design.qitingai.com/#water)约 3.4 × 4.2 m，示意 2.8 m 线性地漏、洗头盆排水口和冷热水接口。模型不含固定洗头盆、浴室布景或实际接管路线。
- [员工休息区](http://office-design.qitingai.com/#lounge)整合东北侧 4 × 3 m 空间后为 13.5 × 7.8 m，共 105.3 ㎡。西侧布置沙发和储物柜，东墙设置软包卡座。[用餐区](http://office-design.qitingai.com/#dining)设两桌共 12 席，北墙布置冰箱、清洗水槽、电热台及两台微波炉。两扇门之间设 [员工茶水台](http://office-design.qitingai.com/#tea)，台面长 2.68 m，配水槽、咖啡机和直饮机。西端留出约 2.5 m 宽的轴线通道通往 08 号直播间。

面积按轴线估算，未扣墙柱。方案按相关隔墙可拆绘制，原图档和 `parts.json` 保留原状。实施前需要复核墙体、剩余厕位、上下水接驳位置与标高、防水、通风及用电容量。

## 下载完整项目

安装 Git 和 Git LFS 后，可使用以下命令下载完整项目。使用 GitHub CLI 且已登录时，也可以用 `gh repo clone lihuithe/office-design-3f` 代替第二行。

```sh
git lfs install
git clone https://github.com/lihuithe/office-design-3f.git
cd office-design-3f
git lfs pull
git lfs fsck
```

仓库使用 Git LFS 保存 Blender 工程、GLB 模型、图集压缩包和 Blender Python 包中的大型文件。需要全量副本时，请使用上面的克隆方式。

## 文件位置

| 位置 | 内容 |
| --- | --- |
| [三楼建模](三楼建模/) | 可编辑的 Blender 工程、通用 GLB、离线互动网页、PDF 图册及鸟瞰图 |
| [南北调整总览](三楼建模/南北调整总览.pdf) | 财务室、经理室 A 和 B、员工茶水台与南侧布局 |
| [交付资料](三楼建模/交付资料/) | 室内效果图及三维视图压缩包、机位索引、材质对比与漫游预览 |
| [静态网站](三楼建模/site/) | 第一人称漫游与整层模型，使用此目录作为网站根目录 |
| 项目根目录 | 原建筑竣工图与三楼风水选址分析 |
| [work/3d](work/3d/) | 模型生成脚本、数据、浏览器代码、渲染文件、测试及本机依赖 |
| [Codex工作区](Codex工作区/) | 本次会话的工作目录快照，含图纸分析过程及当时导出的成品 |

## 修改提示

- 离线预览请把仓库克隆到本机，用浏览器打开 `三楼建模/三楼互动模型-37视角.html` 或 `三楼建模/三楼第一人称漫游.html`。
- Blender 工程可以单独编辑。手动编辑不会自动更新网页、GLB 或图册。重新执行生成脚本前先备份修改，避免覆盖成品。
- 要改参数化布局，可在 `work/3d` 中修改 `plan.py`，它读取 `parts.json` 并生成 `data.json`。随后可用 `build.py` 重新生成模型，用 `app.js`、`viewer.html` 和 `bundle.sh` 生成互动版。
- `venv`、`runtime` 和 `node_modules` 均保留自原 Mac，含 Apple 芯片二进制文件与本机绝对路径。跨电脑运行脚本时应另建匹配当地系统的环境。原模型环境为 Python 3.11、bpy 4.5.15、NumPy 1.26.4 和 Pillow 13.0.0。图册脚本另用 ReportLab 与 macOS 中文字体。
- 若需自行生成，在 `work/3d` 下设置环境变量 `OUT=../../三楼建模` 和 `PY`（指向新 Python 解释器）。网页构建前使用 Node.js 和 `npm ci` 恢复适用本机的依赖。图册脚本的字体路径和测试脚本的浏览器路径需按本机调整。

本项目为三层空间概念方案，面积按轴线或地面分区估算。施工前需另行复核用途、荷载、消防及机电条件。

## 重新生成装修版

本机在仓库外配置 Python 3.11 和 bpy 4.5.15。以下命令在 `work/3d` 执行，先将 `PY` 指向新环境的 Python，将 `OUT` 设为空白输出目录的绝对路径，避免覆盖编辑过的工程。

```sh
mkdir -p "$OUT"
"$PY" finish_maps.py  # 已附生成的表面贴图，仅重新制备时需要执行
"$PY" plan.py
"$PY" audit.py
"$PY" build.py
"$PY" verify3d.py
METAL=1 SAMPLES=7 "$PY" render3d.py 1 2 3 4 5 6 7 8
RES=1536 SAMPLES=24 "$PY" interior.py {9..45}
SAMPLES=13 "$PY" orthos.py
sh bundle.sh
WALK_OUT="$OUT" "$PY" walk/build.py
"$PY" site_build.py "$OUT/site"
"$PY" sheets.py
"$PY" summary.py
"$PY" poster.py
pdftoppm -png -singlefile -r 126 poster.pdf "$OUT/三楼鸟瞰标注"
```

`perspectives.py` 保存追加的 20 个机位和图注。`orthos.py` 从场景生成整层俯视、剖视和八个空间的四向对照图，共 37 张。`site_build.py` 生成双视图静态网站，需在域名根目录使用。网站包只含两个网页、效果图及预览图，离线 HTML 仍自带全部资源。

`fitout.py` 在基础布局上生成装修、设备与灯光。`finishes.py` 控制贴图平铺、材质与相机。`verify3d.py` 负责开顶 GLB 导出与回读。若不使用 Apple GPU，可设置 `METAL=0`。图册使用 macOS 字体，鸟瞰图转换使用 Poppler。

微水泥、陶砖、地面、钢架和拉丝金属由 `finish_maps.py` 生成。其余扫描材质和室外环境来自 [Poly Haven](https://polyhaven.com/license) 的 CC0 素材，见 [素材清单](work/3d/textures/README.md)。
