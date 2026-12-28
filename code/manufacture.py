"""Export editable projects, portable previews and separate manufacturing passes."""
import base64
import json
from datetime import datetime
from pathlib import Path
from PySide6.QtCore import QBuffer, QIODevice, Qt
from PySide6.QtGui import QImage, QPainter
from shapely.geometry import box
from contours import NAMES, panel
from layout import try_pack
import hardware
from language import diagnostic
from design import draw, shape


def build(cfg):
    hardware.validate(cfg)
    panels=[panel(n,*(cfg[k] for k in ('width','height','thickness','kerf','hardware'))) for n in NAMES]
    sheets=try_pack(panels,cfg['sheet_w'],cfg['sheet_h'],cfg['gap'])
    return panels,sheets


def line_svg(points):
    d=' '.join(f'{x:.6f},{y:.6f}' for x,y in points)
    return f'<path d="M {d}"/>'


def cuts(p):
    lines=''.join(line_svg(a) for a in reversed(p.lines))
    holes=''.join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x,y,r in p.holes)
    return f'<g fill="none" stroke="black" stroke-width="0.05">{holes}{lines}</g>'


def channels(p):
    lines=''.join(line_svg(a) for a in p.slots)
    return f'<g fill="none" stroke="red" stroke-width="0.05">{lines}</g>' if lines else ''


def dxf(p):
    rows=['0','SECTION','2','ENTITIES']
    for x,y,r in p.holes:
        rows.extend([0,'CIRCLE',8,'CUT',10,x,20,p.height_mm-y,30,0,40,r])
    for points in reversed(p.lines):
        closed=points[0]==points[-1]
        rows.extend([0,'POLYLINE',8,'CUT',66,1,70,int(closed),10,0,20,0,30,0])
        for x,y in (points[:-1] if closed else points):
            rows.extend([0,'VERTEX',8,'CUT',10,x,20,p.height_mm-y,30,0])
        rows.extend([0,'SEQEND',8,'CUT'])
    return '\n'.join(map(str,rows+[0,'ENDSEC',0,'EOF']))+'\n'


def svg(path,w,h,body):
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">{body}</svg>',encoding='utf8')


def art_svg(p,items):
    body=[]
    for item in items:
        if not item['visible']:
            continue
        path,img,t=shape(p,item)
        if img is None:
            d=[]
            for j in range(path.elementCount()):
                a=path.elementAt(j)
                op=['M','L','C',''][a.type.value]
                d.append(f'{op} {a.x:.5f} {a.y:.5f}')
            if d:
                body.append('<path fill-rule="nonzero" d="'+' '.join(d)+'"/>')
        else:
            buf=QBuffer()
            buf.open(QIODevice.WriteOnly)
            img.save(buf,'PNG')
            data=base64.b64encode(buf.data()).decode()
            mat=' '.join(map(str,[t.m11(),t.m12(),t.m21(),t.m22(),t.dx(),t.dy()]))
            body.append(f'<image transform="matrix({mat})" width="{img.width()}" height="{img.height()}" xlink:href="data:image/png;base64,{data}"/>')
    return ''.join(body)


def raster(path,w,h,placements,cfg):
    size=[round(x*300/25.4) for x in (w,h)]
    if size[0]*size[1]>150000000:
        raise ValueError('300 dpi image exceeds 150 MP')
    img=QImage(*size,QImage.Format_Grayscale8)
    img.fill(255)
    q=QPainter(img)
    try:
        q.scale(size[0]/w,size[1]/h)
        for p,x,y,angle in placements:
            q.save()
            q.translate(x,y)
            q.rotate(angle)
            q.setClipRect(0,0,int(p.width_mm+1),int(p.height_mm+1))
            draw(q,p,cfg['layers'][p.name])
            q.restore()
    finally:
        q.end()
    img.setDotsPerMeterX(11811)
    img.setDotsPerMeterY(11811)
    if not img.save(str(path)):
        raise IOError(str(path))


def check(p,items):
    issues=p.issues.copy()
    for i,item in enumerate(items,1):
        if not item['visible']:
            continue
        rect=shape(p,item)[0].boundingRect()
        if rect.isEmpty():
            issues.append(f'#{i} 空图层 / empty')
        elif not p.solid.covers(box(*rect.getCoords())):
            issues.append(f'#{i} 图层边框越界或覆盖孔槽 / check bounds')
        if len(item.get('data',''))>5000000:
            issues.append(f'#{i} 大图 / large image')
    return issues


def export(cfg,base,mode=2,lang='en'):
    panels,sheets=build(cfg)
    if mode:
        errors=[f'{p.name}  {issue}' for p in panels
                for issue in check(p,cfg['layers'][p.name])
                if not any(k in issue for k in ('重复','大图'))]
        if errors:
            raise ValueError('请先调整 / Fix before production\n'+'\n'.join(errors))
    if mode==2 and any(any(i['visible'] for i in items) for items in cfg['layers'].values()):
        if round(cfg['sheet_w']*300/25.4)*round(cfg['sheet_h']*300/25.4)>150000000:
            raise ValueError('300 dpi image exceeds 150 MP')
    root=Path(base)/datetime.now().strftime('Box-%Y%m%d-%H%M%S-%f')
    root.mkdir(parents=True)
    (root/'design.box').write_text(json.dumps(cfg,ensure_ascii=False),encoding='utf8')
    zh=lang=='zh'
    report=['尺寸单位为毫米。切割 SVG 和 DXF 二选一，斜槽独立。' if zh else 'Dimensions in mm. CUT SVG or DXF, never both. CHANNEL is separate.']
    part='板件' if zh else 'Part'
    sheet_label='排版' if zh else 'Sheet'
    rotation='旋转' if zh else 'rotation'
    stock=cfg['stock']
    material=hardware.STOCK[stock][int(not zh)] if stock>=0 else ('自定义' if zh else 'Custom')
    report.append(f"{material} {cfg['thickness']} mm / {cfg['sheet_w']} × {cfg['sheet_h']} mm")
    screw=cfg['screw']
    label=hardware.SCREWS[screw][0] if screw>=0 else 'Custom'
    if zh:
        label={'Original':'原设计','Custom':'自定义'}.get(label,label)
    report.append(('螺丝 ' if zh else 'Screw ')+label)
    labels=['直径','孔径','螺丝长度','槽宽','槽厚','嵌入深度'] if zh else hardware.KEYS
    report.append(', '.join(f"{label}={cfg['hardware'][key]}" for label,key in zip(labels,hardware.KEYS)))
    bodies={}
    for p in panels:
        items=cfg['layers'][p.name]
        w,h=p.width_mm,p.height_mm
        report.append(f'{part} {p.name} {w:.4f} x {h:.4f}  '+', '.join(diagnostic(x,lang) for x in check(p,items)))
        dest=root/('Part'+p.name)
        dest.mkdir()
        art=art_svg(p,items)
        bodies[p.name]=art+channels(p)+cuts(p)
        svg(dest/'Preview.svg',w,h,bodies[p.name])
        if mode:
            svg(dest/'CUT.svg',w,h,cuts(p))
            (dest/'CUT_mm.dxf').write_text(dxf(p),encoding='ascii')
            if p.slots:
                svg(dest/'CHANNEL.svg',w,h,channels(p))
            if art:
                raster(dest/'ENGRAVE.png',w,h,[(p,0,0,0)],cfg)
    for j,sheet in enumerate(sheets,1):
        dest=root/f'Sheet{j}'
        dest.mkdir()
        w,h=cfg['sheet_w'],cfg['sheet_h']
        positions=[]
        groups={'Preview':[], 'CUT':[], 'CHANNEL':[]}
        for place in sheet:
            p=place.part
            x=place.x+(p.height_mm if place.rotated else 0)
            angle=90 if place.rotated else 0
            positions.append((p,x,place.y,angle))
            report.append(f'{sheet_label} {j} {part} {p.name} x={place.x:.4f} y={place.y:.4f} {rotation}={angle}')
            for k,v in zip(groups,[bodies[p.name],cuts(p),channels(p)]):
                if v:
                    groups[k].append(f'<g transform="translate({x} {place.y}) rotate({angle})">{v}</g>')
        for k,group in groups.items():
            if group and (k=='Preview' or mode==2):
                svg(dest/(k+'.svg'),w,h,''.join(group))
        if mode==2 and any(any(i['visible'] for i in cfg['layers'][p.name]) for p,*_ in positions):
            raster(dest/'ENGRAVE.png',w,h,positions,cfg)
    (root/'CHECK.txt').write_text('\n'.join(report),encoding='utf-8-sig')
    return root
