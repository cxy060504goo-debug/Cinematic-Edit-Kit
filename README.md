# Cinematic Edit Kit

**给正片做三维片头。** 先确定观众要看到的动作或听懂的问题，再研究同类作品，用 Blender 制作特效，按音乐剪入正文。支持全自动剪辑和逐轮共创。

## 01　[致敬经典 · 观看有声片头](examples/tribute.mp4)

[![致敬经典。镜头穿过老照片，金色书法展开，胶卷中出现演练实拍](examples/tribute.webp)](examples/tribute.mp4)

老照片从镜头前掠过，金色书法在光束中展开。镜头沿着胶卷转正，停在演练开始后的第一个动作。1080p · 25 fps · 13.36 秒。

## 02　[太阳磁场 · 科普短片](examples/magnetism.mp4)　18 秒

[![穿过六层机械环进入太阳观测，解读 NASA 磁场模型](examples/magnetism.webp)](examples/magnetism.mp4)

**看不见的太阳磁场，怎样才能画出来？** 相机穿过六层多轴机械环，从太阳极紫外影像切入 NASA 的科普短片。跟着白色弧线和向外伸展的彩线，读懂观测和模型的区别。

## 03　[深海浮生 · 自然纪录片](examples/passage.mp4)　21 秒

[![沿 NOAA 潜次观察水母、章鱼、红虾和岩壁群落](examples/passage.webp)](examples/passage.mp4)

从北美西海岸的海底上方一路看到岩壁。发光纤丝先让出水母的触须，下一潜次切到章鱼眼睛的特写。镜头跟着它游离海床，再转向红虾、海星和海葵。

## 04　[凌空成阵 · 体育集锦](examples/freefall.mp4)　20 秒

[![三维地表展开为真实舱门视角，跳伞队从离机到混合编队](examples/freefall.webp)](examples/freefall.mp4)

9,216 根立柱逐渐排平，显出飞机舱门下方的埃尔帕索。保留现场风声，从队员离机剪到空中会合，再看整支队伍完成混合编队。取自阿米戈航展表演。

The appearance of U.S. Department of War (DoW) visual information does not imply or constitute DoW endorsement.

点击图或片名查看带声音的 1080p 成片。后三支均为 24 fps，首页动图为缩小的无声预览。

[四支案例分镜](examples/programmes.jpg) · [实拍出处与制作记录](examples/PROGRAMMES.md) · [修改经验](skills/cinematic-edit/references/revisions.md) · [Skill 入口](skills/cinematic-edit/SKILL.md)

### 重建片头与正片

在仓库根目录用 Python 3.11 运行。请先查看[来源、字体和渲染环境](examples/PROGRAMMES.md)。默认输出三维片头检查帧，final 会按[剪辑表](skills/cinematic-edit/scripts/openings/story.json)组接正文并添加字幕。

```sh
python -m pip install -r requirements-spatial.txt
python skills/cinematic-edit/scripts/openings/episode.py magnetism jobs/sun-check --download --mode proof
python skills/cinematic-edit/scripts/openings/episode.py passage jobs/ocean --download --mode final
python skills/cinematic-edit/scripts/openings/episode.py freefall jobs/sport --download --mode final
```

重建默认静音。用 `--audio` 指定有权使用、覆盖完整时长的音轨。自备原片可以用 `--source-dir` 代替下载。每次使用新的输出目录。纪念片只公开节选。

<details>
<summary>查看往期片头、三维实验、平面样片与重建命令</summary>

### 上一版自然系列

[恒星之火](examples/helios.mp4) · [深海浮生初版](examples/abyss.mp4) · [风暴之眼](examples/cyclone.mp4) · [重建方法与原始署名](examples/OPENINGS.md)

![三个初版片头](examples/field.webp)

### 三维实验

![早期的机械日核、发光水母和飓风沙盘](examples/spatial.webp)

以下版本保留作技术对照。每支 1280 × 720、24 fps、8 秒。

| 成片 | 三维机制 | 试片发现与修改 | 配置 |
|---|---|---|---|
| [Reactor · 机械日核](examples/reactor.mp4) | 将 NASA 的太阳视频投射至球体，相机穿越六层多轴机械环 | 近景里球体挤出环架，缩小球半径并扩大侧绕，降低光晕保留齿缘高光 | [JSON](examples/reactor.json) |
| [Medusa · 深海脉冲](examples/medusa.mp4) | NOAA 实拍参与伞体着色和远景。程序化曲面、三组触须和悬浮粒子随相机绕行产生视差 | 中段伞顶被截，重新计算轨道距离，增加细触须宽度并压暗背景 | [JSON](examples/medusa.json) |
| [Relief · 风暴沙盘](examples/relief.mp4) | 把飓风卫星影像变成 9,216 根起伏的柱体，形态键更新高度，扫描光随镜头掠过 | 俯视时层次不清，加入低角度离场、明暗分层和外圈刻度。高度只表示画面亮度 | [JSON](examples/relief.json) |

[七支样片关键帧](examples/contact.jpg) · [素材署名、研究与使用依据](examples/SOURCES.md) · [三维制作手册](skills/cinematic-edit/references/spatial.md) · [Skill 入口](skills/cinematic-edit/SKILL.md)

### 早期测试与对照

同一来源分别测试平面设计和空间动画。这样可以判断效果是否来自相机穿行、遮挡和几何变化。

- [Drift · 自然纪录片](examples/ocean.mp4) · 16:9。验证斜体字幕间距、慢速运镜和生物动作留白。
- [Flare · 音乐海报](examples/solar.mp4) · 1:1。验证重音、动态字号与细线采样。
- [Jeanne · 气象专题](examples/atlas.mp4) · 4:5。验证竖版中保留完整地图和进度标记。
- [Orbit · 几何与标题](examples/orbit.mp4) · 原生 Cycles 无声测试。验证文字转场、材质和相机朝向。

### 重建早期实验

早期实验由 Blender 建模、生成形态键和动画，再用 ModernGL 读取 Blender 几何与相机矩阵，计算最终高光、辉光和后期。原生 .blend 可以编辑几何和动画。直接按 F12 的材质和部分触须摆动与发布版有差异。原生渲染需求可沿用 studio 路线，将着色效果改写为 Blender 节点。

推荐使用 Python 3.11 的独立虚拟环境，FFmpeg 需支持 H.264、PNG 和 AAC。以下命令在仓库根目录运行，使用 PowerShell。先看 [原始素材及署名](examples/SOURCES.md)。--download 只获取所选项目的公开源视频并校验 SHA-256，也可用 --source 加本地文件代替。每次使用新的输出目录。

```powershell
python -m pip install -r requirements-spatial.txt
$env:BPY_PYTHON = (python -c "import sys;print(sys.executable)")
python examples/reproduce.py reactor jobs/reactor-check --download --mode proof
python examples/reproduce.py medusa jobs/medusa-v1 --download --mode final
python examples/reproduce.py relief jobs/relief-v1 --download --mode final
```

macOS / Linux 使用 `export BPY_PYTHON="$(command -v python)"`。需可用的 OpenGL 3.3 上下文。脚本输出 render/edit.blend、timeline.json、帧序列和成片。proof 只渲染检查帧。三维样片可用同样方式替换为 ocean、solar、atlas 复现平面版本。默认重建静音，可用 --audio 提供已有授权音轨。要重新生成 README 动图和接触表，运行 `python examples/gallery.py`。


</details>

## 两种使用方式

**全自动**。智能体从简报和素材推断目标，检索同题材案例，记录证据，分解镜头，按需改写 Blender 场景，试渲染后检查并交付。例子如下。

> $cinematic-edit 全自动。用我提供的耳机模型和配乐做 15 秒横屏发布片。先研究表现降噪的高质量广告，给出来源。用光线和表面振动表达环境从嘈杂到安静，最后留两秒看清产品，交付 MP4 和 Blender 工程。

**共创**。每次只问一个关键决定，按用途、方向、节奏、样片与修改逐步推进。中途可切换全自动。

> $cinematic-edit 共创。做一条 30 秒竖屏城市纪录片，主题是夜班交接。配乐已经锁定，先给我两种有出处的视觉方向，等我选好再做镜头测试。

**定向修订**。继承已经确认的内容。

> $cinematic-edit 沿用上版。首镜缩小一点，中间镜头增加侧绕。切换速度、音乐和动作入点都锁住，导出同帧对比和新版。

联网检索、素材判断、连续对话和定制代码由支持这些功能的宿主智能体执行。单独运行脚本会重建指定案例。项目不分发原始私人素材、字体、Blender 或 FFmpeg。

## 安装

1. 将 [skills/cinematic-edit](skills/cinematic-edit) 整个目录复制到 Codex 的 ~/.codex/skills/ 下。使用自定义 CODEX_HOME 时复制到其 skills 子目录。重新打开会话，输入 $cinematic-edit。其他读取 SKILL.md 的宿主可按相应规则安装。
2. 渲染需要 Python 3.10+、[Blender](https://www.blender.org/download/) 和 [FFmpeg](https://ffmpeg.org/download.html)。把可执行文件加入 PATH，或分别设置 BLENDER 和 FFMPEG。也可以为 BPY_PYTHON 指定能导入 bpy 的独立 Python 解释器，版本需与 bpy wheel 匹配。基础流程的 rhythm 命令需要 NumPy，三维示例另见上方依赖。
3. 需要自动调研时，宿主必须允许网页检索。无法联网时使用本地参考并明确说明。默认不把私有素材发送到搜索服务。

从仓库根目录执行以下命令。输出目录必须尚不存在。

```sh
python skills/cinematic-edit/scripts/cut.py check skills/cinematic-edit/assets/demo.json
python skills/cinematic-edit/scripts/cut.py preview skills/cinematic-edit/assets/demo.json jobs/preview-01
python -m unittest discover -s tests -v
```

原始测试环境为 Windows、Python 3.12 驱动脚本、Python 3.11 加 bpy 4.5.3 后台渲染。独立 Blender GUI、其他系统和版本仍需自行验证。为了保留可恢复的帧，脚本会使用额外磁盘。先做短样再渲染全片。建议拉取代码后从新任务目录运行，避免覆盖既有版本。

## 可扩展部分

- [inspect_media.py](skills/cinematic-edit/scripts/inspect_media.py) 输出接触表、媒体信息和同源流标记。
- [cut.py](skills/cinematic-edit/scripts/cut.py) 处理节奏候选、输入检查、时间线、帧序列、渲染调度和合成。可在合成阶段独立重试。
- [stage.py](skills/cinematic-edit/scripts/stage.py) 创建可编辑相机、灯光、材质、摄影棚、动态字和视频平面。针对参考改动具体几何与动画。脚本会重置当前场景，仅在新的后台进程使用。
- [导演手册](skills/cinematic-edit/references/direction.md) 解释共创环节、取段、镜头锁定与验收。新增效果时提交一个无个人素材的最小样例、依赖说明和可检查的验收方法。

## 使用许可

项目代码与文档采用 [MIT](LICENSE)。第三方工具、字体、链接内容和使用者导入的素材各自遵循原许可。公开提交前检查媒体、工程外链、个人路径和密钥。媒体权利与署名见[四支案例](examples/PROGRAMMES.md)、[片头制作记录](examples/OPENINGS.md)和[早期样片来源](examples/SOURCES.md)。
