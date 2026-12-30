"""Build the simplified-Chinese game data from the untouched original snapshot."""
import re
from zipfile import ZIP_DEFLATED, ZipFile

from catalog import (WORK,TEXT,source,translated,plain,norm,needs,decode,dialogue,
                     messages,restore,db_entries,event_entries,extract,TITLE)
from rvdata import SOURCE,File,files
from rgss import localize_scripts

GROUPS = ('terms','names','places','desc','choices','log','speaker','story','credits')
STAGE = WORK/'stage'


def lookup(group):
    items = source(group)
    trans = translated(group)
    if set(trans)!=set(range(1,len(items))):
        raise ValueError(f'{group}: {len(trans)} of {len(items)-1}')
    return {items[i][0]:value for i,value in trans.items()}


def size(text):
    text = re.sub(r'@\d+','名'*12,text)
    text = re.sub(r'\$\d+','0000',text)
    return sum(1 if ord(c)>127 else .55 for c in text)


def description(text):
    # Window_Help and Window_Status both allow two 24px rows.
    if size(text) <= 30: return text
    def cost(i):
        a,b = size(text[:i]),size(text[i:])
        split = text[i-1] in '。，！？；：）”'
        invalid = text[i] in '，。！：？、；）”' or text[i-1] in '（“@$' or (text[i-1].isdigit() and text[i].isdigit())
        return 100*max(0,max(a,b)-30)+abs(a-b)+(0 if split else 16)+(1000 if invalid else 0)
    i = min(range(1,len(text)), key=cost)
    return text[:i]+'\n'+text[i:]


def caption(s):
    return s.replace('...','…').replace('. . .','…').translate(str.maketrans('!?.','！？。'))


def localize_story(f, catalog):
    for params,lines in messages(f):
        names,s,tail,dots = dialogue(lines)
        prefix = ''
        for m in names:
            key = plain(m[2])
            name = catalog['speaker'][key] if needs(key) else key
            prefix += '\\'+m[1]+'<'+decode(name)+'>'
        if needs(s):
            text = catalog['story'][s]
        else:
            text = caption(s)
        value = prefix+restore(text,tail,dots)
        # Do not change command indices or choice branches. Remaining physical
        # slots stay in the list, while YEA wraps the new paragraph at runtime.
        parts = value.split('\n',len(lines)-1)
        parts.extend(['']*(len(lines)-len(parts)))
        for raw,new in zip(lines,parts):
            f.set(raw,new)


def localize(n,f,cat,actors,nicks,units):
    original_names = cat['names']
    if n=='Scripts':
        localize_scripts(f,original_names,actors,nicks,units)
        return
    for g,raw,obj in db_entries(n,f):
        if g=='spell':
            skill = original_names[norm(obj['@name'])]
            value = ('施放了' if 'cast' in raw.lower() else '使出了')+skill+'！'
        else:
            value = cat[g][plain(norm(raw))]
            if g=='desc': value = description(value)
        f.set(raw,decode(value))
    if n.startswith('Map') and n[3].isdigit():
        # Era TBS resolves map templates by the exact battler name.
        for event in f.records('RPG::Event'):
            raw = event['@name']
            if raw in units:
                f.set(raw,units[raw])
    for g,raw,part in event_entries(f):
        key = plain(norm(part))
        if not needs(key): continue
        value = cat[g][key]
        if value=='=': continue
        value = decode(value)
        if part is not raw:
            value = raw.replace(part,value,1)
        elif g=='credits':
            value = raw[:len(raw) - len(raw.lstrip())] + value
        f.set(raw,value)
    localize_story(f,cat)


def keys(names):
    actors,nicks,units = {},{},{}
    for n in ('Actors','Enemies'):
        f=File((SOURCE/(n+'.rvdata2')).read_bytes())
        for item in f.root:
            if not item: continue
            name = item['@name']
            if norm(name) in names:
                units[name] = names[norm(name)]
                if n == 'Actors':
                    actors[name] = names[norm(name)]
            nick = item.get('@nickname')
            if nick: nicks[nick] = names[norm(nick)]
    for n,f in files():
        for e in f.records('RPG::EventCommand'):
            c,p = e['@code'],e['@parameters']
            if c in (320,324) and norm(p[1]) in names:
                (actors if c==320 else nicks)[p[1]] = names[norm(p[1])]
    actors.update({'Alfredus':'阿尔弗雷德斯','Marian':'马里安','Sharon':'莎伦','Tower of Aeria':'艾莉娅之塔'})
    return actors,nicks,units


def metadata():
    source_dir=SOURCE.parent
    content = (source_dir/'Game.ini').read_text(encoding='utf8')
    content = re.sub(r'^Title=.*$', 'Title='+TITLE,content,flags=re.M)
    content = re.sub(r'^Description=.*$',
        'Description=地狱大军即将席卷世界，人类在战火中节节败退。唯有一位身为半天使的女武神，能阻止莱蒂西娅血流成河。这趟旅程将彻底改变她对善恶的看法。当光明轻易将你抛弃，黑暗却伸出援手，你会如何选择？',
        content,flags=re.M)
    (STAGE/'Game.ini').write_bytes(content.replace('\n','\r\n').encode('utf-16'))
    credits = (TEXT/'staff.txt').read_text(encoding='utf8')
    (STAGE/'Credits').mkdir(exist_ok=True)
    (STAGE/'Credits'/'Credits.txt').write_text(credits, encoding='utf-8-sig')


def package(outputs):
    """Only include changed runtime files from this build, never saves or QA copies."""
    patch = WORK.parent / '简体中文补丁.zip'
    with ZipFile(patch, 'w', ZIP_DEFLATED, compresslevel=9) as archive:
        for path in outputs:
            relative = path.relative_to(STAGE)
            if path.read_bytes() != (SOURCE.parent / relative).read_bytes():
                archive.write(path, relative.as_posix())
    print('Patch:', patch)


def build():
    for name in ('Game.ini', 'Data/Scripts.rvdata2', 'Credits/Credits.txt'):
        if not (SOURCE.parent / name).is_file():
            raise SystemExit(f'请先放入英文原版文件：{SOURCE.parent / name}')
    extract()
    cat = {group: lookup(group) for group in GROUPS}
    links = keys(cat['names'])
    (STAGE/'Data').mkdir(parents=True, exist_ok=True)
    outputs = []
    for name, f in files():
        localize(name, f, cat, *links)
        out = STAGE/'Data'/(name + '.rvdata2')
        out.write_bytes(f.render())
        outputs.append(out)
    metadata()
    outputs.extend([STAGE/'Credits'/'Credits.txt', STAGE/'Game.ini'])
    print('Built:', STAGE)
    package(outputs)


if __name__ == '__main__':
    build()
