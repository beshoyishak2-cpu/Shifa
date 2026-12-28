# -*- coding: utf-8 -*-
"""456: the errand map pins crashed with 'e.sareePinIcon is not a function'.

The trip map calls the pin helper off the Leaflet object (L.sareePinIcon(L, ...)), but nothing
ever puts the helper on L, so the errand screen throws as soon as it draws the pickup pin and
falls into the error card. Two guards:
  1. sareeBaseMap puts the helper on L, and every map calls sareeBaseMap before drawing pins.
  2. the trip map call site falls back to its own divIcon pin if L still has no helper.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'

MAP = SRC / 'sareeMap.ts'
TRIP = SRC / 'PrivateTripMap.tsx'

# 1. attach the helper to the Leaflet object whenever a map is built
map_css = MAP.read_text(encoding='utf-8')
anchor = 'export const sareeBaseMap = (L: any, map: any, opts?: { google?: boolean }) => {\n'
guard = (
    anchor
    + "  try { if (L && !(L as any).sareePinIcon) (L as any).sareePinIcon = sareePinIcon; } catch { /* مش مشكلة */ }\n"
)
if guard in map_css:
    print('456: sareeBaseMap guard already present')
elif anchor in map_css:
    MAP.write_text(map_css.replace(anchor, guard, 1), encoding='utf-8')
    print('456: sareeBaseMap now puts sareePinIcon on L')
else:
    print('456: WARNING sareeBaseMap anchor not found, skipped')

# 2. the trip map call site: never call a missing helper
trip = TRIP.read_text(encoding='utf-8')
old = "icon:L.sareePinIcon(L, label, /064072/i.test(String(color)) ? 'navy' : 'orange')"
new = (
    "icon:(typeof L.sareePinIcon==='function'?L.sareePinIcon:"
    "(L:any,l:any,t:any)=>L.divIcon({className:'s3-trip-pin',"
    "html:'<span style=\"background:'+(t==='navy'?'#064072':'#ff5a1f')+'\">'+(l||'')+'</span>',"
    "iconSize:[32,38],iconAnchor:[16,36]}))(L, label, /064072/i.test(String(color)) ? 'navy' : 'orange')"
)
if old in trip:
    TRIP.write_text(trip.replace(old, new, 1), encoding='utf-8')
    print('456: trip map pin call now has a divIcon fallback')
else:
    print('456: trip map call site not the expected shape (already patched or different build)')
