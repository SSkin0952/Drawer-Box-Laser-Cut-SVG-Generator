import os
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
import tempfile
import unittest
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFontDatabase
from main import Studio, QSettings
import hardware
from design import blank,layer,load
from manufacture import build,export,check

app=QApplication.instance() or QApplication([])
for name in ('arial.ttf','msyh.ttc'):
    path=Path('C:/Windows/Fonts')/name
    if path.exists():
        QFontDatabase.addApplicationFont(str(path))


class StudioTests(unittest.TestCase):
    def test_geometry(self):
        for w,h,t in [(120,100,3),(140,140,4.8),(280,220,4.8)]:
            cfg=dict(blank(),width=w,height=h,thickness=t,kerf=.15)
            panels,sheets=build(cfg)
            self.assertEqual(sum(map(len,sheets)),8)
            self.assertAlmostEqual(panels[3].width_mm,w-t-1.2+.15)
            for p in panels:
                self.assertTrue(all(a[0]==a[-1] for a in p.lines))
                self.assertTrue(all('重复' in s for s in p.issues))
            self.assertEqual(len(panels[-1].slots),2)
            for sheet in sheets:
                from shapely.geometry import box
                rects=[]
                for pos in sheet:
                    a,b=pos.part.width_mm,pos.part.height_mm
                    if pos.rotated:
                        a,b=b,a
                    rect=box(pos.x,pos.y,pos.x+a,pos.y+b)
                    self.assertFalse(any(rect.intersects(r) for r in rects))
                    self.assertTrue(box(0,0,cfg['sheet_w'],cfg['sheet_h']).covers(rect))
                    rects.append(rect)

    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)
            cfg=blank()
            for ext in ('png','jpg','jpeg','webp'):
                path=f/('input.'+ext)
                Image.new('RGB',(32,24),'black').save(path)
                cfg['layers']['4'].append(layer(file=path,scale=30,angle=10))
                path.unlink()
            path=f/'shape.svg'
            path.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="30" height="30"><circle r="10" cx="15" cy="15"/></svg>')
            cfg['layers']['4'].append(layer(file=path,scale=15))
            cfg['layers']['4'].append(layer('Hello\nBox',size=6,y=-32))
            root=export(cfg,f)
            self.assertEqual(cfg,load(root/'design.box'))
            for svg in root.rglob('*.svg'):
                ET.parse(svg)
                self.assertNotIn('<text',svg.read_text())
            self.assertEqual(len(list(root.glob('Part*/CUT_mm.dxf'))),8)
            with Image.open(root/'Part4/ENGRAVE.png') as img:
                self.assertEqual(img.getextrema(),(0,255))
                self.assertEqual(img.mode,'L')
            cfg['layers']['4'][0]['x']=400
            with self.assertRaises(ValueError):
                export(cfg,f)

    def test_presets(self):
        for index,t in enumerate([4.8,3,4,4,5,6]):
            cfg=dict(blank(),hardware=hardware.preset(index),screw=index,thickness=t)
            panels,_=build(cfg)
            self.assertAlmostEqual(panels[0].holes[0][2]*2,cfg['hardware']['hole'])
            self.assertTrue(all('重复' in msg for p in panels for msg in p.issues))
        for t,index in [(3,5),(6,1)]:
            with self.assertRaises(ValueError):
                build(dict(blank(),thickness=t,hardware=hardware.preset(index)))
        with self.assertRaises(ValueError):
            build(dict(blank(),width=280,sheet_w=300,sheet_h=200))
        cfg=dict(blank(),width=320,height=240,sheet_w=600,sheet_h=400)
        self.assertEqual(len(build(cfg)[0]),8)

    def test_languages(self):
        with tempfile.TemporaryDirectory() as folder:
            path=str(Path(folder)/'ui.ini')
            win=Studio(QSettings(path,QSettings.IniFormat))
            win.choose(win.stock,4)
            self.assertFalse(win.panels)
            win.choose(win.screw,5)
            win.choose(win.sheet,2)
            win.add(layer('Test 文本',size=5))
            win.view.setCurrentIndex(1)
            win.mode.setCurrentIndex(1)
            before=json.dumps(win.cfg)
            for j in [1,0,1]:
                win.language.setCurrentIndex(j)
                self.assertEqual(win.parts.currentText(),['板件 4','Part 4'][j])
                self.assertEqual(win.mode.currentText(),['单板加工','Laser'][j])
                self.assertEqual(win.view.currentIndex(),1)
                self.assertEqual(before,json.dumps(win.cfg))
                self.assertTrue(win.dirty)
                out=export(win.cfg,folder,0,win.tr_ui.code)
                self.assertEqual(load(out/'design.box'),win.cfg)
                report=(out/'CHECK.txt').read_text(encoding='utf-8-sig')
                self.assertIn(['板件 4','Part 4'][j],report)
            win.dirty=False
            win.close()
            other=Studio(QSettings(path,QSettings.IniFormat))
            self.assertEqual(other.language.currentIndex(),1)
            other.close()

    def test_gui(self):
        win=Studio()
        win.add(layer('Studio'))
        win.fields['x'].setValue(30)
        win.fit()
        self.assertEqual(win.item['x'],0)
        win.remove()
        self.assertFalse(win.items)
        win.view.setCurrentIndex(1)
        win.grab()
        win.dirty=False
        win.close()


if __name__=='__main__':
    unittest.main()
