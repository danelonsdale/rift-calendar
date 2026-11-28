"""Build the live schedule: base plan + data/overrides.json -> rift.ics, schedule.json, page/index.html.

Run from the repo root:  python3 engine/build.py
Override ops (applied in file order), all dates ISO YYYY-MM-DD:
  {"op":"done",   "date":D, "actual":"what was ridden/lifted"}
  {"op":"missed", "date":D}
  {"op":"move",   "from":A, "to":B, "why":"..."}      # moves A's ride (and strength unless "ride_only":true) onto B, replacing B's ride
  {"op":"swap",   "a":A, "b":B}                        # swaps the whole sessions of two days
  {"op":"replace","date":D, "ride":..., "rideNote":..., "str":..., "min":N, "why":"..."}
  {"op":"drop",   "date":D, "why":"..."}               # session removed, day becomes rest
  {"op":"shoot_week","start":MONDAY}                   # applies the shoot-week floor to that Mon-Sun
  {"op":"note",   "date":D, "text":"..."}
"""
import json, sys, os, datetime as dt
sys.path.insert(0, os.path.dirname(__file__))
from base import base_days

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE_URL = 'https://claude.ai/artifact/TkFsWafNs4jhYQ52693UWU'
DOC_URL = 'https://claude.ai/artifact/VZrcpN2kVqgkvq57td7rSm'

def load(p, default):
    try:
        return json.load(open(os.path.join(ROOT, p)))
    except FileNotFoundError:
        return default

def build():
    days = base_days()
    by = {d['date']: d for d in days}
    for d in days:
        d.update(status='planned', actual='', base_title=d['title'])
    ops = load('data/overrides.json', [])
    for o in ops:
        op = o['op']
        if op == 'done':
            d = by[o['date']]; d['status'] = 'done'; d['actual'] = o.get('actual', '')
        elif op == 'missed':
            by[o['date']]['status'] = 'missed'
        elif op == 'move':
            a, b = by[o['from']], by[o['to']]
            b['ride'], b['rideNote'], b['min'] = a['ride'], a['rideNote'], a['min']
            if not o.get('ride_only') and a['str']:
                b['str'] = a['str']
            b['notes'] = b['notes'] + [f"Moved here from {o['from']}" + (f": {o['why']}" if o.get('why') else '')]
            b['status'] = 'planned'
            wd = dt.date.fromisoformat(o['to']).strftime('%a %b %-d')
            a['notes'] = a['notes'] + [f"Moved to {o['to']}"]
            a['ride'], a['rideNote'], a['min'] = f"Moved to {wd}", '', 0
            if not o.get('ride_only'):
                a['str'] = ''
            a['status'] = 'moved'
        elif op == 'swap':
            a, b = by[o['a']], by[o['b']]
            for k in ('ride', 'rideNote', 'min', 'str'):
                a[k], b[k] = b[k], a[k]
            a['notes'] = a['notes'] + [f"Swapped with {o['b']}"]
            b['notes'] = b['notes'] + [f"Swapped with {o['a']}"]
        elif op == 'replace':
            d = by[o['date']]
            for k in ('ride', 'rideNote', 'str', 'min'):
                if k in o: d[k] = o[k]
            if o.get('why'): d['notes'] = d['notes'] + [o['why']]
        elif op == 'drop':
            d = by[o['date']]
            d.update(ride='Rest', rideNote='', str='', min=0)
            d['notes'] = d['notes'] + [f"Dropped" + (f": {o['why']}" if o.get('why') else '')]
        elif op == 'shoot_week':
            s = dt.date.fromisoformat(o['start'])
            plan = ['Off the bike', 'Z2 45–60 min (trainer, before call or at wrap)', 'Z2 45–60 min (trainer)',
                    'Z2 45–60 min (trainer)', 'Off the bike', 'Long ride if you have the day off; otherwise rest', 'Rest']
            for i in range(7):
                k = (s + dt.timedelta(days=i)).isoformat()
                if k not in by: continue
                d = by[k]
                d.update(ride=plan[i], rideNote='Shoot week: hold the floor, don\'t make up hours.' if i in (1, 2, 3) else '',
                         str='Strength C: full body (30 min)' if i == 4 else '', min=50 if i in (1, 2, 3) else 0)
                d['notes'] = d['notes'] + ['Shoot week']
        elif op == 'note':
            by[o['date']]['notes'] = by[o['date']]['notes'] + [o['text']]
        else:
            raise ValueError(f'unknown op {op}')
    # titles
    for d in days:
        if d['date'] == '2027-07-24':
            core = d['ride']
        else:
            short = d['ride']
            s = d['str']
            if short.startswith('Off') or short in ('Rest',):
                short = ('Off · ' + s.split(':')[0].split(',')[0]) if s else short
            elif s and not s.startswith('Mobility'):
                short += ' + ' + s.split(':')[0].split(',')[0]
            core = f"W{d['wk']} · {short}"
        mark = {'done': '✓ ', 'missed': '✗ ', 'moved': '↪ '}.get(d['status'], '')
        d['title'] = mark + core
    return days

def esc(s):
    return s.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')

def fold(line):
    b = line.encode('utf-8'); out = []
    while len(b) > 75:
        cut = 75 if not out else 74
        while (b[cut] & 0xC0) == 0x80: cut -= 1
        out.append(b[:cut].decode()); b = b[cut:]
    out.append(b.decode())
    return '\r\n '.join(out)

def write_ics(days):
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//rift-calendar//EN', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
         'X-WR-CALNAME:Rift Training', 'X-WR-TIMEZONE:America/New_York',
         'REFRESH-INTERVAL;VALUE=DURATION:PT1H', 'X-PUBLISHED-TTL:PT1H']
    for d in days:
        ds = d['date'].replace('-', '')
        nd = (dt.date.fromisoformat(d['date']) + dt.timedelta(days=1)).strftime('%Y%m%d')
        url = f"{PAGE_URL}#d{ds}"
        desc = [d['ride']]
        if d['rideNote']: desc.append(d['rideNote'])
        if d['str']: desc.append(d['str'])
        if d['actual']: desc.append('Logged: ' + d['actual'])
        desc += d['notes']
        desc.append(f"Week {d['wk']} · {d['ph']}" + (' · Recovery week' if d['rec'] else ''))
        desc.append(url)
        L += ['BEGIN:VEVENT', f'UID:rift-{ds}@rift-calendar', f'DTSTAMP:{stamp}', f'DTSTART;VALUE=DATE:{ds}',
              f'DTEND;VALUE=DATE:{nd}', 'SUMMARY:' + esc(d['title']), 'DESCRIPTION:' + esc('\n'.join(desc)),
              'URL;VALUE=URI:' + url, 'TRANSP:TRANSPARENT', 'END:VEVENT']
    L.append('END:VCALENDAR')
    open(os.path.join(ROOT, 'rift.ics'), 'w', newline='').write('\r\n'.join(fold(x) for x in L) + '\r\n')

def write_page(days):
    t = open(os.path.join(ROOT, 'page/template.html')).read()
    t = t.replace('__DAYS__', json.dumps(days, ensure_ascii=False)).replace('__DOC__', DOC_URL)
    open(os.path.join(ROOT, 'page/index.html'), 'w').write(t)

if __name__ == '__main__':
    days = build()
    json.dump(days, open(os.path.join(ROOT, 'schedule.json'), 'w'), ensure_ascii=False, indent=0)
    write_ics(days)
    write_page(days)
    print(f"built {len(days)} days; {sum(d['status']=='done' for d in days)} done, "
          f"{sum(d['status']=='missed' for d in days)} missed, {sum(d['status']=='moved' for d in days)} moved")
