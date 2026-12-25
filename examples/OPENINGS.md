# 从三维片名进入实拍

四支片头按首页顺序排列。每行从左到右依次为片名、转场、正文第一镜。点击下方片名查看有声成片。

![四组片名、转场和实拍对照](openings.jpg)

## 用了哪些画面

| 成片 | 影像来源与署名 | 剪辑处理 |
|---|---|---|
| [致敬经典](tribute.mp4) | 项目方提供的既有成片节选，公开展示用。原照片、原视频和原配乐未打包，节选不随代码授予再利用许可。 | 保留前 334 帧，25 fps。第 9 秒左右从老照片穿入胶卷，动作开始后截断。演示版另配音乐。 |
| [恒星之火](helios.mp4) | [NASA Goddard · SDO Video Toolkit](https://science.nasa.gov/svs/sdo-video-toolkit/)，SDO/AIA，Solar Ballet，2012 年 12 月 31 日。 | 取 0.90–8.90 秒，1920 × 1080。极紫外观测序列已经过着色和时间压缩。镜筒为设计元素。 |
| [深海浮生](abyss.mp4) | [Beautiful Jelly](https://oceanexplorer.noaa.gov/multimedia/okeanos-explorations-express-ex2301-gallery-media-ex2301-dive03-jelly/)，NOAA Ocean Exploration, 2023 Shakedown + EXPRESS West Coast Exploration，Dive 03，水深 3,591 米。 | 取 11.20–19.20 秒，1280 × 720 放大合成，保留来源角标。水母及其触须来自水下视频，弧形发光纤丝和部分悬浮粒子为特效。 |
| [风暴之眼](cyclone.mp4) | [NASA · 国际空间站外部相机](https://images.nasa.gov/details/jsc2019m000805_Hurricane_Dorian_190901) 记录飓风多里安。[卫星底图](https://science.nasa.gov/earth/earth-observatory/hurricane-dorian-pounds-the-bahamas-145555/) 由 NASA Earth Observatory 的 Lauren Dauphin 制作，使用 NASA EOSDIS/LANCE 和 GIBS/Worldview 的 Aqua MODIS 数据。 | 空间站视频取 47.20–67.20 秒，1280 × 720 放大，旋转 180°，2.5 倍速。前景结合底图亮度、程序化云墙和装饰线，不能用于读取云高、气压或风速。 |

机构影像的使用说明见 [NASA 影像规范](https://www.nasa.gov/nasa-brand-center/images-and-media/)、[SVS FAQ](https://science.nasa.gov/svs/svs-faq/) 和 [NOAA Ocean Exploration 媒体说明](https://oceanexplorer.noaa.gov/about/kit-specs/)。各机构未参与制作或背书。未使用源视频音轨。四段配乐由 OpenAI Sound 为演示生成，未分发独立音频或字体文件。其他用途请核查相应权利。

## 试片与修改

参考 [ManvsMachine 为 BBC One 设计的镜头](https://mvsm.com/project/bbc-one)，用同一光学形状串联包装和实拍。结合 [Imaginary Forces 的机械片头案例](https://imaginaryforces.com/project/transformers-dark-of-the-moon)，在近景用材质细节交代尺度。这里重新设计了运动方向，让观众从标题进入正文。参考作品没有作为合成素材。

- **恒星之火**。同心结构收敛到一支镜筒。用车削槽、刻度、内壁遮挡和铜边掠光表现厚度。首版试片最右侧的字碰到亮边，最终向左收并压低文字背后的曝光。
- **深海浮生**。沿九组空间曲线布置逆光纤丝、分枝和发光点。减小实拍的初始放大，修掉前景硬边。转场后保留触须和真实水中颗粒的相对运动。
- **风暴之眼**。把像柱体的起伏换成 1,216 × 1,216 顶点的连续表面。降低投影高度、打散过圆的风眼边缘。检查风眼位置后改选连续时段，重新对准转场中心，用弧线余光接入地球曲面。

## 在本地重建自然系列

使用 Python 3.11，安装 [渲染依赖](../requirements-spatial.txt)，准备支持 H.264 的 FFmpeg 和 OpenGL 3.3。命令从仓库根目录运行。默认字体目录为 Windows Fonts，使用 STZHONGS.TTF、STSONG.TTF、consola.ttf、arial.ttf。可通过环境变量 CINE_FONTS 指定已授权的本地字体目录，换字体后复查字宽和间距。FFMPEG 可指向程序绝对路径。

```sh
python -m pip install -r requirements-spatial.txt
python skills/cinematic-edit/scripts/openings/rebuild.py helios jobs/sun-proof --download --mode proof
python skills/cinematic-edit/scripts/openings/rebuild.py abyss jobs/sea-final --download --mode final
python skills/cinematic-edit/scripts/openings/rebuild.py cyclone jobs/storm-final --download --mode final
```

每次用新目录。下载范围仅限 [素材清单](../skills/cinematic-edit/scripts/openings/sources.json) 里对应片名的文件，按字节数和 SHA-256 校验。已有原片可将 `--download` 替换为 `--source-dir /path/to/sources`。只校验用 `--mode check`。proof 生成 12 张检查帧，final 导出 8 秒 1080p、24 fps 的视频。重建默认静音，可加 `--audio /path/to/cleared.wav` 使用已获授权音轨的前 8 秒。历史示例的私有素材不参与下载或重建。

### 画面在哪里修改

- [craft.py](../skills/cinematic-edit/scripts/openings/craft.py) 控制文字、倒角、材质、布光和采样。[镜筒](../skills/cinematic-edit/scripts/openings/optic.py)、[纤丝](../skills/cinematic-edit/scripts/openings/reef.py)、[云层](../skills/cinematic-edit/scripts/openings/vortex.py) 分别保存为独立的 .blend 和 16 位 PNG。正式渲染使用 Cycles、AgX、降噪和最高 96 次自适应采样，主体层分别为 3200²、2800²、2880²。默认 CPU，支持 HIP 的设备可选设 CINE_HIP=1。异常退出时工具会尝试用 CPU 重跑出错的建模渲染步骤。
- [finish.py](../skills/cinematic-edit/scripts/openings/finish.py) 负责源片时间、风暴网格、粒子和运动采样。[grade.frag](../skills/cinematic-edit/scripts/openings/grade.frag) 控制动态透视、遮挡、字幕显隐、光效和实拍衔接。合成阶段读取 PNG、云层高度和逐帧视频，通过 ModernGL 实现运动与景深，快速段取 6 个时间样本。单个 .blend 的 F12 只渲染对应素材层。修改后可在输出目录调用 finish.py，参数 0、1、2 依次对应太阳、深海、风暴。重写已有输出需显式加 --force。
- 已发布 MP4 可用 `python examples/showcase.py` 完整解码并更新首页动图和对照图。它会覆盖三张对应预览图。重建环境为 Windows、bpy 4.5.3。其他平台和字体组合尚未验证。
