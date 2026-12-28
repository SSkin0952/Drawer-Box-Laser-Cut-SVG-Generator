import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from shapely.geometry import LineString, Point, box, Polygon
from shapely.ops import polygonize_full, unary_union
import geometry

NAMES = ('1','2','3','4','5A','5B','6','7')


@dataclass
class Panel:
    name: str
    width_mm: float
    height_mm: float
    lines: list
    holes: list
    issues: list
    solid: object
    slots: list


def segments(d):
    tokens = iter(re.findall(r'[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?', d))
    for op in tokens:
        if op == 'M':
            p = start = float(next(tokens)), float(next(tokens))
            continue
        if op == 'H':
            q = float(next(tokens)), p[1]
        elif op == 'V':
            q = p[0], float(next(tokens))
        elif op == 'L':
            q = float(next(tokens)), float(next(tokens))
        elif op == 'Z':
            q = start
        else:
            raise ValueError(op)
        if p != q:
            yield p, q
        p = q


def panel(name, width, height, thickness, kerf=0, hardware=None):
    svg = getattr(geometry, 'part'+name[0])(width,height,thickness,hardware)
    root = ET.fromstring(svg)
    w,h = map(float,root.get('viewBox').split()[2:])
    edges, holes, issues = [], [], []
    slots = []
    for n in root.iter():
        tag = n.tag.split('}')[-1]
        if tag == 'path':
            for seg in segments(n.get('d')):
                target = slots if n.get("stroke") == "red" else edges
                target.append(LineString([(round(w-x if name=='7' else x,6),round(y,6)) for x,y in seg]))
        if tag == 'rect':
            w = float(n.get('width'))
            edges.append(box(0,0,w,h).exterior)
        if tag == 'circle':
            x,y,r = (float(n.get(k)) for k in ('cx','cy','r'))
            holes.append((round(w-x if name=='7' else x,6), round(y,6),r))
    merged = unary_union(edges)
    if sum(e.length for e in edges)-merged.length > 1e-5 or len(set(holes)) != len(holes):
        issues.append('重复线段或孔已合并')
    holes = sorted(set(holes))
    faces, cuts, tails, invalid = polygonize_full(merged)
    if cuts.length+tails.length+invalid.length > 1e-5:
        issues.append(f'开放线段 {cuts.length+tails.length+invalid.length:.2f} mm')
    rings = sorted([Polygon(f.exterior) for f in faces.geoms],key=lambda p:-p.area)
    solid = Polygon()
    for ring in rings:
        solid = solid.symmetric_difference(ring)
    if solid.geom_type != 'Polygon' or solid.is_empty or abs(solid.boundary.length-merged.length)>1e-4:
        issues.append('轮廓不完整或相交')
    if not box(-.001,-.001,w+.001,h+.001).covers(merged):
        issues.append('切线超出画布')
    if kerf and any('重复' not in i for i in issues):
        raise ValueError(f'Part {name} 无法补偿 / open contour: {issues}')
    if kerf:
        expanded = solid.buffer(kerf/2,join_style='mitre')
        if expanded.geom_type!='Polygon' or len(expanded.interiors)!=len(solid.interiors):
            raise ValueError('Kerf changes topology')
        from shapely.affinity import translate
        solid = translate(expanded,kerf/2,kerf/2)
        w,h = w+kerf,h+kerf
        holes = [(x+kerf/2,y+kerf/2,r-kerf/2) for x,y,r in holes]
    if not any('轮廓' in i or '开放' in i for i in issues):
        lines = [list(r.coords) for r in [solid.exterior,*solid.interiors]]
    else:
        lines = [list(e.coords) for e in getattr(merged,'geoms',[merged])]
    for x,y,r in holes:
        disk = Point(x,y).buffer(r)
        if not solid.contains(disk) and '孔位需检查' not in issues:
            issues.append('孔位需检查')
        solid = solid.difference(disk)
    # Channel end caps coincide with the outer cut.
    channel = []
    for e in slots:
        if abs(e.coords[0][1]-e.coords[-1][1]) > .001:
            channel.append([(x+kerf/2,y+kerf/2) for x,y in e.coords])
    return Panel(name,w,h,lines,holes,issues,solid,channel)
