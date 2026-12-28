# Parametric Drawer Box Laser-Cut SVG Generator

**Drawer Box Studio v4.0** · [English](#english) · [中文](#中文) · [Course report](docs/MECEE4606_assignment_report.pdf)

<a id="english"></a>

## English

Design a laser-cut drawer box in a desktop editor. Change the stock and hardware, decorate each panel, then export the eight parts individually or nested on sheets. Switch between English and Simplified Chinese without closing a design.

### Quick start

Download the repository and open a terminal in its root. Use Python 3.10 or 3.11 in a virtual environment.

```bash
cd code
python -m pip install -r requirements.txt
python main.py examples/Starter.box
```

Choose **New** for a blank project. The seven original scripts have been replaced by one entry point, [main.py](code/main.py). [Full guide](code/README.md) · [Original SVG examples](SVG_examples/)

### Final Product

The original laser-cut prototypes from the Columbia University MECEE4606 Laser Cut Vessel assignment.

![Drawer Box 1](images/1.png)
![Drawer Box 2](images/2.png)
![Drawer Box 3](images/3.png)
![Drawer Box 4](images/4.png)

Select a panel, drag in a static SVG, PNG, JPEG or WebP file, or add text. Drag to reposition. Fit centers the layer and scales it inside the part. Use the preview selector to review sheet placement. Save a .box file to keep embedded source images and editable text. Install the same fonts when editing on another computer. Exported text becomes paths or pixels. Static SVG artwork is rasterized for engraving. Use trusted files and check the preview for unsupported SVG effects.

### Export

- Standard creates portable preview SVGs, the project and CHECK.txt.
- Laser adds individual CUT.svg and CUT_mm.dxf alternatives plus 300 dpi grayscale ENGRAVE.png for decorated parts.
- Production adds aligned full-sheet SVG cuts and raster engraving. CHANNEL.svg contains separate side-channel strokes. Confirm their intended depth and operation before use.

Use one cut format and one layout only. Never send Preview.svg as a second cut. Keep the full page origin and disable automatic trimming. DXF coordinates use millimetres. Read CHECK.txt and verify dimensions before fabrication.

The original design uses 4.8 mm stock and a 20 mm joint pitch. Start at 120 × 100 mm and 0 kerf. Use your measured full kerf only once. Compensation offsets closed boundaries by half the kerf and reduces hole radii. Open channel strokes are excluded. Unsupported sizes may generate invalid joints. Laser and Production block detected open contours, invalid holes and layer bounding-box conflicts. These checks cannot validate assembly, hardware fit, machine settings or material compatibility. Test on scrap.

### Language and hardware

Use the top selector to switch between English and Simplified Chinese. The local preference persists across sessions. Design content stays unchanged. New CHECK.txt reports follow the UI language. Native file dialogs may follow your OS.

Choose material, available sheet area and screw type independently. Material presets set example thickness only. Edit to match measured stock. Screw presets are starting dimensions, not certified tolerances. Verify hole diameter, screw length, nut pocket width, thickness and inset. Older designs use the original hardware by default.

Try 3 mm plywood with M2 × 8 or 6 mm plywood with M3 × 12. The displayed geometric bounds depend on the other dimension, diagonal lid, square panel, screw channel, kerf and 2 mm sheet margins. The 61 mm design floor remains. The editor checks screw reach and approximately 0.5 mm total stock remaining around a hole. Not every intermediate size yields valid joints. Check all panels and test the fit. Material strength and machine settings are not calculated. Individual 300 dpi images are limited to 150 megapixels.

### Prototype hardware

The drawer-box panels are assembled using standard machine screws and square nuts. The physical prototype uses:

- [Square Nut, 2-56 thread](https://www.mcmaster.com/products/94855a279/)
- [Pan Head Phillips Machine Screw, 2-56 thread](https://www.mcmaster.com/91772A079/)

Check the actual fastener dimensions before choosing a preset. The metric examples are separate from the original 2-56 hardware.

### Course Information

- Course: **MECEE4606 – Digital Manufacturing**
- Institution: **Columbia University**
- Assignment: **Laser Cut Vessel**

---

<a id="中文"></a>

## 中文

Drawer Box Studio v4.0 将旧版七个分件脚本整合为一个桌面应用。用户可以设置板材和五金、为八块板件分别添加图文、预览自动排版，再按单板或整版导出。中英文界面可随时切换。

### 快速启动

下载仓库后，在仓库根目录打开终端。建议使用 Python 3.10 或 3.11 虚拟环境。

```bash
cd code
python -m pip install -r requirements.txt
python main.py examples/Starter.box
```

点击「新建」可以从空白设计开始。[中文使用指南](code/README_CN.md) · [原版 SVG 示例](SVG_examples/)

### 最终成品

以下为原课程项目制作的实物。

![抽屉盒成品1](images/1.png)
![抽屉盒成品2](images/2.png)
![抽屉盒成品3](images/3.png)
![抽屉盒成品4](images/4.png)

### 制作自己的盒子

1. 选择新建，或打开 examples/Starter.box。默认宽 120、高 100、厚 4.8 mm。左侧可调整板材尺寸、间隔和切缝。原设计的接合齿节距为 20 mm，建议先用 20 mm 的整数倍测试。
2. 在左侧选择板件。5A 和 5B 可以分别装饰。把静态 SVG、PNG、JPG、JPEG、WebP 拖进画布，或点右侧图片。每次导入新增一层。SVG 会栅格化，请核查复杂滤镜和字体显示。
3. 用鼠标拖动图层，或输入相对板中心的偏移量。适配会居中并按边界缩放。白色背景会遮盖下层，需要叠图时使用透明图片。阈值为零时保留灰度。旋转、镜像、对比度和反色都可调整。
4. 点文字后可输入多行内容、选择系统字体、字号和对齐。上移将图层移到更前面。保存的 .box 嵌入原图，换电脑编辑仍需安装字体。导出的文字已转路径或像素。
5. 切换画布上方的下拉框查看整张排版。每次导出都会新建时间戳目录。先看 CHECK.txt，核对尺寸和每张板的零件位置。

### 加工文件

- Standard 生成设计文件、检查报告、单板和整版 Preview.svg，仅用于预览。
- Laser 增加单板 CUT.svg、CUT_mm.dxf，以及有图文板件的 300 dpi 灰度 ENGRAVE.png。
- Production 再增加整版切割和雕刻文件。第 6、7 块板红色斜槽单独输出 CHANNEL.svg，保留两条斜边，去掉与外框重合的端边。请确认开槽方式和深度，勿直接按外框切透。

单板与整版只选一种。切割 SVG 和 DXF 二选一。按毫米导入，保留页面原点和空白边缘，关闭自动裁边。导入后按报告核对尺寸和定位。先在余料试刻，最后切外框。

切缝输入实测总宽，默认为零。闭合外框向外补偿一半，内孔相反。不要同时启用设备端补偿。厚度改变会影响齿深和第 4 块板的净宽，螺丝与螺母规格仍固定。原尺寸建议大于 60 且不超过 150 mm。几何检查无法保证实际装配。遇到越界、孔槽冲突或开放轮廓时，先调整图层或尺寸再导出。图层采用矩形边界检查，透明留白也计入。

### 语言和硬件设置

顶部可切换简体中文与 English。程序会在本机记住选择。切换语言不修改设计文字、图层、排版和导出模式。新生成的 CHECK.txt 跟随所选语言，文件名保持一致。系统文件选择器的按钮可能沿用 Windows 语言。

左侧依次选择板材类型、板材规格、螺丝型号。板材类型带入示例厚度，可按实测值修改。板材规格表示实际可用加工区域，支持自定义。螺丝选项是可编辑的设计起点，并非标准公差表。请核对实际孔径、螺杆长度、螺母槽宽厚和嵌入深度。旧 .box 文件继续使用原设计五金参数。

例如可试用 3 mm 胶合板搭配 M2 × 8，或 6 mm 胶合板搭配 M3 × 12。改变尺寸不会自动缩放已有图案。宽高范围分别按另一维当前数值计算，考虑方形板、斜板、切缝和每侧 2 mm 排版边距。最小值为原结构下限 61 mm 与螺杆槽预留长度计算值中的较大者。孔径两侧合计留量不足约 0.5 mm 或螺杆长度不够时需调整。范围内仍需检查接合齿、孔槽及装配。材料类型只带入厚度，不估算承载能力或机器参数。300 dpi 单幅图像上限为 1.5 亿像素。

### 原型装配硬件

原型使用 2-56 螺纹五金。新版公制预设仅供设计参考，请按实测尺寸设置。

- [2-56 螺纹方形螺母](https://www.mcmaster.com/products/94855a279/)
- [2-56 螺纹十字盘头机械螺丝](https://www.mcmaster.com/91772A079/)

### 课程信息

- 课程：**MECEE4606 – Digital Manufacturing（数字制造）**
- 学校：**Columbia University（哥伦比亚大学）**
- 作业：**Laser Cut Vessel**

---

## Author / 作者

Wei Sun  
M.S. Mechanical Engineering, Columbia University  
ws2782@columbia.edu
