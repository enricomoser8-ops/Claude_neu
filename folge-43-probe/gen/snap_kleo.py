# Snap-Liste fuer die Probe Folge 43 -> jsx/snap_kleo.jsx: je Szene kurz nach jedem Schluesselwort (+0,7 s) und kurz vor dem Schnitt (-0,3 s),
# dazu alle 2 s. Halbe Aufloesung, Cache leeren vor jeder 20er-Gruppe (Regel enno 13.11.).
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
TL = json.load(open(os.path.join(R, 'data', 'timeline.json')))
BASE = 'C:/Users/Enrico/Claude/Podcast-Folgen/Folge-43-Kleopatra/probe/'
NAME = 'Folge 43 Probe Einstieg (kleo43) (16x9)'
T = set()
for s in TL['scenes']:
    for v in s['k'].values():
        if s['start'] < v + 0.7 < s['end'] - 0.1: T.add(round(v + 0.7, 2))
    T.add(round(s['end'] - 0.3, 2))
t = 1.0
while t < TL['end']: T.add(round(t, 2)); t += 2.0
T = sorted(x for x in T if 0 < x < TL['end'] - 0.05)
src = open(os.path.join(R, 'jsx', 'snap_hubble.jsx')).read().split('\n')
src[2] = 'var BASE = "%s"; var T = %s; var NAME = "%s";' % (BASE, json.dumps(T), NAME)
src[0] = '// Standbilder der Master-Comp Folge 43 Probe -> out/png/ (halbe Aufloesung, nach jedem Schluesselwort, kurz vor jedem Schnitt, alle 2 s).'
open(os.path.join(R, 'jsx', 'snap_kleo.jsx'), 'w').write('\n'.join(src))
print(len(T), 'Zeitpunkte')
