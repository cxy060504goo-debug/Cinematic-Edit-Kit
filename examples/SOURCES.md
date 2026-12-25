# 早期演示素材与调研记录

四支片头的来源、许可说明与重建方法见 [新片头制作记录](OPENINGS.md)。

核对日期为 2026-12-21。这里只用机构发布的无第三方版权标记画面，不包含其音轨、标识片头、网站截屏或第三方商业案例的画面。所有标题、排版、几何动画、声音都是演示设计。原始机构没有参与、赞助或背书。代码的 MIT 许可不代替原素材条款。

| 作品 | 原始画面与署名 | 源片区间 | 使用依据 |
|---|---|---|---|
| Drift | [Jellyfish](https://oceanexplorer.noaa.gov/multimedia/video-playlist-invert-jellyfish/) · NOAA Ocean Exploration, Windows to the Deep 2018 | 12–20 秒 | [NOAA 素材说明](https://oceanexplorer.noaa.gov/about/kit-specs/)，条目署名为 NOAA。跳过片头台标。 |
| Flare | [Solar Flare & CME from January 2012](https://svs.gsfc.nasa.gov/3918/) · NASA Scientific Visualization Studio, SDO/AIA 171. Animator Tom Bridgman, producer Genna Duberstein | 1–9 秒 | [NASA SVS FAQ](https://science.nasa.gov/svs/svs-faq/)，仅画面。标题为设计主题，片段截自观测序列，非耀斑峰值标定。 |
| Jeanne | [Hurricane Jeanne Crashes into Florida](https://svs.gsfc.nasa.gov/3021/) · NASA Scientific Visualization Studio, Aqua / Terra. Animator Stuart A. Snodgrass, scientist Jacques Descloitres | 1.5–9.5 秒 | [NASA SVS FAQ](https://science.nasa.gov/svs/svs-faq/)，仅画面。影像中矩形边界来自原机构的卫星图拼接。橙色标记表示视频进度，不表示风暴位置或时间测量。 |
| Orbit | 自建 Blender 场景 | 8 秒 | 无外部影片或音频 |

## 从参考到试片

以下来自机构项目页的文字介绍。只提取构思，不推定未核实的焦段、帧数或制作方法。

- 海洋纪录片借鉴 [Imaginary Forces 对 Sonic Sea 的介绍](https://imaginaryforces.com/if-30)，以声音引导观众注意海洋环境。自行合成缓慢起音的低频和泛音，避免把声音包装成实录。初版 Drift 的斜体下伸笔画压到副标题，调整主字宽度和两行高度。复核第 49、97、144 帧的文字留白和水母位置。
- 太阳动效参考 [FIELD.IO 的动态识别系统](https://field.io/explorations/real-raw-fast-identity-system)，把影像、动态字体、程序化图形拆成三层。对比 [Territory Studio 的科学界面设计](https://territorystudio.com/project/the-martian/)，仅使用无数值的刻度，不添加虚构读数。初版低采样下小字和细线有锯齿，改用粗体标签、固定滤镜和 8 采样，检查第四秒的鼓点和缩放。
- 气象专题参考 [Pentagram 的 The Scene 动态识别案例](https://www.pentagram.com/work/the-scene)，让简洁标记贯穿栏目。复核源片接触表后确认横片里地形与风暴横跨画面。竖版保留整幅地图，上下放年代、名称与来源，使用单独线性进度标。检查首尾位置和完整地图边界。

[源地址和 SHA-256](sources.json) 用于重建时验证完整性。字体仅在本机渲染时读取，未打包。成片中的英文排版用 Times New Roman Italic、Arial Bold、Arial Narrow Bold、Consolas Bold。在没有这些字体的机器上可通过参数指定合法替代品并重新预览。


## 早期三维实验

Reactor 使用 Flare 的 SDO 片段，Medusa 使用 Drift 的 NOAA 片段，Relief 使用 Jeanne 的卫星片段。对应时段、来源、署名和使用条件与上表一致。三套动画采用原创网格和着色器。机械环、扫描线、伞体脉动和柱高都是视觉创作，不是科学仿真或生物测量。

参考 [FIELD.IO · Spectra-2](https://field.io/work/spectra-2) 公开介绍中的光学雕塑思路，把发光体与遮挡它的机械结构分开。参考 [onformative · Spatial Intervention](https://onformative.com/expertise/spatial-intervention/) 关于感应装置和数据雕塑的介绍，将变化信号分别用在发光表面与几何高度上。参考 [ManvsMachine · Flyknit Lunar3](https://mvsm.com/project/flyknit-lunar3) 的节奏驱动思路，在机械环穿越时使用规律脉冲。以上为概念启发，未引用其影片或模型。
