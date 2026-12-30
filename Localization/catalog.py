"""Extract gameplay text with stable IDs; no game logic or asset names translated here."""
from collections import defaultdict
import json
import re
from rvdata import HERE, ROOT, files

TEXT = HERE / 'zh'
WORK = ROOT / '.local' / 'work'
TITLE = '莱蒂西娅的堕落'
DB = ('Actors','Armors','Classes','Enemies','Items','Skills','States','Weapons')
SPEAKER = re.compile(r'\\(nc?)<([^>]+)>', re.I)
ESCAPE = re.compile(r'\\(an|[nicv])\[(\d+)\]', re.I)
CONTROL = {'n':'@', 'v':'$', 'c':'#', 'i':'%', 'an':'&'}
CODE = {v:k for k,v in CONTROL.items()}
RUBY_OPTION = re.compile(r'^(?:@get_choices = )?\["([^"]+)"')
TERM = re.compile(r'[A-Za-z]')
SPELL = re.compile(r'^\s*(?:uses?|casts?)\s+',re.I)


def norm(s):
    return ' '.join(s.split())


def plain(s):
    s = ESCAPE.sub(lambda m: CONTROL[m[1].lower()]+m[2], s)
    return re.sub(r'\\[gG]', '￥', s)


def decode(s):
    s = re.sub(r'([@$#%&])(\d+)', lambda m: '\\'+CODE[m[1]]+'['+m[2]+']',s)
    return s.replace('￥',r'\G').replace('~',r'\!').replace('÷',r'\|').replace('¤',r'\.').replace('^',r'\^').replace('{',r'\{').replace('}',r'\}').replace('§',r'\fb').replace('†',r'\fi').replace('¦','\n')


def dialogue(lines):
    s = norm(' '.join(lines))
    names = list(SPEAKER.finditer(s))
    s = SPEAKER.sub('',s)
    # Translate the matriarch's drawn-out sibilants idiomatically, not letter by letter.
    s = re.sub(r'(?:\\\}[sS])+(?:\\\{)+', '', s)
    s = s.replace(r'\s ', "'s ").replace(r'\,',r'\.').replace(r'\fn[Terminal Regular]','')
    s = plain(s).replace('~','～').replace(r'\!','~').replace(r'\|','÷').replace(r'\^','^')
    s = s.replace(r'\{','{').replace(r'\}','}').replace(r'\fb','§').replace(r'\fi','†')
    # Each timed ellipsis retains the original number of short waits.
    s = s.replace(r'\.', '¤')
    s = norm(s)
    end = re.search(r'[~÷¤^ ]*$',s).group()
    s = s[:len(s)-len(end)].strip()
    dots = []
    def delay(m):
        segment = m[0]
        if '¤' not in segment:
            return segment
        dots.append(segment.count('¤'))
        return '…'
    s = re.sub(r'[.¤]{2,}', delay, s)
    return names, s, end, dots


def restore(s, end, dots):
    times = iter(dots)
    def timed(m):
        n = next(times,0)
        return '…'+'¤'*n+'…'
    if dots:
        s = re.sub('…+', timed, s)
        s += '¤'*sum(times)
    else:
        s = re.sub('…+', '……', s)
    return decode(s+end.replace(' ',''))


def needs(s):
    return bool(TERM.search(s))


def messages(f):
    # Commands in a VX Ace event page are serialized in execution order.
    lines = []
    params = None
    for e in f.records('RPG::EventCommand'):
        c,p = e['@code'], e['@parameters']
        if c == 401:
            lines.append(p[0])
        else:
            if lines:
                yield params,lines
                lines = []
            if c == 101:
                params = p
    if lines:
        yield params,lines


def db_entries(n, f):
    if n in DB:
        for obj in f.root:
            if not obj: continue
            for field in ('@name','@nickname','@description','@message1','@message2','@message3','@message4'):
                raw = obj.get(field)
                if not raw or not needs(plain(raw)): continue
                if field == '@name':
                    group = 'names'
                elif field == '@nickname':
                    group = 'names'
                elif field == '@description':
                    group = 'desc'
                elif (n == 'Skills' and SPELL.match(raw)
                      and SPELL.sub('', raw).strip(' .!?').casefold() == obj['@name'].strip().casefold()):
                    # Only the generic "uses [skill]" lines can be generated.
                    # Several others contain custom attack names or jokes.
                    group = 'spell'
                else:
                    group = 'log'
                yield group, raw, obj
    if n == 'System':
        for field in ('@elements','@skill_types','@weapon_types','@armor_types'):
            for raw in f.root[field]:
                if raw: yield 'terms', raw, None
        for terms in f.root['@terms'].values():
            for raw in terms:
                if raw: yield 'terms',raw,None
        yield 'terms',f.root['@currency_unit'],None
        yield 'terms',f.root['@game_title'],None
    if n.startswith('Map') and n[3].isdigit():
        raw = f.root['@display_name']
        if needs(raw): yield 'places',raw,None


def event_entries(f):
    for e in f.records('RPG::EventCommand'):
        c,p = e['@code'],e['@parameters']
        if c == 102:
            for raw in p[0]: yield 'choices',raw,raw
        elif c == 402:
            yield 'choices', p[1], p[1]
        elif c in (320,324):
            yield 'names',p[1],p[1]
        elif c in (355,655):
            m = RUBY_OPTION.match(p[0])
            if m: yield 'choices', p[0], m[1]
        elif c == 405:
            yield 'credits',p[0],p[0]


def extract():
    seen = defaultdict(dict)
    def add(g,s,ctx):
        if needs(s):
            seen[g].setdefault(s,ctx)
    for n,f in files():
        for g,raw,obj in db_entries(n,f):
            if g!='spell':
                add(g,plain(norm(raw)),n+(' '+str(obj['@id'])+' '+obj['@name'] if obj else ''))
        for g,raw,part in event_entries(f):
            add(g,plain(norm(part)),n)
        for params,lines in messages(f):
            names,s,tail,dots = dialogue(lines)
            for m in names:
                add('speaker',plain(m[2]),n)
            add('story',s,n+' '+''.join(plain(m[2]) for m in names))
    WORK.mkdir(parents=True, exist_ok=True)
    TEXT.mkdir(exist_ok=True)
    for g, entries in seen.items():
        (WORK/(g+'.json')).write_text(json.dumps(list(entries.items()),ensure_ascii=False,indent=1),encoding='utf8')
        print(g,len(entries),sum(len(s) for s in entries))


def source(group):
    return [('', '')] + json.loads((WORK/(group+'.json')).read_text(encoding='utf8'))


def translated(group):
    path = TEXT/(group+'.txt')
    mapping = {}
    if path.is_file():
        for raw in path.read_text(encoding='utf8').splitlines():
            if not raw.strip(): continue
            start, line = raw.split(' ',1)
            for i,value in enumerate(line.split('|'),int(start)):
                if i in mapping or not value.strip():
                    raise ValueError(f'Invalid {group} translation at {i}')
                mapping[i] = value.strip()
    return mapping


def show(group, start=1, count=100, context=False):
    data = source(group)
    for i,(s,ctx) in enumerate(data[start:start+count],start):
        prefix = f'{i} {ctx}:' if context else str(i)
        print(prefix,s)


if __name__ == '__main__':
    extract()
