"""Read Git objects only. Never import or execute contributor content."""
import argparse, base64, io, json, re, subprocess, warnings
from pathlib import Path
from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = 16777216
warnings.simplefilter("error", Image.DecompressionBombWarning)
MiB = 1024 * 1024
BASE = 'idle-calm idle-full idle-anxious idle-critical thinking working-calm working-stressed waiting grabbed'.split()
EXTRA = dict(sleeping='idle-calm', reading='thinking', executing='working-calm',
             compacting='thinking', celebrating='idle-full', error='idle-anxious', petted='idle-calm',
             rising='grabbed', falling='grabbed', landing='idle-calm')
LAYERS = 'tail ahoge body earL earR blink fxL fxR'.split()
LEGACY = '7aaa48411ebac8716beb52b60012e3900ced973a'

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def git(*args):
    return subprocess.check_output(['git', *args])

def entries(*args):
    return git(*args).decode('utf8').rstrip('\0').split('\0')

def valid_id(name):
    return re.fullmatch('[a-z0-9][a-z0-9_-]{0,47}', name) and not re.fullmatch(
        'drafts|deepseek|slime|whale|whale-hoodie|previews|catalog-previews|con|prn|aux|nul|com[0-9]|lpt[0-9]', name)

def version(v):
    check(isinstance(v, str) and re.fullmatch(r'(0|[1-9]\d{0,8})(\.(0|[1-9]\d{0,8})){2}', v), 'Use x.y.z')
    return tuple(map(int, v.split('.')))

def tree(ref, name):
    files = {}
    total = 0
    for row in entries('ls-tree', '-rlz', ref, '--', name + '/'):
        if not row:
            continue
        info, path = row.split('\t', 1)
        mode, kind, oid, size = info.split()
        check(mode == '100644' and kind == 'blob', 'Only regular files allowed')
        rel = path[len(name)+1:]
        check(rel == 'manifest.json' or (len(rel) <= 180 and '..' not in rel and
              re.fullmatch(r'[\w. -]+(?:/[\w. -]+)*\.(png|gif|webp)', rel, re.I) and
              all(not re.match(r'^(con|prn|aux|nul|com\d|lpt\d)(\.|$)', p, re.I) and
                  not p.endswith(('.', ' ')) for p in rel.split('/'))), 'Unexpected path: '+path)
        check(0 < int(size) <= (65536 if rel == 'manifest.json' else 4*MiB), 'Size: '+path)
        total += int(size)
        files[rel] = oid
    check(total <= 32*MiB and len(files) <= 256, 'Pack too large')
    check(len(files) == len(set(k.casefold() for k in files)), 'Case conflict')
    check('manifest.json' in files, 'Missing manifest.json')
    return files

def read_manifest(files):
    return json.loads(git('cat-file', 'blob', files['manifest.json']).decode('utf-8-sig'))

def text(s, limit):
    return isinstance(s, str) and 0 < len(s.strip()) <= limit and s.isprintable()

def inspect(ref, name, base=None, author=None):
    check(valid_id(name), 'Reserved or invalid skin ID')
    files = tree(ref, name)
    m = read_manifest(files)
    rev = git('log','-1','--format=%H',ref,'--',name+'/').decode().strip()
    check(m['id'] == name and m.get('renderer','layers') == 'layers', 'Folder and layer skin ID must match')
    if name == 'sakiko' and rev == LEGACY:
        m.update(github='caticat', author='caticat', category='character', tags=['sakiko'], license='Legacy fan art')
    for field in ['name','description']:
        check(all(text(m[field][lang], 48 if field == 'name' else 160) for lang in ['en','zh']), 'Missing bilingual '+field)
    check(text(m['author'],48) and text(m['license'],120), 'Author and license required')
    check(re.fullmatch('[A-Za-z0-9][A-Za-z0-9-]{0,38}',m['github']), 'Invalid GitHub login')
    check(m['category'] in ['character','animal','fantasy','other'], 'Bad category')
    check(isinstance(m['tags'], list) and len(m['tags']) <= 6 and all(text(t,20) for t in m['tags']), 'Bad tags')
    ver = version(m['version'])
    # Preserve the original fan-art notice only for the unchanged legacy artwork.
    # New contributors, replacement drawings and other skins need explicit permission.
    legacy_art = False
    if name == 'sakiko' and m['github'] == 'caticat' and m['license'] == 'Legacy fan art':
        old_files = tree(LEGACY,name)
        legacy_art = all(files.get(k) == oid for k,oid in old_files.items() if k != 'manifest.json')
        if legacy_art and rev != LEGACY:
            print('Legacy fan art: maintainer must review permissions and additional effects before merging.')
    if not legacy_art:
        check(m.get('rightsConfirmed') is True, 'Confirm redistribution rights')
    if base:
        check(m['github'].lower() == author.lower(), 'GitHub login must match PR author')
        if git('ls-tree', base, '--', name):
            old = read_manifest(tree(base, name))
            owner = old.get('github', 'caticat')
            check(owner.lower() == author.lower(), 'Pet ID taken. Only the original author can update it. Choose a different ID. / 宠物 ID 已占用，请更换 ID。')
            check(ver > version(old['version']), 'Increase version for updates')
    poses = m['poses']
    check(set(BASE) <= set(poses) <= set(BASE + list(EXTRA)), 'Expected 9 base poses and known optional poses only')
    speech = m.get('speech', {})
    events = {'hello','petted','waiting','celebrating','error','idle-full','reading','working-calm','peek','stretch'}
    check(isinstance(speech, dict) and set(speech) <= {'zh','en'}, 'Invalid speech language')
    for lines in speech.values():
        check(isinstance(lines, dict) and set(lines) <= events, 'Invalid speech event')
        for value in lines.values():
            pool = value if isinstance(value, list) else [value]
            check(1 <= len(pool) <= 5, 'Invalid speech count')
            for line in pool:
                check(text(line, 32) and len(line.encode('utf-16-le')) <= 64, 'Invalid speech text')
    motion = m.get('motion',{})
    check(isinstance(motion,dict),'Invalid motion')
    for key,low,high in [('seat',50,100),('sway',0,2)]:
        if key in motion:
            check(type(motion[key]) in (int,float) and low <= motion[key] <= high, 'Invalid motion.'+key)
    effects = motion.get('effects',{})
    check(isinstance(effects,dict) and set(effects)<=set(BASE+list(EXTRA)) and
          all(v in ('none','stars','heart','sweat','steam','surprise') for v in effects.values()), 'Invalid effect')
    decorations = m.get('motion',{}).get('decorations',{})
    check(isinstance(decorations,dict) and set(decorations)<=set(poses) and
          all(isinstance(v,list) and set(v)<={'fxL','fxR'} and isinstance(poses[k],dict) and
              set(v)<=set(poses[k]) for k,v in decorations.items()), 'Invalid decoration layer')
    bindings = m.get('motion',{}).get('bindings',{})
    check(isinstance(bindings,dict) and set(bindings) <= set(BASE + list(EXTRA)) and
          all(v in poses for v in bindings.values()), 'Invalid pose binding')
    sequences = m.get('motion',{}).get('sequences',{})
    check(isinstance(sequences,dict) and set(sequences) <= set(BASE+list(EXTRA)), 'Invalid event')
    for key,seq in sequences.items():
        check(isinstance(seq,dict) and set(seq) <= {'start','loop','end','repeat','variants','fps'},'Invalid phase')
        check(type(seq.get('fps',4)) is int and 1 <= seq.get('fps',4) <= 12, 'Invalid timeline speed')
        for stage,frames in seq.items():
            if stage != 'fps':
                check(isinstance(frames,list) and len(frames)<=24 and all(p in poses for p in frames), 'Invalid timeline frame')
    minimum = m.get('minPluginVersion','2.0.0' if sequences else '0.3.0')
    version(minimum)
    check(not sequences or version(minimum)>=(2,0,0), 'Timeline requires plugin 2.0.0')
    strips = m.get('motion',{}).get('strips',{})
    check(set(strips) <= set(poses), 'Missing animated pose')
    uses = {}
    for key, layers in list(poses.items()):
        if isinstance(layers,str):
            layers = poses[key] = {'body':layers}
        check('body' in layers and set(layers) <= set(LAYERS), 'Invalid pose '+key)
        clip = strips.get(key)
        if key in strips:
            check(clip['layer'] in layers and clip['layer'] in ('body','tail','fxL','fxR') and
                  type(clip['fps']) is int and 1 <= clip['fps'] <= 24 and
                  type(clip['frames']) is int and 2 <= clip['frames'] <= 32, 'Bad strip '+key)
        for layer,path in layers.items():
            frames = clip['frames'] if clip and clip['layer'] == layer else 1
            check(uses.setdefault(path,frames) == frames, 'Mixed strip and still: '+path)
    preview = m.get('preview',poses['idle-calm']['body'])
    check(uses.setdefault(preview,1) == 1, 'Preview must be a still')
    check(set(files) == set(uses) | {'manifest.json'}, 'Missing or unreferenced images')
    images = {}
    size = None
    for path, frames in uses.items():
        with Image.open(io.BytesIO(git('cat-file','blob',files[path]))) as im:
            check(im.format in ['PNG','GIF','WEBP'] and im.format.lower() == path.split('.')[-1].lower(), 'Format: '+path)
            check(im.width == frames*im.height and im.height <= 2048 and (frames == 1 or im.format == 'PNG'), 'Canvas: '+path)
            if path != preview or any(path in layers.values() for layers in poses.values()):
                size = size or im.height
                check(size == im.height, 'Mismatched canvases')
            check(getattr(im,'n_frames',1)*im.width*im.height <= 32000000, 'Too many pixels')
            im.load()
            images[path] = im.crop((0,0,im.height,im.height)).convert('RGBA').resize((144,144),Image.Resampling.LANCZOS)
    keys = BASE + list(EXTRA)
    if not any(k in poses or k in bindings or k in sequences for k in ('rising','falling','landing')):
        keys = keys[:-3]
    sheet = Image.new('RGB',(640,180*((len(keys)+3)//4)),'#f4f6fb')
    draw = ImageDraw.Draw(sheet)
    frames,report = [],[]
    for i,key in enumerate(keys):
        layers = poses.get(bindings.get(key,key)) or poses[EXTRA[key]]
        tile = Image.new('RGBA',(144,144))
        for layer in LAYERS:
            if layer in layers and (layer != 'blink' or key == 'sleeping'):
                tile.alpha_composite(images[layers[layer]])
        if key == 'working-calm':
            calm_frame = tile.tobytes()
        if key == 'working-stressed' and tile.tobytes() == calm_frame:
            report.append('working-stressed matches working-calm in the first frame. Check the difference at rest and with reduced motion.')
        body = images[layers['body']].getchannel('A').point(lambda v: 255 if v>=32 else 0).getbbox()
        check(body is not None,'Invisible body '+key)
        l,t,r,b = body
        if not i:
            center,height,floor = (l+r)/2,b-t,b
        if abs((l+r)/2-center)>14 or abs(b-floor)>14 or abs(b-t-height)>height*.2:
            report.append(key+' check scale/position '+str(body))
        if l==0 or t==0 or r==144 or b==144:
            report.append(key+' artwork touches canvas edge')
        card = Image.new('RGB',(160,180),'#f4f6fb')
        card.paste(tile,(8,4),tile)
        ImageDraw.Draw(card).text((8,152),key,fill='#152448')
        frames.append(card)
        x,y = i%4*160+8, i//4*180+4
        sheet.paste(tile,(x,y),tile)
        draw.text((x,y+147),key+(' *' if key not in poses else ''),fill='#152448')
        if i == 0:
            thumb = tile
    buf = io.BytesIO()
    thumb.save(buf,'PNG')
    check(len(buf.getvalue()) <= 131072,'Thumbnail too large')
    item = {k:m[k] for k in ('id','name','description','version','github','author','category','tags','license')}
    item['fallbacks'] = {k:v for k,v in EXTRA.items() if k not in poses}
    item.update(minPluginVersion=minimum,sequenceCount=len(sequences),animatedPreview=True)
    item.update(poseCount=len(poses), stripCount=len(strips), revision=rev, thumbnail=base64.b64encode(buf.getvalue()).decode(),
                updated=int(git('log','-1','--format=%ct',rev)))
    return item, sheet, buf.getvalue(),frames,report

def preview_roll(out,name,frames):
    frames[0].save(out/(name+'-poses.gif'),save_all=True,append_images=frames[1:],duration=650,loop=0)

def review(base, head, author, out):
    for ref in (base,head):
        check(re.fullmatch('[0-9a-f]{40}',ref), 'Use full commit IDs')
    paths = entries('diff','--no-renames','--name-only','-z',base+'...'+head)
    ids = {p.split('/')[0] for p in paths}
    check(len(ids)==1 and all('/' in p for p in paths), 'Submit one skin only')
    name = ids.pop()
    check(valid_id(name), 'Invalid or reserved pet ID. Choose a different ID. / 请更换宠物 ID。')
    # A new ID may have been taken after this branch was created.
    ancestor = git('merge-base',base,head).decode().strip()
    current = git('ls-tree',base,'--',name)
    if current:
        original = git('ls-tree',ancestor,'--',name)
        check(original, 'Pet ID already exists. Choose a different ID. / 宠物 ID 已被占用，请更换 ID。')
        check(original == current, 'Skin changed on main. Rebase before updating. / 皮肤已更新，请同步最新版本。')
    item,sheet,thumb,frames,report = inspect(head,name,base,author)
    out.mkdir(exist_ok=True)
    preview_roll(out,name,frames)
    (out/'alignment.txt').write_text('\n'.join(report) or 'No alignment warnings',encoding='utf-8')
    sheet.save(out/(name+'-16.png'))
    (out/(name+'.png')).write_bytes(thumb)
    speech = read_manifest(tree(head,name)).get('speech',{})
    (out/'speech.json').write_text(json.dumps(speech, ensure_ascii=False, indent=2),encoding='utf-8')
    print('Validated',name,item['version'],'by',author)

def publish():
    Path('previews').mkdir(exist_ok=True)
    items = []
    for name in sorted(entries('ls-tree','-dz','--name-only','HEAD')):
        if name in ['previews','.github','drafts']:
            continue
        item,sheet,thumb,frames,_ = inspect('HEAD',name)
        preview_roll(Path('previews'),name,frames)
        items.append(item)
        sheet.save('previews/'+name+'-16.png')
        Path('previews',name+'.png').write_bytes(thumb)
    body = json.dumps({'skins':items},ensure_ascii=False,indent=2).encode()+b'\n'
    check(items and len(body) <= 4*MiB,'Invalid catalog size')
    Path('catalog.json').write_bytes(body)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--review',nargs=3,metavar=('BASE','HEAD','AUTHOR'))
    args = parser.parse_args()
    if args.review:
        review(*args.review,Path('review'))
    else:
        publish()
