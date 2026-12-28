"""Display strings only. Keep design data and geometry diagnostics language independent."""
from PySide6.QtCore import QLibraryInfo, QTranslator
from PySide6.QtWidgets import QApplication, QLabel, QCheckBox, QPushButton

ZH = {
    'New':'新建', 'Open':'打开', 'Save':'保存', 'Export':'导出',
    'Standard':'预览', 'Laser':'单板加工', 'Production':'整版加工',
    'Width':'宽度', 'Height':'高度', 'Stock thickness':'材料厚度', 'Kerf':'切缝',
    'Sheet width':'板材宽度', 'Sheet height':'板材高度', 'Gap':'间隔',
    'Font size (mm)':'字号 (mm)', 'Scale (%)':'缩放 (%)', 'Offset X':'水平偏移', 'Offset Y':'垂直偏移',
    'Rotation (°)':'旋转 (°)', 'Contrast (%)':'对比度 (%)', 'Threshold (0 off)':'阈值 (0 关闭)',
    '<b>01   Layout</b>   /   mm':'<b>01   结构与排版</b>   /   mm',
    '<b>02   Panel</b>':'<b>02   板件</b>', '<b>03   Layers</b>':'<b>03   图层</b>',
    'Teal   Cut\nRed   Channel\nOrange   Selection':'青色   切割\n红色   斜槽\n橙色   当前选区',
    'Drop images or drag artwork on the panel':'拖入图片或在板件上拖动图层',
    '+ Image':'＋ 图片', '+ Text':'＋ 文字', 'Up ↑':'上移 ↑', 'Down ↓':'下移 ↓', 'Delete ×':'删除 ×',
    'Left':'左对齐', 'Center':'居中', 'Right':'右对齐', 'Visible':'显示', 'Mirror X':'水平镜像',
    'Mirror Y':'垂直镜像', 'Invert':'反色', 'Fit':'适配', 'Your Design':'自定义文字',
    'Panel preview':'单板预览', 'Sheet':'整版排版', 'Part':'板件', 'Text':'文字',
    'Discard unsaved changes?':'放弃未保存的修改？', 'Check':'检查', 'Export anyway?':'仍要导出吗？',
    'Image':'图片', 'Images':'图片', 'Design':'设计文件', 'Export to':'导出到', 'Exported':'已导出',
    'Above recommended dimensions. Check fit.':'超出原建议尺寸，请确认装配。',
    'Language':'语言',
}

# The calculation layer uses these messages to classify failures. Translate at display time.
ISSUES = {
    '重复线段或孔已合并':('重复线段或孔已合并','Duplicate lines or holes merged'),
    '开放线段':('开放线段','Open segments'),
    '轮廓不完整或相交':('轮廓不完整或相交','Incomplete or intersecting contour'),
    '切线超出画布':('切线超出画布','Cut extends beyond canvas'),
    '孔位需检查':('孔位需检查','Check hole positions'),
    '无法补偿 / open contour':('无法补偿，轮廓异常','Cannot compensate invalid contour'),
    '空图层 / empty':('空图层','Empty layer'),
    '图层边框越界或覆盖孔槽 / check bounds':('图层边框越界或覆盖孔槽','Layer exceeds panel or overlaps a hole or slot'),
    '大图 / large image':('大图','Large image'),
    '请先调整 / Fix before production':('请先调整再加工','Fix before production'),
    'Kerf changes topology':('切缝补偿改变了轮廓结构','Kerf changes topology'),
    '300 dpi image exceeds 150 MP':('300 dpi 图像超过 1.5 亿像素','300 dpi image exceeds 150 MP'),
    'Invalid v4 project':('无效的 v4 项目','Invalid v4 project'),
    'Use self-contained static SVG':('请使用不含外部引用的静态 SVG','Use self-contained static SVG'),
    'Invalid or animated SVG':('SVG 无效或含有动画','Invalid or animated SVG'),
    'Maximum 40 megapixels':('图片最多 4000 万像素','Maximum 40 megapixels'),
    ' cannot fit on the selected sheet, even after rotation.':(' 旋转后仍无法放入所选板材。',' cannot fit on the selected sheet, even after rotation.'),
}


def diagnostic(message,lang):
    value=str(message)
    for key,pair in ISSUES.items():
        value=value.replace(key,pair[lang=='en'])
    if lang=='zh' and value.startswith('Part '):
        value='板件 '+value[5:]
    return value


class Language:
    def __init__(self,window):
        self.widgets=[(w,w.text()) for cls in (QLabel,QCheckBox,QPushButton)
                      for w in window.findChildren(cls) if w.text() in ZH]
        self.combos=[(c,[c.itemText(j) for j in range(c.count())])
                     for c in (window.mode,window.align)]
        self.qt=QTranslator(window)
        self.qt.load('qtbase_zh_CN',QLibraryInfo.path(QLibraryInfo.TranslationsPath))
        self.code='en'

    def __call__(self,key):
        return ZH.get(key,key) if self.code=='zh' else key

    def apply(self,code):
        self.code=code
        app=QApplication.instance()
        app.removeTranslator(self.qt)
        if code=='zh':
            app.installTranslator(self.qt)
        for widget,key in self.widgets:
            widget.setText(self(key))
        for combo,keys in self.combos:
            for j,key in enumerate(keys):
                combo.setItemText(j,self(key))

ZH.update({'Material':'板材类型','Sheet size':'板材规格','Screw':'螺丝型号','Custom':'自定义',
           'Edit screw dimensions':'修改螺丝和螺母槽尺寸','Nominal diameter':'公称直径','Hole':'孔径',
           'Length':'螺丝长度','Pocket width':'螺母槽宽','Pocket thickness':'螺母槽厚','Inset':'嵌入深度',
           'Original':'原设计','Design values only. Measure your hardware.':'预设为设计示例，请按实物测量。',
           'Stock too thin for hole. Use thicker stock or a smaller screw.':'孔径相对板厚过大，请加厚板材或减小螺丝规格。',
           'Check screw and pocket dimensions':'请检查螺丝和螺母槽尺寸',
           'Screw too short for stock and nut pocket':'螺丝长度不足以穿过板材和螺母槽',
           'Box too small for this screw':'盒子尺寸太小，请增大尺寸或缩短螺丝',
           'Reduce dimensions or select a larger sheet':'请缩小盒子或选择更大的板材'})
