from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import io
import json
import math
import os
import re
import shutil
import subprocess as sp
import unicodedata

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT, FPS = 1920, 1080, 30
CANVAS = (WIDTH, HEIGHT)
WHITE, INK, ACCENT, MUTED, FRAME = '#ffffff', '#151822', '#294579', '#494e5a', '#272831'
PORTRAIT = ((174, 51, 803, 1029), 839, 950, 64)
WIDE = ((54, 113, 1134, 967), 1210, 650, 54)
HOLD, TRAVEL = 108, 42
RESAMPLE = Image.Resampling.LANCZOS


def ffmpeg_path(override):
    if override:
        found = shutil.which(override)
        if not found:
            raise ValueError(f'FFmpeg executable not found: {override}')
        return found
    found = shutil.which('ffmpeg')
    if found:
        return found
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
        return get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        raise ValueError('Install FFmpeg or imageio-ffmpeg, or provide --ffmpeg.') from None


def media_frame(ffmpeg, clip, at=0):
    image = sp.check_output([
        ffmpeg, '-hide_banner', '-v', 'error', '-ss', str(at), '-i', str(clip),
        '-map', '0:v:0', '-frames:v', '1', '-vf',
        'scale=out_range=pc:flags=accurate_rnd+full_chroma_int,format=rgb24', '-f', 'image2pipe', '-vcodec', 'png', '-'
    ])
    if not image:
        raise ValueError(f'No video frame at {at}s in {clip}')
    return Image.open(io.BytesIO(image)).convert('RGB')


def load_spec(file):
    spec = json.loads(file.read_text(encoding='utf-8'))
    if not isinstance(spec, dict):
        raise ValueError('The manifest must be a JSON object.')
    for field in ('name', 'description', 'link'):
        if not isinstance(spec.get(field), str) or not spec[field].strip():
            raise ValueError(f'{field} must be non-empty text.')
        spec[field] = spec[field].strip()
    intro_chapter = spec.get('intro_chapter','Intro')
    if not isinstance(intro_chapter,str) or not intro_chapter.strip() or any(c in intro_chapter for c in '\r\n'):
        raise ValueError('intro_chapter must be single-line text.')
    spec['intro_chapter'] = intro_chapter.strip()
    if not isinstance(spec.get('icon'), str):
        raise ValueError('icon must be a path to the product icon.')
    spec['icon'] = file.parent / spec['icon']
    scenes = spec.get('scenes')
    if not isinstance(scenes, list) or not scenes:
        raise ValueError('Add at least one scene.')
    for scene in scenes:
        if not isinstance(scene, dict) or not isinstance(scene.get('clip'), str):
            raise ValueError('Each scene needs a clip path.')
        scene['clip'] = file.parent / scene['clip']
        for field in ('chapter', 'title', 'note'):
            if not isinstance(scene.get(field), str) or not scene[field].strip():
                raise ValueError(f'Each scene needs non-empty {field} text.')
            scene[field] = scene[field].strip()
        if '\n' in scene['chapter'] or '\r' in scene['chapter']:
            raise ValueError('Use a single line for each chapter name.')
        start, end = scene.get('start', 0), scene.get('end')
        if isinstance(start,bool) or not isinstance(start,(int,float)) or not math.isfinite(start) or start<0:
            raise ValueError(f'Invalid start time for {scene["clip"]}')
        if end is not None and (isinstance(end,bool) or not isinstance(end,(int,float)) or not math.isfinite(end) or end<=start):
            raise ValueError(f'End must be after start in {scene["clip"]}')
        if not scene['clip'].is_file():
            raise ValueError(f'Clip not found: {scene["clip"]}')
        scene['start'] = start
    for key in ('font','bold_font'):
        if key in spec:
            spec[key] = file.parent/spec[key]
    if spec.get('layout','auto') not in ('auto','portrait','wide'):
        raise ValueError('layout must be auto, portrait or wide.')
    return spec


class Typography:
    def __init__(self, spec):
        root = Path(os.environ.get('WINDIR', 'C:/Windows'))/'Fonts'
        hiragino = Path('/System/Library/Fonts/Hiragino Sans GB.ttc')
        choices = [
            (hiragino, hiragino, 2),
            (Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'),
             Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'), 0),
            (root/'msyh.ttc', root/'msyhbd.ttc', 0),
        ]
        if not any(any(unicodedata.east_asian_width(c) in ('W','F') for c in value)
                   for value in [spec['name'], spec['description']] +
                   [scene[k] for scene in spec['scenes'] for k in ('chapter','title','note')]):
            choices.extend([
                (Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
                 Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'), 0),
                (root/'segoeui.ttf', root/'segoeuib.ttf', 0),
            ])
        if 'font' in spec:
            self.normal = spec['font']
            self.bold = spec.get('bold_font', self.normal)
            self.bold_index = spec.get('bold_index',0)
        else:
            match = next((pair for pair in choices if pair[0].is_file() and pair[1].is_file()), None)
            if match is None:
                raise ValueError('No suitable installed font found. Set font to a local TTF, OTF or TTC file.')
            self.normal, self.bold, self.bold_index = match
        self.font_index = spec.get('font_index',0)

    def get(self, size, bold=False):
        return ImageFont.truetype(
            str(self.bold if bold else self.normal), size,
            index=self.bold_index if bold else self.font_index)


def wrap(value, face, width):
    groups = r'[^\W_]+(?:[-_.@:/][^\W_]+)*|\s+|.'
    lines = []
    for paragraph in value.splitlines():
        spaced = []
        for token in re.findall(groups, paragraph.replace('\t',' ')):
            if face.getlength(token) <= width and not any(
                    unicodedata.east_asian_width(c) in ('W','F') for c in token):
                spaced.append(token)
            else:
                spaced.extend(token)
        part = ''
        for token in spaced:
            candidate = part + token
            if part and face.getlength(candidate.rstrip()) > width:
                lines.append(part.rstrip())
                part = token.lstrip()
            else:
                part = candidate.lstrip()
        lines.append(part.rstrip())
    return lines


def sprite(value, typography, size, limit, fill, bold=False):
    for points in range(size, 13, -1):
        face = typography.get(points, bold)
        box = face.getbbox(value)
        if box[2]-box[0] <= limit:
            break
    else:
        raise ValueError(f'Text is too long to fit: {value}')
    left,top,right,bottom = box
    image = Image.new('RGBA', (right-left+6,bottom-top+6))
    ImageDraw.Draw(image).text((3-left,3-top), value, font=face, fill=fill)
    return image


def rounded_mask(size, radius):
    w,h = size
    hi = Image.new('L', (w*2,h*2))
    ImageDraw.Draw(hi).rounded_rectangle((0,0,w*2-1,h*2-1), radius=radius*2, fill=255)
    return hi.resize(size, RESAMPLE)


def blend_sprite(canvas, image, x, y, width=None, opacity=1.0):
    if opacity <= 0:
        return
    if width is not None:
        image = image.resize((width,max(1,round(image.height*width/image.width))), RESAMPLE)
    mask = image.getchannel('A')
    if opacity < 1:
        mask = mask.point(lambda value:round(value*opacity))
    canvas.paste(image,(round(x-image.width/2),round(y-image.height/2)),mask)


def lockup(spec, typography, layout):
    _,x,width,_ = layout
    logo = Image.open(spec['icon']).convert('RGBA')
    logo.thumbnail((180,180), RESAMPLE)
    tile = Image.new('RGBA',(180,180))
    tile.paste(logo,((180-logo.width)//2,(180-logo.height)//2))
    tile.putalpha(Image.composite(tile.getchannel('A'),Image.new('L',tile.size),rounded_mask(tile.size,40)))
    name = sprite(spec['name'], typography, 82, 1300, INK, True)
    link = re.sub(r'^https?://','',spec['link'],flags=re.I).rstrip('/')
    url = sprite(link, typography, 33, 960, ACCENT)
    base = []
    for image,from_y,to_y,finish_width in (
        (tile,336,164,50),
        (name,481,216,min(width-6, round(name.width*0.39))),
        (url,665,252,min(width-6, round(url.width*0.59))),
    ):
        base.append((image,(960,from_y),(x+finish_width/2,to_y),finish_width))
    return base


def draw_lockup(canvas, elements, progress, link_progress=None):
    for i,(image,start,end,finish_width) in enumerate(elements):
        t = link_progress if i==2 and link_progress is not None else progress
        x,y = [a+(b-a)*t for a,b in zip(start,end)]
        width = max(1, round(image.width+(finish_width-image.width)*t))
        blend_sprite(canvas,image,x,y,width)


def fitted_screen(resolution, bounds):
    x0,y0,x1,y1 = bounds
    sw,sh = resolution
    factor = min((x1-x0-20)/sw,(y1-y0-20)/sh)
    w,h = (max(2, int(side*factor)//2*2) for side in (sw,sh))
    return (round((x0+x1-w)/4)*2,round((y0+y1-h)/4)*2,w,h)


def label_rows(draw, lines, x, y, face, color, step):
    for line in lines:
        draw.text((x,y),line,font=face,fill=color,anchor='lt')
        y += step
    return y


def make_plate(scene, screen, layout, typography, elements, path):
    _,x,width,title_size = layout
    plate = Image.new('RGB', CANVAS, WHITE)
    draw_lockup(plate,elements,1)
    plate = plate.convert('RGBA')
    draw = ImageDraw.Draw(plate)
    sx,sy,w,h = screen
    corner = min(32, max(11,w//15))
    draw.rounded_rectangle((sx-9,sy-9,sx+w+8,sy+h+8), radius=corner+9,fill=FRAME)
    alpha = plate.getchannel('A')
    alpha.paste(rounded_mask((w,h),corner).point(lambda value:255-value),(sx,sy))
    plate.putalpha(alpha)
    draw = ImageDraw.Draw(plate)
    section = typography.get(29,True)
    section_lines = wrap(scene['chapter'],section,width)
    y = label_rows(draw,section_lines,x,316,section,ACCENT,42)+24
    for size in range(title_size,38,-2):
        title = typography.get(size,True)
        lines = wrap(scene['title'],title,width)
        if len(lines)<=2:
            break
    else:
        raise ValueError(f'Shorten the scene title: {scene["title"]}')
    y = label_rows(draw,lines,x,y,title,INK,round(size*1.23))+24
    note = typography.get(37 if layout==PORTRAIT else 32)
    lines = wrap(scene['note'],note,width)
    if y + len(lines)*(note.size+15) > 1016:
        raise ValueError(f'Shorten the narration for: {scene["title"]}')
    label_rows(draw,lines,x,y,note,MUTED,note.size+15)
    plate.save(path)


def video_options():
    return ['-an','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',
            '-r',str(FPS),'-fps_mode','cfr','-g','60','-bf','0','-video_track_timescale','30000']


def encode_scene(ffmpeg, scene, screen, plate, target, preview):
    x,y,w,h = screen
    graph = (
        f'[0:v]setpts=PTS-STARTPTS,fps={FPS},scale={w}:{h}:flags=lanczos,'
        f'setsar=1,pad={WIDTH}:{HEIGHT}:{x}:{y}:color=white[base];'
        '[base][1:v]overlay=0:0:format=yuv420[out]'
    )
    cmd = [ffmpeg,'-hide_banner','-v','error','-nostats','-progress','pipe:1',
           '-ss',str(scene['start']),'-i',str(scene['clip']),'-i',str(plate),
           '-filter_complex_threads','3','-filter_complex',graph,'-map','[out]']
    end = scene.get('end')
    length = end-scene['start'] if end is not None else None
    if preview:
        length = min(length,4) if length is not None else 4
    if length is not None:
        cmd.extend(['-t',str(length)])
    stdout = sp.check_output([*cmd,*video_options(),str(target)],text=True)
    frames = [int(value) for value in re.findall(r'(?m)^frame=(\d+)$',stdout)]
    count = frames[-1] if frames else 0
    if not count or (not preview and length is not None and abs(count-round(length*FPS))>2):
        raise ValueError(f'Clip does not cover the requested trim: {scene["clip"]}')
    return count


def spring(frames, stiffness, damping):
    position, speed = 0.0, 0.0
    values = [position]
    for _ in range(frames):
        for _ in range(16):
            speed += (stiffness*(1-position)-damping*speed)/480
            position += speed/480
        values.append(position)
    return [value/values[-1] for value in values]


def ease(value):
    value = max(0.0,min(1.0,value))
    return value*value*(3-2*value)


def opening(first, screen, layout, typography, spec, elements):
    template = Image.new('RGB',CANVAS,WHITE)
    draw_lockup(template,elements,0)
    face = typography.get(39)
    lines = wrap(spec['description'],face,1240)
    if len(lines)>2:
        raise ValueError('Shorten the intro description to one or two lines.')
    descriptions = [sprite(line,typography,39,1240,MUTED) for line in lines if line]
    def describe(canvas, progress=0):
        y = 592-22*(len(descriptions)-1)+24*progress
        for image in descriptions:
            blend_sprite(canvas,image,960,y,opacity=1-progress)
            y += 45
    describe(template)
    yield from (template for _ in range(HOLD))
    sx,sy,w,h = screen
    phone = first.crop((sx-10,sy-10,sx+w+10,sy+h+10))
    caption_x = layout[1]-12
    caption = first.crop((caption_x,300,WIDTH,HEIGHT))
    group = spring(TRAVEL,46,12.2)
    url = spring(TRAVEL-7,46,12.2)
    device = spring(TRAVEL-4,56,14.2)
    white_caption = Image.new('RGB',caption.size,WHITE)
    for i in range(1,TRAVEL):
        canvas = Image.new('RGB',CANVAS,WHITE)
        q = device[max(0,i-4)]
        if q>.001:
            frame = phone.resize(tuple(max(1,round(n*q)) for n in phone.size),RESAMPLE)
            cx = sx + w/2 - 38*(1-q)
            cy = sy + h/2 + 20*(1-q)
            canvas.paste(frame,(round(cx-frame.width/2),round(cy-frame.height/2)))
        describe(canvas,ease(i/10))
        fade = ease((i-18)/(TRAVEL-19))
        if fade>0:
            canvas.paste(Image.blend(white_caption,caption,fade),(caption_x,300+round(12*(1-fade))))
        draw_lockup(canvas,elements,group[i],url[max(0,i-7)])
        yield canvas
    yield first


def encode_intro(ffmpeg, frames, target):
    cmd = [ffmpeg,'-hide_banner','-v','error','-f','rawvideo','-pixel_format','rgb24',
           '-video_size',f'{WIDTH}x{HEIGHT}','-framerate',str(FPS),'-i','-',
           *video_options(),str(target)]
    with sp.Popen(cmd,stdin=sp.PIPE) as encoder:
        for frame in frames:
            encoder.stdin.write(frame.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise ValueError('FFmpeg could not render the opening.')


def chapter_file(path, name, markers, total):
    def escape(value):
        return re.sub(r'([\\;#=])',r'\\\1',value).replace('\n',' ')
    lines = [';FFMETADATA1',f'title={escape(name)}']
    for i,(frame,label) in enumerate(markers):
        end = markers[i+1][0] if i+1<len(markers) else total
        lines.extend(['[CHAPTER]','TIMEBASE=1/1000',
                      f'START={round(frame*1000/FPS)}',f'END={round(end*1000/FPS)}',f'title={escape(label)}'])
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8')


def render(ffmpeg, spec, output, preview, overwrite):
    if output.suffix.lower()!='.mp4':
        raise ValueError('Choose an .mp4 output path.')
    if output.exists() and not overwrite:
        raise ValueError(f'Output already exists: {output}. Use a new path or pass --overwrite.')
    if not spec['icon'].is_file():
        raise ValueError(f'Icon not found: {spec["icon"]}')
    scenes = spec['scenes'][:1] if preview else spec['scenes']
    typography = Typography(spec)
    first_frame = media_frame(ffmpeg,scenes[0]['clip'],scenes[0]['start'])
    setting = spec.get('layout','auto')
    layout = PORTRAIT if setting=='portrait' or (setting=='auto' and first_frame.width<first_frame.height) else WIDE
    elements = lockup(spec,typography,layout)
    output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix='.app-demo-',dir=output.parent) as temp:
        temp = Path(temp)
        intro_frames = HOLD+TRAVEL
        total = intro_frames
        markers = [(0,spec['intro_chapter'])]
        clips = [('intro.mp4',intro_frames)]
        previous_chapter = None
        for i,scene in enumerate(scenes):
            resolution = first_frame.size if i==0 else media_frame(ffmpeg,scene['clip'],scene['start']).size
            screen = fitted_screen(resolution,layout[0])
            plate = temp/'plate.png'
            name = f'scene-{i:03}.mp4'
            base = temp/name
            make_plate(scene,screen,layout,typography,elements,plate)
            count = encode_scene(ffmpeg,scene,screen,plate,base,preview)
            if i==0:
                first = media_frame(ffmpeg,base)
                encode_intro(ffmpeg,opening(first,screen,layout,typography,spec,elements),temp/'intro.mp4')
            if scene['chapter']!=previous_chapter:
                markers.append((total,scene['chapter']))
                previous_chapter = scene['chapter']
            clips.append((name,count))
            total += count
            print(f'{i+1}/{len(scenes)} {scene["title"]} ({count/FPS:.2f}s)',flush=True)
        concat = temp/'concat.txt'
        concat.write_text(''.join(f"file '{name}'\nduration {n/FPS:.9f}\n" for name,n in clips),encoding='utf-8')
        metadata = temp/'chapters.txt'
        chapter_file(metadata,spec['name'],markers,total)
        result = temp/'result.mp4'
        sp.run([ffmpeg,'-hide_banner','-v','error','-f','concat','-safe','1','-i',str(concat),
                '-f','ffmetadata','-i',str(metadata),'-map','0:v:0','-map_metadata','1','-map_chapters','1',
                '-c','copy','-video_track_timescale','30000','-movflags','+faststart',str(result)],check=True)
        if overwrite:
            os.replace(result,output)
        else:
            os.link(result,output)
    print(f'{output} | {total/FPS:.2f}s | {len(markers)} chapters',flush=True)


def main():
    cli = argparse.ArgumentParser(description='Render an app walkthrough from a JSON manifest and edited screen recordings.')
    cli.add_argument('manifest',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('--preview',action='store_true',help='Render the opening and up to four seconds of the first scene.')
    cli.add_argument('--ffmpeg',help='FFmpeg binary on PATH or at an explicit path.')
    cli.add_argument('--overwrite',action='store_true',help='Replace the output after a successful render.')
    args = cli.parse_args()
    try:
        render(ffmpeg_path(args.ffmpeg),load_spec(args.manifest.resolve()),args.output.resolve(),args.preview,args.overwrite)
    except (ValueError, OSError, sp.CalledProcessError) as error:
        cli.exit(1,f'{error}\n')


if __name__=='__main__':
    main()
