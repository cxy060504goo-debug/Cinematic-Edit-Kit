# 四支案例中的剪辑决定

![依次为片名、转场、正片与动作结果](programmes.jpg)

## 从正文倒推片头

| 类型 | 正文要回答的问题 | 特效与剪辑的关系 |
|---|---|---|
| [纪念片](tribute.mp4) | 老照片中的人物如何动起来？ | 老照片、书法和胶卷引出演练。沿用既有成片前 334 帧的展示版，未重剪。私有素材不随仓库分发，详见[原说明](OPENINGS.md)。 |
| [科普短片](magnetism.mp4) | 如何画出肉眼看不见的磁场？ | 恢复[多轴机械环原型](reactor.mp4)的六层空间布局。沿太阳圆盘推进，先看观测，再看模型的整体及局部。黄铜刻度是装饰。 |
| [自然纪录片](passage.mp4) | 水层、泥沙与岩壁上，各有什么生命？ | 保留纤丝和水母之间的形状呼应。缩小前段实拍放大倍数，移动高光。章鱼眼部特写后跟随它远离，再切到底栖生物。 |
| [体育集锦](freefall.mp4) | 离开舱门后怎样在空中成阵？ | 延续[立柱沙盘](relief.mp4)的起伏构造，将平面改为 128 × 72，以本场航拍构成表面。运动段分离机、会合与成阵，现场风声衔接机内外。 |

设计参考包括 [ManvsMachine 的 BBC One 项目](https://mvsm.com/project/bbc-one)使用同一光学形状贯穿包装和纪实镜头的思路，以及 [ESPN 体育识别项目](https://mvsm.com/project/monday-night-football)中三维动画与赛事字体配合的方法。案例为独立制作，参考视频没有被剪入成片。

## 机构影像与署名

- **太阳磁场**。原型沿用 [NASA SDO/AIA 171 Å 观测](https://svs.gsfc.nasa.gov/3918/)，NASA Scientific Visualization Studio，Tom Bridgman、Genna Duberstein。前景播放源片第 1 秒起的日面，另做暖色处理。第 8.12 至 9.16 秒切入 [NASA 科普短片 The Dynamic Solar Magnetic Field – Narrated](https://svs.gsfc.nasa.gov/12104/) 中的 PFSS 模型，所见为源片约 20.92 至 30.80 秒。可视化由 Tom Bridgman 制作，科学顾问 Marc L. DeRosa、Holly Gilbert，制片 Genna Duberstein。画面为不同时间的资料，转场按构图匹配。磁力线是模型计算结果。颜色解释根据 [NASA 的开放和闭合磁力线说明](https://svs.gsfc.nasa.gov/4623/)。原片讲解及音乐未使用。画面遵循 [NASA 媒体说明](https://www.nasa.gov/nasa-brand-center/images-and-media/)。
- **深海浮生**。NOAA Ocean Exploration, 2023 Shakedown + EXPRESS West Coast Exploration。前 7.75 秒使用 [Dive 03 水母](https://oceanexplorer.noaa.gov/multimedia/okeanos-explorations-express-ex2301-gallery-media-ex2301-dive03-jelly/) 11.20 秒起的部分。随后使用 [Dive 04 第二段章鱼影像](https://oceanexplorer.noaa.gov/expedition-feature/okeanos-express-ex2301-features-eight-octopus/) 22.36 至 27.61 秒。末两镜取自 [EX2301 航次纪录片 The Cascadia Margin](https://oceanexplorer.noaa.gov/expedition/ex2301/)，分别从 35.08 和 53.31 秒开始。潜次和水深仅用于有对应记录的镜头。纤丝、部分粒子与水下环境声是设计效果。[NOAA 素材说明](https://oceanexplorer.noaa.gov/about/kit-specs/)。
- **凌空成阵**。2026 年 10 月 25 日美国得州埃尔帕索阿米戈航展。[Golden Knights Execute Hybrid Formation at Amigo Airshow](https://www.dvidshub.net/video/1027516/golden-knights-execute-hybrid-formation-amigo-airshow)，DVIDS，U.S. Army Parachute Team，页面署名 Frank Strumila，拍摄署名 U.S. Army Staff Sgt. Nick Orozco。以约 19.25 秒起的舱门视角建立立柱画面。随后沿同次表演原片顺序选取五段。航展现场的风声来自同一视频。立柱高度仅为动效。参见 [DVIDS 使用说明](https://www.dvidshub.net/about/copyright) 和[首页声明](../README.md)。

以上机构未为本项目背书。示例为剪辑教学与作品展示。配乐、机械和水下音效由 OpenAI Sound 为这次剪辑生成。字幕为独立撰写的中文解说。原片中的音乐均未采用。代码许可不涵盖独立的媒体权利。

## 渲染与剪辑

- 使用 Python 3.11、[依赖版本](../requirements-spatial.txt)、支持 H.264 的 FFmpeg、OpenGL 3.3。默认读取 Windows Fonts 中的 STZHONGS.TTF、STSONG.TTF、msyhbd.ttc、bahnschrift.ttf、arial.ttf。可设 CINE_FONTS 和 FFMPEG。请按字体许可使用。重建脚本在 Windows 后台 bpy 环境测试。
- [episode.py](../skills/cinematic-edit/scripts/openings/episode.py) 读取[下载地址、大小与校验值](../skills/cinematic-edit/scripts/openings/episode_sources.json)，下载指定主题的影像。也可用同名本地文件。check 只验证输入，proof 检查开场，final 生成完整 MP4。三条命令见[首页](../README.md)。
- [cards.py](../skills/cinematic-edit/scripts/openings/cards.py) 与 [craft.py](../skills/cinematic-edit/scripts/openings/craft.py) 构建立体字，正式版在 Blender Cycles 中使用 AgX、16 位透明层及最高 96 次自适应采样。深海纤丝沿用 [reef.py](../skills/cinematic-edit/scripts/openings/reef.py)。[rig.py](../skills/cinematic-edit/scripts/openings/rig.py) 保存多轴环或起伏立柱的 .blend 和几何与相机缓存。[camera.py](../skills/cinematic-edit/scripts/openings/camera.py) 在 ModernGL 里执行金属着色、动态贴图、视角投影和运动采样。太阳使用真实日面视频投影，工程里的球体只指示尺寸。体育立柱的动态波和展开效果在着色器里计算。单独打开 .blend 无法输出完整合成。
- [story.json](../skills/cinematic-edit/scripts/openings/story.json) 保存每段的源文件、起点秒数、时长、标识和字幕时间。[assemble.py](../skills/cinematic-edit/scripts/openings/assemble.py) 以 24 fps 逐镜解码和组接。时间单位是秒。片头中间文件依次为 orrery.mp4、pelagic.mp4、riser.mp4。可以在任务目录中只修改剪辑表后重新合成，保留原版本。外部配乐用 --audio 指定，旧输出需加 --force 才会覆盖。
- 输出均为 1920 × 1080。原始太阳圆盘为 720 × 720，磁场专题和海洋素材为 1280 × 720，跳伞视频为 1920 × 1080。前两支有放大处理。可用 `python examples/screening.py` 解码四片，核对时长、帧数、运动和音频，重新导出预览。

[历次修改提炼出的剪辑准则](../skills/cinematic-edit/references/revisions.md)
