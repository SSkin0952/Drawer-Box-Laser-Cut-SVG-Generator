"""Drawer Box Studio 4.0"""
import json
import sys
from pathlib import Path
from PySide6.QtCore import Qt, QPointF, QRectF, QTimer
from PySide6.QtGui import QColor, QPen, QPolygonF, QFont, QPainter
from PySide6.QtWidgets import (
    QApplication, QWidget, QFrame, QLabel, QPushButton, QComboBox, QDoubleSpinBox,
    QFontComboBox, QPlainTextEdit, QCheckBox, QFileDialog, QMessageBox,
    QVBoxLayout, QHBoxLayout, QFormLayout, QScrollArea, QInputDialog)
import hardware
from PySide6.QtWidgets import QDialog,QDialogButtonBox
from language import Language, diagnostic
from PySide6.QtCore import QSettings
from design import blank, layer, load, shape, draw, LIMITS, CONTROLS
from manufacture import build, check, export
from contours import NAMES

HOME=Path(__file__).resolve().parent
LABELS=['Width','Height','Stock thickness','Kerf','Sheet width','Sheet height','Gap',
        'Font size (mm)','Scale (%)','Offset X','Offset Y','Rotation (°)','Contrast (%)','Threshold (0 off)']


class Canvas(QWidget):
    def __init__(self,win):
        super().__init__()
        self.win=win
        self.drag=None
        self.setMinimumSize(360,320)
        self.setAcceptDrops(True)

    def dragEnterEvent(self,e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dropEvent(self,e):
        for url in e.mimeData().urls():
            self.win.import_file(url.toLocalFile())

    def mousePressEvent(self,e):
        win=self.win
        if win.view.currentIndex() or not win.panels:
            return
        pos=(e.position()-self.origin)/self.zoom
        for j in reversed(range(len(win.items))):
            item=win.items[j]
            if item['visible'] and shape(win.current,item)[0].boundingRect().contains(pos):
                win.layers.setCurrentIndex(j)
                self.drag=e.position(),item['x'],item['y']
                return

    def mouseMoveEvent(self,e):
        if self.drag and self.win.item:
            start,x,y=self.drag
            delta=(e.position()-start)/self.zoom
            self.win.fields['x'].setValue(x+delta.x())
            self.win.fields['y'].setValue(y+delta.y())

    def mouseReleaseEvent(self,e):
        self.drag=None

    def paintEvent(self,e):
        q=QPainter(self)
        q.fillRect(self.rect(),QColor('#e5ebef'))
        try:
            self.paint(q)
        finally:
            q.end()

    def paint(self,q):
        win=self.win
        if not win.panels:
            return
        idx=win.view.currentIndex()
        if idx>0:
            w,h=win.cfg['sheet_w'],win.cfg['sheet_h']
            placements=win.sheets[idx-1]
        else:
            w,h=win.current.width_mm,win.current.height_mm
            placements=[None]
        self.zoom=z=min((self.width()-54)/w,(self.height()-70)/h)
        self.origin=QPointF((self.width()-w*z)/2,(self.height()-h*z)/2)
        q.setPen(QColor('#365065'))
        q.drawText(15,22,f'{w:.2f} × {h:.2f} mm')
        q.translate(self.origin)
        q.scale(z,z)
        q.fillRect(QRectF(0,0,w,h),Qt.white)
        q.setRenderHint(QPainter.Antialiasing)
        for place in placements:
            q.save()
            p=place.part if place else win.current
            if place:
                q.translate(place.x,place.y)
                if place.rotated:
                    q.translate(p.height_mm,0)
                    q.rotate(90)
            draw(q,p,win.cfg['layers'][p.name])
            q.setPen(QPen(QColor('#007676'),1.4/z))
            for line in p.lines:
                q.drawPolyline(QPolygonF([QPointF(*a) for a in line]))
            for x,y,r in p.holes:
                q.drawEllipse(QPointF(x,y),r,r)
            q.setPen(QPen(QColor('#d44a33'),1.3/z))
            for line in p.slots:
                q.drawPolyline(QPolygonF([QPointF(*a) for a in line]))
            if not place and win.item and win.item['visible']:
                q.setPen(QPen(QColor('#e69025'),1/z,Qt.DashLine))
                q.drawRect(shape(p,win.item)[0].boundingRect())
            q.restore()


class Studio(QWidget):
    def __init__(self,settings=None):
        super().__init__()
        self.setWindowTitle('Drawer Box Studio   /   4.0')
        self.resize(1230,790)
        self.cfg=blank()
        self.busy=True
        self.dirty=False
        self.panels=[]
        self.fields={}
        self.timer=QTimer(self,singleShot=True,interval=180)
        self.timer.timeout.connect(self.rebuild)
        root=QVBoxLayout(self)
        def row(parent):
            result=QHBoxLayout()
            parent.addLayout(result)
            return result
        def button(parent,title,callback):
            b=QPushButton(title)
            b.clicked.connect(lambda:callback())
            parent.addWidget(b)
            return b
        head=row(root)
        head.addWidget(QLabel('<b>DRAWER BOX</b>   /   STUDIO 4.0'))
        head.addStretch()
        self.settings=settings if settings is not None else QSettings('DrawerBox','Studio')
        self.language=QComboBox()
        self.language.addItems(['简体中文','English'])
        self.language.setCurrentIndex(int(self.settings.value('language','zh')=='en'))
        head.addWidget(self.language)
        button(head,'New',lambda:self.reset(blank()))
        button(head,'Open',self.open_file)
        button(head,'Save',self.save)
        self.mode=QComboBox()
        self.mode.addItems(['Standard','Laser','Production'])
        self.mode.setCurrentIndex(2)
        head.addWidget(self.mode)
        button(head,'Export',self.output).setObjectName('primary')
        body=row(root)
        def sidebar():
            area=QScrollArea()
            area.setWidgetResizable(True)
            area.setFixedWidth(278)
            widget=QWidget()
            area.setWidget(widget)
            body.addWidget(area)
            return QVBoxLayout(widget)
        left=sidebar()
        left.addWidget(QLabel('<b>01   Layout</b>   /   mm'))
        mid=QVBoxLayout()
        body.addLayout(mid,1)
        right=sidebar()
        def fields(parent,settings,offset):
            form=QFormLayout()
            parent.addLayout(form)
            for j,(key,a,b) in enumerate(settings):
                spin=QDoubleSpinBox()
                spin.setRange(a,b)
                spin.setSingleStep(.05 if key in ('kerf','thickness') else 1)
                spin.setKeyboardTracking(False)
                spin.valueChanged.connect(lambda v,k=key:self.change(k,v))
                form.addRow(LABELS[j+offset],spin)
                self.fields[key]=spin
        self.stock,self.sheet,self.screw=QComboBox(),QComboBox(),QComboBox()
        form=QFormLayout()
        left.addLayout(form)
        for key,combo in [('Material',self.stock),('Sheet size',self.sheet),('Screw',self.screw)]:
            form.addRow(key,combo)
            combo.activated.connect(lambda j,c=combo:self.choose(c,j))
        button(left,'Edit screw dimensions',self.edit_hardware)
        self.bounds=QLabel()
        self.bounds.setWordWrap(True)
        left.addWidget(self.bounds)
        fields(left,LIMITS,0)
        left.addWidget(QLabel('<b>02   Panel</b>'))
        self.parts=QComboBox()
        self.parts.addItems(['Part '+n for n in NAMES])
        self.parts.currentIndexChanged.connect(self.switch)
        left.addWidget(self.parts)
        self.status=QLabel()
        self.status.setWordWrap(True)
        left.addWidget(self.status)
        left.addStretch()
        left.addWidget(QLabel('Teal   Cut\nRed   Channel\nOrange   Selection'))
        self.view=QComboBox()
        self.view.currentIndexChanged.connect(lambda:self.canvas.update())
        mid.addWidget(self.view)
        self.canvas=Canvas(self)
        mid.addWidget(self.canvas,1)
        mid.addWidget(QLabel('Drop images or drag artwork on the panel'))
        right.addWidget(QLabel('<b>03   Layers</b>'))
        add=row(right)
        button(add,'+ Image',self.pick)
        button(add,'+ Text',lambda:self.add(layer(self.tr_ui('Your Design'))))
        self.layers=QComboBox()
        self.layers.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.layers.currentIndexChanged.connect(self.sync)
        right.addWidget(self.layers)
        controls=row(right)
        button(controls,'Up ↑',lambda:self.move(1))
        button(controls,'Down ↓',lambda:self.move(-1))
        button(controls,'Delete ×',self.remove)
        self.editor=QWidget()
        right.addWidget(self.editor)
        edit=QVBoxLayout(self.editor)
        edit.setContentsMargins(0,0,0,0)
        self.text=QPlainTextEdit()
        self.text.setFixedHeight(65)
        self.text.textChanged.connect(lambda:self.change('text',self.text.toPlainText()))
        edit.addWidget(self.text)
        self.fonts=QFontComboBox()
        self.fonts.currentFontChanged.connect(lambda f:self.change('font',f.family()))
        edit.addWidget(self.fonts)
        self.align=QComboBox()
        self.align.addItems(['Left','Center','Right'])
        self.align.currentIndexChanged.connect(lambda j:self.change('align',j))
        edit.addWidget(self.align)
        fields(edit,CONTROLS,len(LIMITS))
        self.flags={}
        for key,title in [('visible','Visible'),('flip','Mirror X'),('vertical','Mirror Y'),('invert','Invert')]:
            b=QCheckBox(title)
            b.toggled.connect(lambda v,k=key:self.change(k,v))
            edit.addWidget(b)
            self.flags[key]=b
        buttons=row(edit)
        button(buttons,'Center',self.center)
        button(buttons,'Fit',self.fit)
        right.addStretch()
        self.setStyleSheet("""
        QWidget {font: 13px 'Microsoft YaHei UI';color:#19364c;background:#f8fafb}
        QScrollArea {border:1px solid #d9e2e8}
        QPushButton,QDoubleSpinBox,QComboBox,QPlainTextEdit {background:white;border:1px solid #cad6de;border-radius:5px;padding:5px}
        QPushButton:hover {background:#d9efec}
        QPushButton#primary {background:#006f69;color:white;padding:7px 18px}
        QLabel {padding:4px} QCheckBox {padding:2px}
        """)
        self.tr_ui=Language(self)
        self.language.currentIndexChanged.connect(self.switch_language)
        self.switch_language(self.language.currentIndex(),persist=False)
        self.reset(blank())

    def switch_language(self,index,persist=True):
        code=('zh','en')[index]
        self.tr_ui.apply(code)
        self.sync_presets()
        if persist:
            self.settings.setValue('language',code)
            self.settings.sync()
        self.language.setToolTip(self.tr_ui('Language'))
        for j,n in enumerate(NAMES):
            self.parts.setItemText(j,self.tr_ui('Part')+' '+n)
        for j in range(self.view.count()):
            self.view.setItemText(j,self.tr_ui('Sheet')+' '+str(j) if j else self.tr_ui('Panel preview'))
        for j,item in enumerate(self.items):
            if not item.get('name') and not item['text']:
                self.layers.setItemText(j,str(j+1)+'  '+self.tr_ui('Text'))
        if self.panels:
            self.refresh()
        elif not self.busy:
            self.rebuild()

    def sync_presets(self):
        t=self.tr_ui
        en=t.code=='en'
        sizes=[f'{w:g} × {h:g}' for w,h in hardware.SHEETS]
        pair=(self.cfg['sheet_w'],self.cfg['sheet_h'])
        sheet=hardware.SHEETS.index(pair) if pair in hardware.SHEETS else -1
        stocks=[f'{row[int(en)]} {row[2]:g} mm' for row in hardware.STOCK]
        screws=[t(row[0]) for row in hardware.SCREWS]
        for c,names,j in [(self.stock,stocks,self.cfg['stock']),(self.sheet,sizes,sheet),(self.screw,screws,self.cfg['screw'])]:
            c.clear()
            c.addItems(names+[t('Custom')])
            c.setCurrentIndex(j if j>=0 else len(names))
        self.update_bounds()

    def update_bounds(self):
        low,w,h=hardware.limits(self.cfg)
        if self.tr_ui.code=='zh':
            msg=f'当前几何范围（毫米）\n宽 {low:g}–{w:g}   高 {low:g}–{h:g}'
        else:
            msg=f'Geometric limits (mm)\nW {low:g}–{w:g}   H {low:g}–{h:g}'
        if min(w,h)<low:
            msg=self.tr_ui('Reduce dimensions or select a larger sheet')
        try:
            hardware.validate(self.cfg)
        except ValueError as error:
            msg+='\n'+self.message(error)
        self.bounds.setText(msg)

    def choose(self,c,j):
        if c is self.stock:
            self.cfg['stock']=j if j<len(hardware.STOCK) else -1
            if self.cfg['stock']>=0:
                self.cfg['thickness']=hardware.STOCK[j][2]
        elif c is self.sheet:
            if j>=len(hardware.SHEETS):
                self.fields['sheet_w'].setFocus()
                self.fields['sheet_w'].selectAll()
                return
            self.cfg['sheet_w'],self.cfg['sheet_h']=hardware.SHEETS[j]
        elif j<len(hardware.SCREWS):
            self.cfg.update(screw=j,hardware=hardware.preset(j))
        else:
            self.edit_hardware()
            return
        self.busy=True
        for key in ('sheet_w','sheet_h','thickness'):
            self.fields[key].setValue(self.cfg[key])
        self.busy=False
        self.dirty=True
        self.sync_presets()
        self.rebuild()

    def edit_hardware(self):
        t=self.tr_ui
        dialog=QDialog(self)
        dialog.setWindowTitle(t('Edit screw dimensions')+' (mm)')
        form=QFormLayout(dialog)
        form.addRow(QLabel(t('Design values only. Measure your hardware.')))
        values={}
        for key,label in zip(hardware.KEYS,['Nominal diameter','Hole','Length','Pocket width','Pocket thickness','Inset']):
            field=QDoubleSpinBox()
            field.setDecimals(3)
            field.setRange(.1,16)
            field.setSingleStep(.05)
            field.setValue(self.cfg['hardware'][key])
            form.addRow(t(label),field)
            values[key]=field
        buttons=QDialogButtonBox(QDialogButtonBox.Ok|QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)
        if dialog.exec():
            self.cfg.update(screw=-1,hardware={k:v.value() for k,v in values.items()})
            self.dirty=True
            self.rebuild()
        self.sync_presets()

    def message(self,error):
        if self.tr_ui(str(error))!=str(error):
            return self.tr_ui(str(error))
        if isinstance(error,(json.JSONDecodeError,KeyError,TypeError,UnicodeDecodeError)):
            return '设计文件格式无效' if self.tr_ui.code=='zh' else 'Invalid design file'
        return diagnostic(error,self.tr_ui.code)

    @property
    def items(self):
        return self.cfg['layers'][NAMES[self.parts.currentIndex()]]

    @property
    def current(self):
        return self.panels[self.parts.currentIndex()]

    @property
    def item(self):
        i=self.layers.currentIndex()
        return self.items[i] if 0<=i<len(self.items) else None

    def discard(self):
        return not self.dirty or QMessageBox.question(self,'Studio',self.tr_ui('Discard unsaved changes?'))==QMessageBox.Yes

    def closeEvent(self,event):
        if not self.discard():
            event.ignore()

    def reset(self,cfg):
        if not self.discard():
            return
        self.busy=True
        self.cfg=cfg
        self.sync_presets()
        for k,*_ in LIMITS:
            self.fields[k].setValue(cfg[k])
        self.parts.setCurrentIndex(3)
        self.busy=False
        self.rebuild()
        self.switch()
        self.dirty=False

    def rebuild(self):
        self.timer.stop()
        idx=self.view.currentIndex()
        self.update_bounds()
        self.view.clear()
        self.view.addItem(self.tr_ui('Panel preview'))
        try:
            self.panels,self.sheets=build(self.cfg)
            self.view.addItems([self.tr_ui('Sheet')+' '+str(i+1) for i in range(len(self.sheets))])
            self.view.setCurrentIndex(max(0,min(idx,len(self.sheets))))
            self.refresh()
        except Exception as e:
            self.panels=[]
            self.status.setText('' if self.message(e) in self.bounds.text() else self.message(e))
            self.canvas.update()

    def switch(self,*args,index=0):
        if self.busy:
            return
        self.view.setCurrentIndex(0)
        self.layers.blockSignals(True)
        self.layers.clear()
        self.layers.addItems([str(j+1)+'  '+(i.get('name') or i['text'] or self.tr_ui('Text'))[:24] for j,i in enumerate(self.items)])
        self.layers.setCurrentIndex(min(len(self.items)-1,index))
        self.layers.blockSignals(False)
        self.sync()

    def sync(self,*args):
        self.busy=True
        i=self.item
        self.editor.setVisible(bool(i))
        if i:
            istext=i['text'] is not None
            for widget in (self.text,self.fonts,self.align,self.fields['size']):
                widget.setEnabled(istext)
            for widget in (self.fields['scale'],self.fields['contrast'],self.fields['threshold'],self.flags['invert']):
                widget.setEnabled(not istext)
            self.text.setPlainText(i['text'] or '')
            self.fonts.setCurrentFont(QFont(i['font']))
            self.align.setCurrentIndex(i['align'])
            for k,*_ in CONTROLS:
                self.fields[k].setValue(i[k])
            for k,b in self.flags.items():
                b.setChecked(i[k])
        self.busy=False
        self.refresh()

    def refresh(self):
        if self.panels:
            warnings=check(self.current,self.items)
            n=len(self.sheets)
            count=f'{n} 张板材' if self.tr_ui.code=='zh' else f'{n} sheet'+('s' if n!=1 else '')
            self.status.setText('\n'.join([count]+[self.message(x) for x in warnings]))
        self.canvas.update()

    def change(self,key,value):
        if self.busy:
            return
        self.dirty=True
        if key in self.cfg:
            self.cfg[key]=value
            if key=='thickness':
                self.cfg['stock']=-1
            self.sync_presets()
            self.timer.start()
        elif self.item:
            self.item[key]=value
            if key=='text':
                j=self.layers.currentIndex()
                self.layers.setItemText(j,f'{j+1}  '+(value[:24] or self.tr_ui('Text')))
            self.refresh()

    def center(self):
        for k in ('x','y'):
            self.fields[k].setValue(0)

    def fit(self):
        if not self.panels or not self.item:
            return
        self.center()
        key='size' if self.item['text'] is not None else 'scale'
        ctrl=self.fields[key]
        low,high=ctrl.minimum(),ctrl.maximum()
        for _ in range(15):
            mid=(low+high)/2
            rect=shape(self.current,dict(self.item,**{key:mid}))[0].boundingRect()
            from shapely.geometry import box
            if self.current.solid.covers(box(*rect.adjusted(-1,-1,1,1).getCoords())):
                low=mid
            else:
                high=mid
        ctrl.setValue(int(low*100)/100)

    def move(self,delta):
        i=self.layers.currentIndex()
        if self.item and 0<=i+delta<len(self.items):
            self.items.insert(i+delta,self.items.pop(i))
            self.dirty=True
            self.switch(index=i+delta)

    def remove(self):
        if self.item:
            self.items.pop(self.layers.currentIndex())
            self.dirty=True
            self.switch()

    def add(self,item):
        self.items.append(item)
        self.dirty=True
        self.switch(index=len(self.items)-1)

    def pick(self):
        for file in QFileDialog.getOpenFileNames(self,self.tr_ui('Image'),'',self.tr_ui('Images')+' (*.svg *.png *.jpg *.jpeg *.webp)')[0]:
            self.import_file(file)

    def import_file(self,file):
        try:
            self.add(layer(file=file))
        except Exception as e:
            QMessageBox.warning(self,self.tr_ui('Image'),self.message(e))

    def open_file(self):
        file=QFileDialog.getOpenFileName(self,self.tr_ui('Open'),str(HOME/'examples'),self.tr_ui('Design')+' (*.box)')[0]
        if file:
            try:
                self.reset(load(file))
            except Exception as e:
                QMessageBox.warning(self,self.tr_ui('Open'),self.message(e))

    def save(self):
        file=QFileDialog.getSaveFileName(self,self.tr_ui('Save'),'Design.box',self.tr_ui('Design')+' (*.box)')[0]
        if file:
            try:
                Path(file).with_suffix('.box').write_text(json.dumps(self.cfg,ensure_ascii=False),encoding='utf8')
                self.dirty=False
            except Exception as e:
                QMessageBox.warning(self,self.tr_ui('Save'),self.message(e))

    def output(self):
        self.rebuild()
        if not self.panels:
            QMessageBox.warning(self,self.tr_ui('Export'),self.status.text() or self.bounds.text())
            return
        notes=[]
        for p in self.panels:
            for issue in check(p,self.cfg['layers'][p.name]):
                if '重复' not in issue:
                    notes.append(f'{p.name}  {self.message(issue)}')
        if self.mode.currentIndex()==0 and notes and QMessageBox.question(self,self.tr_ui('Check'),'\n'.join(notes)+'\n'+self.tr_ui('Export anyway?'))!=QMessageBox.Yes:
            return
        folder=QFileDialog.getExistingDirectory(self,self.tr_ui('Export to'))
        if folder:
            try:
                QApplication.setOverrideCursor(Qt.WaitCursor)
                try:
                    path=export(self.cfg,folder,self.mode.currentIndex(),self.tr_ui.code)
                finally:
                    QApplication.restoreOverrideCursor()
                QMessageBox.information(self,self.tr_ui('Exported'),str(path))
            except Exception as e:
                QMessageBox.warning(self,self.tr_ui('Export'),self.message(e))


def smoke_test(app):
    """Exercise the bundled editor and exporters without opening a visible window."""
    from tempfile import TemporaryDirectory
    from PIL import Image
    with TemporaryDirectory() as folder:
        win=Studio(QSettings(str(Path(folder)/'test.ini'),QSettings.IniFormat))
        win.reset(load(HOME/'examples'/'Starter.box'))
        for index in (1,0):
            win.language.setCurrentIndex(index)
            app.processEvents()
            assert not win.grab().isNull()
        image=Path(folder)/'input.png'
        Image.new('RGB',(48,48),'black').save(image)
        win.add(layer(file=image,scale=10))
        out=export(win.cfg,folder,2,win.tr_ui.code)
        assert len(list(out.glob('Part*/CUT_mm.dxf')))==8
        assert (out/'Part4'/'ENGRAVE.png').is_file()
        assert load(out/'design.box')==win.cfg
        win.dirty=False
        win.close()


if __name__=='__main__':
    app=QApplication(sys.argv)
    if sys.argv[1:]==['--self-test']:
        smoke_test(app)
        sys.exit(0)
    win=Studio()
    if len(sys.argv)>1:
        win.reset(load(sys.argv[1]))
    win.show()
    sys.exit(app.exec())
