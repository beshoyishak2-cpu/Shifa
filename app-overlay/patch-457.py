# -*- coding: utf-8 -*-
"""457: the errand map («اطلب مشوار») drew the app-palette map while order tracking draws real
Google. The trip map never asked for Google — it called sareeBaseMap without {google:true},
so it always took the free vector/OSM path. This makes it ask for the same base map as the
tracking screen (and the address picker), keeping the existing 9s fallback intact.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRIP = ROOT / 'src' / 'PrivateTripMap.tsx'

old = 'sareeBaseMap(L,m);'
new = 'sareeBaseMap(L,m,{google:true});'

trip = TRIP.read_text(encoding='utf-8')
if new in trip:
    print('457: trip map already asks for the Google base map')
elif old in trip:
    TRIP.write_text(trip.replace(old, new, 1), encoding='utf-8')
    print('457: trip map now uses the same Google base map as order tracking')
else:
    print('457: WARNING trip map call site not found, nothing changed')
