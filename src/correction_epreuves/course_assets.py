from pathlib import Path
import base64
import pdfplumber

ROOT = Path(__file__).resolve().parent
PDF = ROOT / 'reference/C10-correction-et-signes-DIV-2025.pdf'


def data_image(path):
    return 'data:image/png;base64,' + base64.b64encode(Path(path).read_bytes()).decode()


def svg_from_shapes(shapes, viewbox, cls, stretch=False):
    def n(value):
        return f'{value:.8f}'.rstrip('0').rstrip('.')
    def color(values):
        if len(values) == 4:
            c,m,y,k=values
            values=((1-c)*(1-k),(1-m)*(1-k),(1-y)*(1-k))
        return 'rgb('+','.join(n(v*100)+'%' for v in values)+')'
    paths=[]
    for shape in shapes:
        parts=[]
        for command,*points in shape['path']:
            if command=='h':
                parts.append('Z')
                continue
            if command=='y':
                points.append(points[-1])
                command='c'
            parts.append(command.upper()+' '.join(n(v) for point in points for v in point))
        fill=color(shape['non_stroking_color']) if shape['fill'] else 'none'
        stroke=color(shape['stroking_color']) if shape['stroke'] else 'none'
        paths.append(f'<path d="{" ".join(parts)}" fill="{fill}" stroke="{stroke}" stroke-width="{n(shape["linewidth"])}" pathLength="1"/>')
    preserve=' preserveAspectRatio="none"' if stretch else ''
    return f'<svg class="{cls}" viewBox="{viewbox}"{preserve} aria-hidden="true" focusable="false">'+''.join(paths)+'</svg>'


def assets():
    with pdfplumber.open(PDF) as pdf:
        one,two=pdf.pages[:2]
        # Coordinates were visually checked in the rendered source before extraction.
        hash_lines=[s for s in one.lines if 350<s['x0']<361 and 174<s['top']<184 and s['x1']<361]
        # The PDF repeats the four hash strokes. Retain one copy of each original path.
        hash_lines=list({str(s['path']):s for s in hash_lines}.values())
        join_curves=[s for s in one.curves if 430<s['x0']<431 and 442<s['x1']<443 and 327<s['top']<337]
        caps=[s for s in two.lines if 408<s['x0']<409 and 342<s['top']<348]
        italic=[s for s in two.lines if 162<s['x0']<163 and 421<s['top']<422]
        roman=[s for s in two.lines if 81<s['x0']<82 and 421<s['top']<422]
        bold=[s for s in two.curves if 323<s['x0']<324 and 421<s['top']<422 and 342<s['x1']<343]
        lower=[s for s in two.lines if 491<s['x0']<492 and 329<s['top']<330]
        fine=[s for s in one.lines+one.rects if 263<s['x0']<264 and 273<s['x1']<274 and 173<s['top']<174 and 183<s['bottom']<184]
        nb=[s for s in one.lines+one.rects if 425<s['x0']<434 and s['x1']<436 and 173<s['top']<183 and s['bottom']<185]
        nb=list({str(s['path']):s for s in nb}.values())
        assert [len(x) for x in (hash_lines,join_curves,caps,italic,roman,bold,lower)]==[4,2,3,1,1,1,1]
        assert len(fine)==3 and len(nb)==5
        result={
            'hash':svg_from_shapes(hash_lines,'350 173.5 11 11','source-hash'),
            'fine':svg_from_shapes(fine,'262.6 172.8 12 12','source-square source-fine'),
            'nbsp':svg_from_shapes(nb,'424.3 172.7 12 12','source-square source-nbsp'),
            'join':svg_from_shapes(join_curves,'429 322 15 20','source-join'),
            'caps':svg_from_shapes(caps,'408.2 341.5 6 7','source-underline source-caps',True),
            'italic':svg_from_shapes(italic,'162 420.8 16 2','source-underline source-single',True),
            'roman':svg_from_shapes(roman,'81.4 420.8 16 2','source-underline source-single',True),
            'bold':svg_from_shapes(bold,'322.8 420.5 21 3','source-underline source-bold',True),
            'lower':svg_from_shapes(lower,'490 328.5 5 18','source-lower'),
        }
    result['labels']={k:data_image(ROOT/f'reference/label-{name}.png') for k,name in [('caps','cap'),('lower','bdc'),('italic','ital'),('bold','gr'),('roman','rom')]}
    result['memo']=[data_image(ROOT/f'reference/c10-{i}.png') for i in (1,2)]
    return result
