"""Base 34-week plan for The Rift (200 km, 2027-07-24). Do not edit to log workouts; use data/overrides.json."""
import json, datetime as dt

START = dt.date(2026, 11, 30)
LEAD_IN = dt.date(2026, 11, 28)  # plan actually began Sat Nov 28; weekend folds into week 1
RACE = dt.date(2027, 7, 24)

W = [(1,'Prep',4,1.5,0),(2,'Prep',5,2,0),(3,'Prep',6,2,0),(4,'Prep',3.5,1.5,1),
 (5,'Base 1',6,2.5,0),(6,'Base 1',7,3,0),(7,'Base 1',7.5,3,0),(8,'Base 1',4.5,2,1),
 (9,'Base 1',7,3,0),(10,'Base 1',7.5,3.5,0),(11,'Base 1',8,3.5,0),(12,'Base 1',5,2,1),
 (13,'Base 2',7.5,3.5,0),(14,'Base 2',8,4,0),(15,'Base 2',8.5,4,0),(16,'Base 2',5,2.5,1),
 (17,'Base 2',8.5,4.5,0),(18,'Base 2',9,4.5,0),(19,'Base 2',9,5,0),(20,'Base 2',5.5,3,1),
 (21,'Build',9.5,5,0),(22,'Build',10,5.5,0),(23,'Build',10.5,6,0),(24,'Build',6,3,1),
 (25,'Build',10.5,6,0),(26,'Build',11,6.5,0),(27,'Build',11.5,7,0),(28,'Build',6.5,3,1),
 (29,'Specific',11,7,0),(30,'Specific',12,8,0),(31,'Specific',10,6,0),
 (32,'Taper',8,4,0),(33,'Taper',6,3,0),(34,'Taper',3,1,0)]

def r15(m): return max(30, int(round(m/15.0))*15)
def fmt(m):
    h, mm = divmod(m, 60)
    if h and mm: return f"{h}h{mm:02d}"
    if h: return f"{h} h"
    return f"{mm} min"
def fh(x): return (f"{x:g} h")

STR = {'A':'Strength A: lower + pull (40 min)','B':'Strength B: upper + core (40 min)',
       'C':'Strength C: full body (30 min)'}

def quality(wk, ph, rec):
    if rec: return ('Z2 easy with 4 × 30 s spin-ups', 'Recovery week: keep it easy.')
    if wk in (1,13,21): return ('FTP test (20-min protocol)', 'Warm up 20 min, then a 20-min all-out effort. FTP = 95% of average power. Update your zones.')
    if ph=='Prep': return ('Z2 steady', 'Conversational pace the whole ride.')
    if ph=='Base 1': return ('Tempo 3 × 15 min Z3', '5 min easy between efforts. Z3 = 76–90% FTP.')
    if ph=='Base 2':
        if wk<=15: return ('Sweet spot 2 × 20 min', '88–94% FTP, 5 min easy between.')
        return ('Sweet spot 3 × 20 min', '88–94% FTP, 5 min easy between.')
    if ph=='Build': return ('Threshold 3 × 12 min Z4', '95–105% FTP, 6 min easy between.')
    if ph=='Specific': return ('Gravel tempo 3 × 20 min Z3', 'Ride the efforts on climbs if you are outdoors.')
    if wk==32: return ('4 × 4 min Z4', 'Short and sharp. Leave fresh.')
    if wk==33: return ('3 × 3 min Z4', 'Short and sharp. Leave fresh.')

def thu_q(wk, ph, rec):
    if ph=='Build' and not rec and wk!=21:
        return ('VO2 5 × 4 min Z5', '106–120% FTP, 4 min easy between. Stop if power fades more than 5%.')
    return ('Z2 steady', 'Conversational pace.')

def long_note(wk, ph, rec):
    if wk==30: return 'RACE SIMULATION: full race kit, race food at 80–90 g carbs/h, about 2,000 m of climbing. Checkpoint: fine to ride easy tomorrow.'
    if wk==27: return 'CHECKPOINT: outdoor gravel, 1,500 m+ of climbing, 80–90 g carbs/h. No bonk, no GI trouble.'
    if wk==19: return 'CHECKPOINT: 5 h at Z2, fueling 60–80 g/h.'
    if wk==11: return 'CHECKPOINT: 3.5 h at Z2. Should feel like you could do another hour.'
    if ph in ('Prep','Base 1'): return 'Z2. Trainer is fine if the weather is bad. Carbs 60 g/h on rides over 90 min.'
    if ph=='Base 2': return 'Z2, outdoors when you can. Practice race food at 60–80 g carbs/h.'
    if ph in ('Build','Specific'): return 'Outdoor gravel. Z2 with Z3 allowed on climbs. Race food at 80–90 g carbs/h.'
    return 'Z2, relaxed. Check the race bike and kit.'

def base_days():
  days = []
  for d, ride, note, m in [
      (LEAD_IN, 'Z2 ride 60–75 min', 'Plan start. Easy outdoor Z2.', 70),
      (LEAD_IN + dt.timedelta(days=1), 'Z2 60 min', 'Conversational pace. Climbs under ~180 W.', 60)]:
      days.append({'date': d.isoformat(), 'wk': 1, 'ph': 'Prep', 'rec': False, 'ride': ride, 'rideNote': note,
                   'str': '', 'notes': [], 'title': f"W1 · {ride}", 'min': m})
  for (wk, ph, h, l, rec) in W:
      ws = START + dt.timedelta(weeks=wk-1)
      rem = (h - l) * 60
      if ph in ('Build','Specific'): wts = (.25,.2,.2,.35)
      else: wts = (.3,.2,.2,.3)
      tue, wed, thu, sun = [r15(rem*x) for x in wts]
      if wk in (1,13,21): tue = max(tue, 60)
      for dow in range(7):
          d = ws + dt.timedelta(days=dow)
          if d > RACE: continue
          day = {'date': d.isoformat(), 'wk': wk, 'ph': ph, 'rec': bool(rec), 'ride': '', 'rideNote': '', 'str': '', 'notes': [], 'title': '', 'min': 0}
          strength = None
          if wk == 34:
              plan = {0: ('Travel to Iceland. Rest.', 0, '', ''),
                      1: ('Easy spin 60–90 min; check the bike', 75, 'Z1–Z2 only. Make sure everything survived the flight.', ''),
                      2: ('Z2 45 min, short course preview', 45, 'Easy. Look at the gravel and the first river crossing if you can.', ''),
                      3: ('Rest. Packet pickup, food prep', 0, '', ''),
                      4: ('Openers 30 min: 3 × 1 min hard', 30, 'Easy spin with 3 × 1 min at about 110% FTP. Big carb dinner, bottles mixed, bike ready.', ''),
                      5: ('RACE DAY: The Rift 200 km', 0, 'Start steady and ride Z2 for the first 70 km of climbing. Eat 80–90 g carbs/h from the first hour. Layers on before you get cold.', '')}
              t, m, note, _ = plan[dow]
              day['ride'] = t; day['rideNote'] = note; day['min'] = m
              day['title'] = t if dow==5 else f"W34 · {t}"
          else:
              if dow == 0:
                  day['ride'] = 'Off the bike'
                  if rec: strength = 'Strength C, light: 2 sets each, nothing to failure'
                  elif ph in ('Specific',): strength = 'Strength A, 2 sets each, nothing to failure'
                  elif wk==32: strength = 'Strength C, light: 2 sets each'
                  elif wk==33: strength = 'Strength B, upper body only, 2 sets'
                  else: strength = STR['A']
              elif dow == 1:
                  q, n = quality(wk, ph, rec)
                  day['ride'] = f"Trainer {fmt(tue)}: {q}"; day['rideNote'] = n; day['min'] = tue
              elif dow == 2:
                  day['ride'] = f"Z2 {fmt(wed)}"; day['rideNote'] = 'Conversational pace.'; day['min'] = wed
                  if not rec and wk < 32:
                      strength = 'Strength B, 2 sets each' if ph=='Specific' else STR['B']
              elif dow == 3:
                  q, n = thu_q(wk, ph, rec)
                  day['ride'] = f"Trainer {fmt(thu)}: {q}" if q!='Z2 steady' else f"Z2 {fmt(thu)}"; day['rideNote'] = n; day['min'] = thu
              elif dow == 4:
                  day['ride'] = 'Off the bike'; strength = 'Mobility 15 min'
              elif dow == 5:
                  day['ride'] = f"Long ride {fh(l)}"; day['rideNote'] = long_note(wk, ph, rec); day['min'] = int(l*60)
              elif dow == 6:
                  if ph in ('Build','Specific') and not rec:
                      day['ride'] = f"Back-to-back Z2 {fmt(sun)}"; day['rideNote'] = 'Tired legs on purpose. Keep it truly easy.'
                  else:
                      day['ride'] = f"Z2 {fmt(sun)}"; day['rideNote'] = 'Conversational pace.'
                  day['min'] = sun
                  if ph in ('Prep','Base 1') and not rec: strength = STR['C']
              if strength: day['str'] = strength
              # one-line title
              short = day['ride']
              if dow in (0,4):
                  short = ('Off · ' + strength.split(':')[0].split(',')[0]) if strength else 'Off'
              elif strength and not strength.startswith('Mobility'):
                  short += ' + ' + strength.split(':')[0].split(',')[0]
              day['title'] = f"W{wk} · {short}"
              if rec and dow==0: day['notes'].append('Recovery week: about 60% of normal volume. Sleep and eat well.')
          # checkpoints / milestones
          ds = d.isoformat()
          extra = {
            '2026-11-30': 'Book a DEXA scan this week.',
            '2026-12-01': 'Baseline: weight, waist at the navel, max strict pull-ups.',
            '2027-02-23': 'Checkpoint: max pull-ups (target +3 over baseline). FTP target +5–10%.',
            '2027-04-12': 'DEXA #2. Target: fat down, lean mass within 2 lb of baseline.',
            '2027-04-19': 'Cut ends. Eat at maintenance from today, scaled to training load.',
            '2027-06-07': 'Gear lock: tires, gearing, bags, clothing all final by now.',
            '2027-07-05': 'Taper starts. Volume drops; keep a little intensity.',
            '2027-07-12': 'Shift sleep earlier each night. Iceland is 4 h ahead of New York.',
          }
          if ds in extra: day['notes'].append(extra[ds])
          days.append(day)
  return days
