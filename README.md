# Drawer Box Studio 4.0

**[Download for Windows (64-bit)](https://github.com/SSkin0952/Drawer-Box-Laser-Cut-SVG-Generator/releases/download/v4.0.0/DrawerBoxStudio-4.0.0-Windows-x64.exe) · [下载 Windows 64 位版](https://github.com/SSkin0952/Drawer-Box-Laser-Cut-SVG-Generator/releases/download/v4.0.0/DrawerBoxStudio-4.0.0-Windows-x64.exe)**

[English](#english) · [中文](#中文) · [Releases](https://github.com/SSkin0952/Drawer-Box-Laser-Cut-SVG-Generator/releases)

## English

Design a drawer box for laser cutting. Enter the size, add a picture or a name, and the app draws all eight pieces and arranges them on sheets.

### Make your first box

1. Download the **.exe** above and double-click it. No installer or Python needed. Choose **English** at the top.
2. Try the default box first. For your own project, enter dimensions in millimetres and choose your material, sheet size and screws.
3. Choose **Part 4** for the lid. Drag in a picture or click **+ Text**. Use **Fit** to center it and adjust its size.
4. Switch from **Panel preview** to **Sheet** to see how the pieces fit. Click **Save** to keep an editable **.box** file.
5. Choose **Laser** for individual pieces or **Production** for full sheets. Click **Export** and choose a folder.

### Which files do I use?

| File | Use |
|---|---|
| Preview.svg | Check the design before cutting. |
| ENGRAVE.png | Engrave the picture and text. |
| CUT.svg or CUT_mm.dxf | Cut the outlines and holes. Pick one format. |
| CHANNEL.svg | Review the side grooves separately before machining. |

Read **CHECK.txt** for dimensions. Keep the engraving and cutting files aligned, turn off automatic cropping, and test on scrap first. Use either the individual pieces or the full sheets to avoid cutting twice.

[More settings and examples](code/README.md) · [Original SVG files](SVG_examples/)

### Finished boxes

![Drawer Box 1](images/1.png)
![Drawer Box 2](images/2.png)
![Drawer Box 3](images/3.png)
![Drawer Box 4](images/4.png)

## 中文

输入盒子尺寸，选一张喜欢的图片，或者写上名字。软件会画好 8 块板件，并自动排到板材上。

### 第一次使用

1. 点击顶部的 **Windows 64 位版**，下载后双击 **.exe** 即可运行，无需安装 Python。顶部可以切换语言。
2. 第一次可以保留默认尺寸。制作自己的盒子时，按毫米填写尺寸，选择板材类型、板材规格和螺丝型号。
3. 选择**板件 4**，给盒盖加图案。把图片拖进画布，或点击「＋ 文字」输入名字。点击「适配」即可居中并调整大小。
4. 把「单板预览」切换为「整版排版」，看看每块板放在哪里。点击「保存」，下次打开 **.box** 文件就能继续修改。
5. 单独加工每块板时选「单板加工」，整张板材一起加工时选「整版加工」。点击「导出」，选择保存位置。

### 导出后用哪些文件？

| 文件 | 用途 |
|---|---|
| Preview.svg | 查看整体效果 |
| ENGRAVE.png | 雕刻图片和文字 |
| CUT.svg 或 CUT_mm.dxf | 切外框和孔位，两种格式选一种 |
| CHANNEL.svg | 单独查看侧板斜槽，确认加工方式和深度 |

先看 **CHECK.txt** 核对尺寸。导入时关闭自动裁边，让雕刻图和切割线对齐。先用余料试做。单板和整版只用一套，避免重复切割。

[更多设置与示例](code/README_CN.md) · [原版 SVG 图纸](SVG_examples/)

### 成品展示

![抽屉盒成品1](images/1.png)
![抽屉盒成品2](images/2.png)
![抽屉盒成品3](images/3.png)
![抽屉盒成品4](images/4.png)

## Run from source · 从源码运行

Python 3.10 or 3.11

```bash
cd code
python -m pip install -r requirements.txt
python main.py examples/Starter.box
```

## Original project · 原课程项目

Columbia University · MECEE4606 Digital Manufacturing · Laser Cut Vessel

[Course report / 课程报告](docs/MECEE4606_assignment_report.pdf) · [2-56 square nut / 方形螺母](https://www.mcmaster.com/products/94855a279/) · [2-56 screw / 盘头螺丝](https://www.mcmaster.com/91772A079/)

## Author / 作者

Wei Sun  
M.S. Mechanical Engineering, Columbia University  
ws2782@columbia.edu
