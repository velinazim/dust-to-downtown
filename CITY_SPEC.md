# city.json — how an episode is described

Every episode is one file, `cities/<slug>/city.json`. The engine draws everything from it; the map
(land, water, hills) comes from real data and is generated automatically (`geo.json`).
All coordinates are **[lat, lon]** (latitude first). All visible text is bilingual `{"en": "...", "tr": "..."}`.
Years: negative = BC, positive = AD.

## Accuracy rules (non-negotiable)

1. Every date, population figure and location must come from a source you actually opened. Record each in
   `research.md` with the source next to it. When sources disagree, give the range and pick the mainstream figure.
2. Population before modern censuses = scholarly estimate; never invent precision. Leave `population` out of a
   segment when there is no reasonable estimate.
3. Coordinates: landmarks from their Wikipedia/OSM coordinates; walls/roads/districts traced from historical-map
   descriptions and known gates/landmarks. Walls must run on land and end at the shore/river.
4. Things that existed but whose exact footprint is unknown: draw a plausible simplified area and say so in
   `research.md`. Never place a named building where it was not.
5. Sensitive history (wars, massacres, plagues): state it plainly and neutrally in the subtitle; no graphic wording.

## Top level

```json
{
  "slug": "london",
  "name": {"en": "London", "tr": "Londra"},
  "intro": {"en": "2,000 Years in 15 Minutes", "tr": "15 Dakikada 2.000 Yıl"},
  "intro_seconds": 4.5,
  "seed": 47,
  "geo": {"bbox": [51.28, -0.52, 51.70, 0.33], "cell_m": 80},
  "view": {"azimuth_deg": 0, "pitch_deg": 46, "fov": 34},
  "render": {"vertical_exaggeration": 3.0},
  "segments": [...], "districts": [...], "walls": [...], "landmarks": [...],
  "bridges": [...], "roads": [...], "open_spaces": [...], "fires": [...],
  "camps": [...], "smoke": [...], "labels": [...], "geo_edits": [...],
  "youtube": {...}, "sources": [{"title": "...", "url": "..."}]
}
```

- `geo.bbox` = [south, west, north, east]; must contain everything the camera ever shows (at 40 km camera distance the
  view reaches ~25 km north and ~35 km sideways of the target). `cell_m` 60–120 (bigger bbox → bigger cells).
- `geo.core_bbox` + `core_cell_m` (30): a fine terrain layer around the old city, used whenever the camera is close
  (< ~8 km). Always set it for big cities; make it cover every close-up camera view.
- `geo.rivers_keep`: e.g. `["Thames"]` — only area-mapped rivers whose name contains one of these (plus anything tidal)
  are drawn as water. Small streams and canals become thin "beach" ribbons at this scale, so leave them out.
- `geo.lakes_from`: year from which lakes/reservoirs (from OSM, ≥ 0.02 km²) appear. Use it when most lakes are modern
  (reservoirs, park lakes); omit it for natural lakes (they are then part of the base map from the start).
- Docks and other dug water go in `timed_water` (below), never as static water.
- Land made by filling (Boston's Back Bay, harbour fill) goes in `timed_water` with `"fill": true` and `"to"` = the year it is land
  (`from` is ignored; the sheet shows from the very start). The polygon must lie on modern land. Buildings inside it (and
  within ~15 m) are delayed until just after `to`; trees are never placed in fills. See cities/boston/_build.py, which clips
  fill zones to the modern land in geo.json.
- `render.ground: "desert"` (+ `render.hi_m: [from, to]` metres for the rocky high-ground shading, default [80, 400],
  and `render.trees: 0..1` = fraction of trees kept): sandy desert palette for cities like Las Vegas. Omit for green land.
- `view.azimuth_deg`: 0 = camera south of the city looking north. Choose the direction that puts the main
  water (river/sea) across the frame and the old core in the middle.
- `geo_edits`: historical water/land the modern map lacks or has extra (filled harbours, reclaimed land):
  `{"op": "water"|"land", "poly": [[lat,lon],...]}`.

## cold_open (optional) — the finished city first

(Since 31 Dec 2026 the `kicker` is a curiosity line, not a label: RUNBOOK section L. The example below shows the format only.)

```json
"cold_open": {"seconds": 7, "hold": 4.5, "kicker": {"en": "2,700 years · from Byzantion to megacity", "tr": "…"},
              "camera": {"center": [41.02, 28.975], "dist_km": 14}}
```

Placed before the timeline: `hold` s on today's city (slow push-in, "<CITY> TODAY" + the last population figure,
`kicker` on top), then a fast rewind (year counter running backwards) to the first segment's camera. Every chapter
and the total length shift by `seconds`; Shorts ignore it. With a cold open keep `intro_seconds` ≈ 3.
Optional `"target_s": [360, 660]` changes the validator's length target; `tools/retime.py <slug> <seconds>` scales a
finished episode to a new length. `youtube.thumb.style = "v2"`: `line2` on top (e.g. "667 BC → TODAY"), huge
`line1` at the bottom; use a daylight `extra` (no `mood=golden`).

## segments — the timeline (this is the script)

Played in order. Each segment = a span of years shown over `seconds`. Years may jump between segments.

```json
{"from": 43, "to": 60, "seconds": 22,
 "era": {"en": "Roman", "tr": "Roma"}, "city_name": {"en": "Londinium", "tr": "Londinium"},
 "title": {"en": "Londinium Is Founded", "tr": "Londinium Kuruluyor"},
 "sub": {"en": "AD 47–50: Romans bridge the Thames and lay out a trading town", "tr": "MS 47–50: Romalılar Thames'e köprü kurar, bir ticaret kasabası kurulur"},
 "population": [1000, 10000],
 "camera": {"center": [51.511, -0.088], "dist_km": 4.0},
 "chapter": {"en": "Roman Londinium", "tr": "Roma Londinium'u"}}
```

- Target total **8–10 minutes (480–600 s) for new episodes** (since 12 Nov 2026; older ones ran 13–16 min), 35–50 segments,
  titled segments 9–14 s each.
  Quiet "time passes" segments without `title` (5–10 s) between big events are good pacing.
- `title` ≤ 34 characters, `sub` ≤ 95 characters, one concrete fact with a date.
- `population`: [start, end] of the segment, or one number. Give it on **every** segment that has a sourced estimate
  (a range's midpoint, or the nearest estimate held through a short segment, or interpolation between two sourced
  points — note which in research.md). The counter never disappears; a segment without a figure shows "—", so keep
  those to periods where scholars really give no number.
- The last segment must end in the **current year** (e.g. `"to": 2026`) with the latest official estimate; the year
  counter reaches it before the video ends.
- `camera`: where the camera is centred at the middle of the segment, and how far (km). Start close
  (2–5 km) on the first settlement and pull back as the city grows (up to ~40 km for a modern metropolis).
  Change gradually; big jumps look jerky. Segments without a camera keep the previous one.
- `chapter`: marks YouTube chapters (6–12 per episode, ≥10 s apart).

## districts — where buildings appear

```json
{"name": "Roman city", "style": "roman", "poly": [[lat,lon],...], "from": 50, "to": 120,
 "density": 0.8, "grow_from": [51.511, -0.088], "grain_m": 60, "grid_deg": 20, "fade": [410, 450, 0.1]}
```

- Buildings grow from `grow_from` outwards between `from` and `to`.
- A later district overlapping an earlier one **replaces** its buildings automatically when it grows.
- `fade`: [year_start, year_end, fraction_kept] = decline/abandonment (survivors form clusters).
- `style`: ancient, roman, celtic, medieval, stone, ottoman, georgian, industrial, victorian, suburb, modern, highrise.
- `grain_m` = spacing; default per style (60 m old towns … 150 m highrise). For huge modern suburbs use 150–250.
- Budget: the validator estimates buildings; keep the total under ~60,000.
- `grid_deg`: orientation of a planned street grid (omit for organic towns).
- `holes`: list of polygons left empty — use it so a big ring district (e.g. Victorian suburbs) does not overwrite the
  older core it surrounds.

## walls, roads, bridges

```json
{"name": "London Wall", "path": [[lat,lon],...], "built": 200, "removed": 1760, "height": "mid",
 "towers_m": 90, "double": false, "double_side": 1, "moat": false}
{"name": "Watling Street", "path": [...], "from": 50, "to": null, "kind": "roman", "width_m": 20}
{"name": "Old London Bridge", "path": [[a],[b]], "built": 1209, "removed": 1831, "style": "stone", "width_m": 20}
```

- walls `height`: low | mid | high. `double_side`: 1 or -1 picks which side the outer wall/moat goes to (try both in preview).
- road `kind`: road, roman, avenue, rail, motorway. Roads also keep buildings off their line.
- bridge `style`: wood, stone, iron, modern, tower. Path = the two bank points.

## landmarks

```json
{"type": "cathedral", "name": {"en": "Old St Paul's", "tr": "Eski St Paul"}, "at": [lat, lon], "built": 1240,
 "removed": 1666, "rot_deg": 0, "scale": 1.3, "size_m": [180, 40, 35], "colors": {"wall": "#d7d0c0", "roof": "#5f666f"},
 "additions": [{"type": "minarets", "year": 1453, "count": 4}]}
```

Types: temple, church, cathedral, domechurch (big central dome; colors.lantern=true for a lantern; colors.towers=true
for two west towers), mosque (colors.minarets = n), castle, fort, tower, clocktower, palace, parliament, amphitheatre,
circus (hippodrome), stadium, forum, column, obelisk, skyscraper, spire_tower (pyramid tower like the Shard), wheel,
dome_arena, station, harbor, box (generic). `rot_deg` = clockwise from east along the long axis.
Landmarks are drawn ~1.3–1.6× real size (`scale`) so they read at a distance; keep it modest.

## fires, camps, smoke, open spaces, labels

```json
"fires": [{"year": 1666, "poly": [...], "duration_s": 6, "plumes": 6}]          // buildings inside burn away
"camps": [{"poly": [...], "from": 1452, "to": 1460, "count": 250}]              // army tents
"smoke": [{"at": [lat,lon], "from": 1453, "to": 1460, "scale": 1}]
"open_spaces": [{"name": "Hyde Park", "poly": [...]}]                            // never built on, trees stay
"timed_water": [{"name": "West India Docks", "poly": [...], "from": 1802, "to": null}] // docks/lakes dug (and filled) at real dates
"timed_water": [{"name": "Back Bay", "fill": true, "to": 1882, "poly": [...]}]  // landfill: water from the start until "to", then buildable land
"labels": [{"text": {"en": "RIVER THAMES", "tr": "THAMES NEHRİ"}, "at": [lat,lon], "kind": "water", "from": -50, "to": null}]
```

Label kinds: water (italic, on the water), place (dot + name), region (spaced capitals, no dot).
Show only a few labels at a time; place labels for the landmark the current title is about.

## people notes — "my grandmother was born here" (since 12 Nov 2026, every new episode)

```json
"people_notes": true,
"closing_question": {"en": "When did your family's story in New York begin?", "tr": "…"},   // optional, this is the default
"labels": [{"text": {"en": "Hippodrome", "tr": "Hipodrom"}, "now": {"en": "Sultanahmet Square", "tr": "Sultanahmet Meydanı"}, "at": [...], "from": 204, "to": 323}]
```

- `people_notes`: from 1925/1955/1985 (if inside the timeline) a 5 s note at the top: "Today's great-grandparents /
  grandparents / parents were born around now · ≈ N people lived here"; in the last 7 s the closing question fills the
  screen. The question also opens the YouTube description; the owner pins it as a comment.
- `labels[].now` (≤ 40 chars): a gold "today: …" line under a label. Give **8–12** of them per episode — what a vanished
  wall, harbour, gate, market or field is called/used for today (e.g. New Amsterdam's wall → Wall Street). Each must be
  in research.md with its source. These are what viewers recognise and comment on.
- Name the **districts/neighbourhoods** viewers live in today as place labels from the year they were founded or
  absorbed (with `now` when the old name differs). 

## youtube

```json
"youtube": {
  "title": {"en": "London: 2,000 Years in 15 Minutes (3D Timelapse)", "tr": "Londra: 15 Dakikada 2.000 Yıl (3D Timelapse)"},
  "description": {"en": "From a Roman bridgehead to a global capital…", "tr": "…"},
  "tags": ["london history", "history of london", "londinium", "3d timelapse", "city evolution"],
  "hashtags": ["#London", "#History", "#Timelapse"],
  "playlist": {"en": "Cities of Europe", "tr": "Avrupa Şehirleri"},
  "thumb": {"line1": {"en": "London", "tr": "Londra"}, "line2": {"en": "2,000 YEARS", "tr": "2.000 YIL"}, "line3": {"en": "From Roman fort to megacity", "tr": "Roma kalesinden megakente"}}
}
```

Chapters, sources, the reconstruction note and the other-language title/description are added automatically.
