"""Delivery is selected per spoken cue, independently of artwork and plot."""
import re

# Seconds of room for a normal boundary, a reaction, and a reveal; speech multiplier.
# These are suggested targets, not commands to compress an existing performance.
PACINGS = {
    'balanced': (.28, .44, .65, 1.00),
    'bright':   (.18, .29, .41, 1.04),
    'wonder':   (.32, .54, .72, .98),
    'explain':  (.34, .46, .56, .99),
    'urgent':   (.14, .23, .34, 1.06),
    'suspense': (.40, .68, 1.05, .97),
    'tender':   (.42, .63, .81, .96),
}
MOOD_PACE = {'urgent':'urgent', 'fear':'urgent', 'laugh':'bright',
             'sad':'tender', 'whisper':'tender', 'horror':'suspense', 'calm':'explain'}
BEATS = ('auto','link','reaction','reveal')
MOOD_SPEED={'normal':1,'calm':.94,'whisper':.93,'fear':1.045,'urgent':1.085,'sad':.92,'laugh':1.025,'horror':.94}
QUESTION = re.compile(r'(?:[?？]|(?:ไหม|มั้ย|หรือเปล่า|หรือยัง|เหรอ|หรอ|หรือไม่)(?:นะ)?(?:ครับ|คะ|จ๊ะ|ล่ะ|เนี่ย)?)$')

def speech_speed(row,base,rate):
    if 'speed' in row:
        return float(row['speed'])
    return min(1.19,max(.8,MOOD_SPEED[row['mood']]*base*rate))

def phrases(row, number):
    """Split only at deliberate, unambiguous phrase boundaries. Keep the cue intact."""
    rest = row['text'].strip()
    cuts = row.get('breaks', [])
    if not isinstance(cuts, list) or len(cuts)>5:
        raise ValueError(f'Line {number} expects a list of at most five breaks')
    parts = []
    for cut in cuts:
        if not isinstance(cut,dict) or set(cut) != {'after','pause'}:
            raise ValueError(f'Line {number} needs after and pause for every break')
        after, gap = cut['after'], cut['pause']
        if type(gap) not in (float,int) or not 0<=gap<=10:
            raise ValueError(f'Line {number} invalid internal pause')
        if not isinstance(after,str) or not after.strip() or rest.count(after)!=1:
            raise ValueError(f'Line {number} break must match a unique phrase in the remaining text')
        end = rest.index(after) + len(after)
        if not rest[end:].strip() or not rest[end].isspace():
            raise ValueError(f'Line {number} put a space at each break between phrases')
        parts.append((rest[:end].strip(),gap))
        rest = rest[end:].lstrip()
    return parts+[(rest,0)]

def check_pace(value,where):
    if not isinstance(value,str) or (value!='auto' and value not in PACINGS):
        raise ValueError(f'{where} invalid pace, choose auto or '+', '.join(PACINGS))

def direction(plan, i):
    lines=plan['lines']
    row=lines[i]
    following=lines[i+1] if i+1<len(lines) else None
    mood=row['mood']
    pace=row.get('pace')
    if pace is None:
        pace=MOOD_PACE.get(mood,plan.get('pace','auto'))
    if pace=='auto':
        pace=MOOD_PACE.get(mood,'balanced')
    normal,reaction,reveal,rate=PACINGS[pace]
    beat=row.get('beat','auto')
    if 'pause' in row:
        gap,reason=row['pause'],'manual'
    elif beat!='auto':
        gap,reason={'link':max(.09,normal*.48),'reaction':reaction,'reveal':reveal}[beat],beat
    elif not following:
        gap,reason=.7,'end'
    elif QUESTION.search(row['text'].rstrip(' ”"’')):
        gap,reason=(normal+reaction)/2,'question'
    elif following['voice']!=row['voice']:
        gap,reason=normal+min(.085,normal*.22),'speaker'
    else:
        gap,reason=normal,'phrase'
    # An expressive take already has its own mood speed. Avoid doubling the effect.
    factor=rate if mood=='normal' else 1.
    return dict(pace=pace,reason=reason,pause=round(gap,4),rate=factor)

def inserted(target, tail, head, sr, manual=False):
    """Count existing quiet edges towards automatic rests, never trim recorded speech."""
    samples=round(target*sr)
    return samples if manual else max(0,samples-tail-head)
