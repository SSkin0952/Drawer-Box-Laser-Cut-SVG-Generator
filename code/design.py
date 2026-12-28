"""Self-contained design files and millimetre-based artwork."""
import hardware
import base64
import io
import json
import re
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageOps, ImageEnhance, ImageQt
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QImage, QPainterPath, QFont, QTransform
from PySide6.QtSvg import QSvgRenderer
from contours import NAMES


def blank():
    return dict(**hardware.defaults(),version=4,width=120,height=100,thickness=4.8,kerf=0,
                sheet_w=457.2,sheet_h=304.8,gap=2,layers={n:[] for n in NAMES})


def layer(text=None, file=None, **opts):
    item = dict(text=text, font='Arial', size=12, scale=75, x=0, y=0, angle=0,
                flip=False, vertical=False, invert=False, contrast=100, threshold=0,
                visible=True, align=1)
    if file:
        path = Path(file)
        item.update(name=path.name,svg=path.suffix.lower()=='.svg',
                    data=base64.b64encode(path.read_bytes()).decode())
        source(item['data'],item['svg'])
    return dict(item,**opts)


def load(path):
    obj=json.loads(Path(path).read_text(encoding='utf8'))
    if obj.get('version')!=4 or set(obj['layers'])!=set(NAMES):
        raise ValueError('Invalid v4 project')
    obj={**hardware.defaults(),**obj}
    for k,rows in [('stock',hardware.STOCK),('screw',hardware.SCREWS)]:
        if type(obj[k]) is not int or not -1<=obj[k]<len(rows):
            raise ValueError('Invalid v4 project')
    for k in hardware.KEYS:
        if not 0<obj['hardware'][k]<=16:
            raise ValueError('Invalid v4 project')
    for key,a,b in LIMITS:
        if not a <= obj[key] <= b:
            raise ValueError('Invalid v4 project')
    for items in obj['layers'].values():
        for item in items:
            if item['text'] is None:
                source(item['data'],item['svg'])
            for k,a,b in CONTROLS:
                if not a <= item[k] <= b:
                    raise ValueError('Invalid v4 project')
    return obj


LIMITS=[('width',61,1500),('height',61,1500),('thickness',2,10),('kerf',0,.5),
        ('sheet_w',80,1500),('sheet_h',80,1500),('gap',1,30)]
CONTROLS=[('size',1,120),('scale',1,200),('x',-600,600),('y',-600,600),
          ('angle',-180,180),('contrast',0,300),('threshold',0,255)]


@lru_cache(6)
def source(data,svg):
    raw=base64.b64decode(data,validate=True)
    if svg:
        if re.search(rb'<!ENTITY|<script|<foreignObject|href\s*=\s*["\'](?!#|data:image/)',raw,re.I):
            raise ValueError('Use self-contained static SVG')
        renderer=QSvgRenderer(raw)
        if not renderer.isValid() or renderer.animated():
            raise ValueError('Invalid or animated SVG')
        size=renderer.defaultSize().scaled(3600,3600,Qt.KeepAspectRatio)
        image=QImage(size,QImage.Format_ARGB32)
        image.fill(Qt.transparent)
        painter=QPainter(image)
        renderer.render(painter)
        painter.end()
        return ImageQt.fromqimage(image).convert('RGBA')
    im=Image.open(io.BytesIO(raw))
    if im.width*im.height>40000000:
        raise ValueError('Maximum 40 megapixels')
    im=ImageOps.exif_transpose(im)
    im.thumbnail((4200,4200))
    return im.convert('RGBA')


@lru_cache(8)
def processed(data,svg,contrast,threshold,invert):
    im=source(data,svg)
    gray=ImageEnhance.Contrast(im.convert('L')).enhance(contrast/100)
    if invert:
        gray=ImageOps.invert(gray)
    if threshold:
        gray=gray.point(lambda x:255 if x>=threshold else 0)
    gray=gray.convert('RGBA')
    gray.putalpha(im.getchannel('A'))
    return ImageQt.toqimage(gray).copy()


def shape(p,item):
    w,h=p.width_mm,p.height_mm
    path=QPainterPath()
    img=None
    if item['text'] is None:
        img=processed(*(item[k] for k in ('data','svg','contrast','threshold','invert')))
        path.addRect(0,0,img.width(),img.height())
        factor=min((w-2)/img.width(),(h-2)/img.height())*item['scale']/100
    else:
        font=QFont(item['font'])
        font.setPixelSize(1000)
        for j,line in enumerate(item['text'].splitlines()):
            row=QPainterPath()
            row.addText(0,0,font,line)
            path.addPath(row.translated(-row.boundingRect().width()*item['align']/2,j*1200))
        factor=item['size']/1000
    c=path.boundingRect().center()
    t=QTransform()
    t.translate(w/2+item['x'],h/2+item['y'])
    t.rotate(item['angle'])
    t.scale(-factor if item['flip'] else factor,-factor if item['vertical'] else factor)
    t.translate(-c.x(),-c.y())
    return t.map(path),img,t


def draw(q,p,items):
    q.setRenderHints(QPainter.Antialiasing|QPainter.SmoothPixmapTransform)
    for item in items:
        if not item['visible']:
            continue
        path,img,t=shape(p,item)
        if img is None:
            q.fillPath(path,Qt.black)
        else:
            q.save()
            q.setTransform(t,True)
            q.drawImage(0,0,img)
            q.restore()
