"""Classify the authored proof changes and reuse the course's verified DIV vectors."""
from difflib import SequenceMatcher
import json
from pathlib import Path
import re
import unicodedata

SOURCE = Path(__file__).resolve().parents[1]
SPACES = {' ': 'space', '\u00a0': 'nbsp', '\u202f': 'fine', '\u2002': 'demi'}
SPACE_NAMES = {'space': 'une espace sécable', 'nbsp': 'une espace insécable',
               'fine': 'une espace fine insécable', 'demi': 'une espace demi-cadratin'}
LABELS = {
    'join': 'Joindre', 'close_up': 'Rapprocher sans joindre',
    **{key: f'Ajouter {name}' for key, name in SPACE_NAMES.items()},
    **{f'swap_{key}': f'Remplacer par {name}' for key, name in SPACE_NAMES.items()},
    'insert': 'Insérer un caractère ou du texte', 'delete': 'Enlever un caractère',
    'delete_word': 'Enlever un mot', 'replace_char': 'Changer un caractère',
    'replace': 'Changer un mot ou un passage',
    'cap': 'Mettre en capitale', 'lower': 'Mettre en bas-de-casse',
    'ital': 'Mettre en italique', 'roman': 'Mettre en romain',
    'prev': 'Sur la ligne précédente', 'next': 'Sur la ligne suivante',
}
ORDER = ['cap','lower','ital','roman','join','close_up','space','nbsp','fine','demi',
         'swap_space','swap_nbsp','swap_fine','swap_demi',
         'insert','delete','delete_word','replace_char','replace','prev','next']
PAYLOAD = {'insert','replace_char','replace'}


def actions(part, slug):
    before = part['choices'][part['start']]
    after = part['choices'][0]
    if part['start'] == 0:
        return []
    if 'italic_choices' in part:
        return [{'kind': 'ital' if part['italic_choices'][0] else 'roman', 'a': 0, 'b': len(before)}]

    def target(kind, a, b, **more):
        return dict(kind=kind, a=a, b=b, **more)

    if slug == 'coupures' and '⏎' in before:
        left, right = before.split(' ⏎ ', 1)
        if before.replace('--', '-', 1) == after:
            return [target('delete', len(left)-1, len(left), alternate=[len(left)-2, len(left)-1])]
        if part['rule'] != 'apostrophe':
            a = max(0, left.rfind(' ')+1)
            c = len(left)+3
            b = c+len(right.split(' ',1)[0])
            if '⏎' in after:
                # Moving the cut earlier sends text down; moving it later brings text up.
                l2 = after.split('⏎',1)[0].rstrip()
                l1 = left
                if part['rule'] == 'syllable':
                    l1, l2 = l1.rstrip('-'), l2.rstrip('-')
                if len(l2) < len(l1):
                    # In running text the word or portion immediately before the old break is marked.
                    return [target('next', a, len(left))]
                return [target('prev', c, b)]
            return [target('next',a,len(left),other=['prev',c,b])]
        # A hyphen after an apostrophe is not part of the word. Annotate its removal.
        return [target('delete',len(left)-1,len(left))]

    # Capitalization is a separate proof sign even when several letters change.
    if before.lower() == after.lower() and len(before) == len(after):
        result = []
        for i,(old,new) in enumerate(zip(before, after)):
            if old == new:
                continue
            kind = 'cap' if new.isupper() else 'lower'
            result.append(target(kind,i,i+1))
        return result

    # Repeated letters can mislead SequenceMatcher into inserting an accented
    # letter and deleting its neighbour. An accent changes the letter in place.
    def without_accents(text):
        return ''.join(c for c in unicodedata.normalize('NFD', text)
                       if not unicodedata.combining(c))

    if len(before) == len(after) and without_accents(before).lower() == without_accents(after).lower():
        result = []
        for i, (old, new) in enumerate(zip(before, after)):
            if old == new:
                continue
            if old.lower() == new.lower():
                result.append(target('cap' if new.isupper() else 'lower', i, i+1))
            else:
                result.append(target('replace_char', i, i+1, payload=new))
        return result

    # Preserve the words around unrelated changes. Avoid a letter-by-letter
    # patch when identifying an abbreviation or reordering a price/address.
    if ((slug == 'adressage' and part['rule'] in {'province','block','unit_block','unit_text'} and
        before.strip(' ,') != after.strip(' ,')) or
        (slug == 'nombres' and (part['rule'] in {'start','little'} or before.startswith('$')))):
        a = 0
        while before[a:a+1] and before[a:a+1] == after[a:a+1]:
            a += 1
        # Start at the beginning of the changed word; include a whole lexical
        # ending when the replacement crosses a word boundary.
        while a and not before[a-1].isspace():
            a -= 1
        b, e = len(before),len(after)
        while b>a and e>a and before[b-1]==after[e-1]:
            b-=1;e-=1
        while b<len(before) and e<len(after) and not before[b].isspace() and not after[e].isspace():
            b+=1;e+=1
        if after[a:e] and before[a:b] and (b-a>1 or e-a>1):
            return [target('replace',a,b,payload=after[a:e])]

    ops = []
    for op,a,b,c,d in SequenceMatcher(None,before,after,autojunk=False).get_opcodes():
        if op == 'equal':
            continue
        old,new = before[a:b],after[c:d]
        # An ordinary printed blank cannot reveal which character produced it.
        assert not (old.isspace() and new.isspace()), (slug, 'type d’espace invisible sur papier', before, after)
        if new in SPACES:
            k = ('swap_' if old else '') + SPACES[new]
        elif not new:
            if old == ' ' and (before[a-1:a] == ' ' or before[b:b+1] == ' '):
                begin, end = a, b
                while begin > 0 and before[begin-1] == ' ':
                    begin -= 1
                while before[end:end+1] == ' ':
                    end += 1
                ops.append(target('close_up',begin,end))
                continue
            elif old.isspace():
                k = 'join'
            elif len(old)==1:
                k = 'delete'
            else:
                k = 'delete_word'
        elif not old:
            k = 'insert'
        elif len(old)==len(new)==1:
            k = 'replace_char'
        else:
            k = 'replace'
        # Either identical repeated glyph can be removed once.
        extra = {}
        if k in {'join','delete'} and b-a==1:
            if b<len(before) and before[a]==before[b]:
                extra['alternate']=[b,b+1]
            elif a>0 and before[a-1]==before[a]:
                extra['alternate']=[a-1,a]
        if k in PAYLOAD:
            extra['payload']=new
        ops.append(target(k,a,b,**extra))
    assert ops, (slug, part)
    return ops


def bank():
    # Build imports after placing the native course modules on sys.path.
    from course_assets import PDF, svg_from_shapes
    from lesson_words import WORD_SIGN, DELETE_WORD_SIGN
    import pdfplumber
    src = (SOURCE/'references/coupures.html').read_text()
    original = json.loads(re.search(r'const signs=(\{.*?\});',src,re.S)[1])
    result = {k: {p:original[k][p] for p in ('texte','marge')} for k in
              ('cap','lower','ital','roman','join','space','nbsp','fine','prev','next','delete')}
    result['insert']={'texte':original['space']['texte'],'marge':original['add_comma']['marge'].removesuffix('<b>,</b>')}
    result['replace_char']={'texte':original['delete']['texte'],'marge':original['delete']['texte']}
    result['replace']={'texte':WORD_SIGN,'marge':WORD_SIGN}
    result['delete_word']={'texte':WORD_SIGN,'marge':DELETE_WORD_SIGN}
    # Page 1, demi-cadratin square and diagonal, already inspected in the DIV sheet.
    with pdfplumber.open(PDF) as pdf:
        page=pdf.pages[0]
        shapes=[s for s in page.lines+page.rects if 188<s['x0']<190 and 198<s['x1']<200 and 173<s['top']<174]
        assert len(shapes)==2
        demi=svg_from_shapes(shapes,'188 173 12 12','source-demi')
        # First variant in the DIV sheet: the single lower arc, not the two arcs of « joindre ».
        close_up=[s for s in page.curves if 495<s['x0']<497 and 507<s['x1']<508 and 336<s['top']<337]
        assert len(close_up)==1
        close_svg=svg_from_shapes(close_up,'495.3 335.6 12.8 6.4','source-close-up')
    result['close_up']={'texte':close_svg,'marge':close_svg}
    result['demi']={'texte':original['space']['texte'],'marge':result['insert']['marge']+demi}
    # In replacement, carry the slash rather than the insertion stroke into the margin.
    slash=result['replace_char']['texte']
    insertion=result['insert']['marge']
    for key in SPACE_NAMES:
        assert result[key]['marge'].startswith(insertion), key
        result[f'swap_{key}']={'texte':slash,'marge':slash+result[key]['marge'].removeprefix(insertion)}
    return {k:{**result[k], 'label':LABELS[k], 'payload':k in PAYLOAD} for k in ORDER}
