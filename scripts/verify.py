"""Validate the public photo collection and deployment asset references."""
import json
import re
from datetime import datetime
from pathlib import Path

root = Path(__file__).resolve().parent.parent
photos = json.loads((root / 'photos.json').read_text())
valparaiso = [p for p in photos if re.fullmatch(r'V\d{2}', p['id'])]
chile_additions = [p for p in photos if re.fullmatch(r'C\d{2}', p['id'])]
uruguay_additions = [p for p in photos if re.fullmatch(r'U\d{2}', p['id'])]
punta_additions = [p for p in photos if re.fullmatch(r'PU\d{2}', p['id'])]
buenos_aires_additions = [p for p in photos if re.fullmatch(r'BA\d{2}', p['id'])]
chile_edits = [p for p in photos if re.fullmatch(r'CL\d{2}', p['id'])]
assert {p['id'] for p in chile_edits} == {'CL01', 'CL02', 'CL03', 'CL04'}
assert len(buenos_aires_additions) == 95
assert {p['id'] for p in buenos_aires_additions} == {f'BA{i:02}' for i in range(1, 96)}
assert len(punta_additions) == 37
assert {p['id'] for p in punta_additions} == {f'PU{i:02}' for i in range(1,38)}
assert len(uruguay_additions) == 64
assert {p['id'] for p in uruguay_additions} == {f'U{i:02}' for i in range(1, len(uruguay_additions) + 1)}
assert len(chile_additions) == 12
assert {p['id'] for p in chile_additions} == {f'C{i:02}' for i in range(1, 13)}
assert len(photos) == 97 + len(valparaiso) + len(chile_additions) + len(chile_edits) + len(uruguay_additions) + len(punta_additions) + len(buenos_aires_additions)
assert {p['id'] for p in valparaiso} == {f'V{i:02}' for i in range(1, len(valparaiso) + 1)}
baseline_photos = [p for p in photos if not p['id'].startswith(('V', 'C', 'U', 'PU', 'BA'))]
assert len(baseline_photos) == 97
assert len({photo['id'] for photo in photos}) == len(photos)
assert not ({'A03', 'A04', 'A10', 'A22', 'A30', 'A42'} & {p['id'] for p in photos})
allowed = {'id', 'title', 'lat', 'lng', 'capturedAt', 'locationLabel', 'category', 'image', 'thumb'}
for photo in photos:
    assert set(photo) == allowed
    assert (photo['lat'] is None) == (photo['lng'] is None)
    if photo['lat'] is not None:
        if photo['id'].startswith('BA'):
            assert -34.8 < photo['lat'] < -34.4 and -58.6 < photo['lng'] < -58.2
        elif photo['id'].startswith('PU'):
            assert -35 < photo['lat'] < -34.5 and -55.5 < photo['lng'] < -54.4
        elif photo['id'].startswith('U'):
            assert -35.1 < photo['lat'] < -34.6 and -56.7 < photo['lng'] < -55.8
        elif photo['id'].startswith('V') or (photo['id'].startswith('C') and photo['locationLabel'] in {'Valparaíso, Chile', 'Viña del Mar, Chile'}):
            assert -33.2 < photo['lat'] < -32.9 and -71.7 < photo['lng'] < -71.45
        else:
            assert -33.6 < photo['lat'] < -33.3 and -70.8 < photo['lng'] < -70.5
    if photo['capturedAt'] is None:
        assert photo['lat'] is None
        assert photo['id'] == 'PU01' or photo['id'].startswith(('BA', 'CL'))
        captured=None
    else:
        assert isinstance(photo['capturedAt'], str) and photo['capturedAt'].strip()
        captured = datetime.fromisoformat(photo['capturedAt'].replace(' ', 'T'))
        assert captured.date().isoformat() >= '2026-11-07'
    if photo['id'].startswith(('BA', 'CL')):
        assert photo['title'].strip() and photo['locationLabel'].strip()
        assert photo['image'] == f"assets/photos/{photo['id']}.jpg"
        assert photo['thumb'] == f"assets/thumbs/{photo['id']}.jpg"
    if photo['id'].startswith('CL'):
        assert photo['lat'] is None and captured is None
        assert photo['locationLabel'] == ('Private location' if photo['id'] == 'CL01' else 'Valparaíso, Chile')
        assert 'AI edit' in photo['title'] and photo['category'] in {'art', 'mural'}
    elif photo['id'].startswith('BA'):
        assert 'Argentina' in photo['locationLabel'] or photo['locationLabel'] == 'Location not recorded'
        if photo['id'] in {'BA73', 'BA80', 'BA81', 'BA82', 'BA83', 'BA84', 'BA85'}:
            assert photo['lat'] is None
        if captured is not None:
            assert '2026-12-03' <= captured.date().isoformat() <= '2026-12-18'
    elif photo['id'].startswith('PU'):
        assert photo['title'].strip() and photo['locationLabel'].strip()
        if photo['id']!='PU01': assert captured is not None and photo['lat'] is not None
    elif photo['id'].startswith('M'):
        assert captured.date().isoformat() == '2026-11-12'
    elif photo['id'].startswith('U'):
        assert captured.date().isoformat() in {'2026-11-22', '2026-11-23'}
        assert photo['lat'] is not None and photo['lng'] is not None
        assert photo['locationLabel'] == 'Montevideo, Uruguay'
        assert photo['category'] in {'architecture', 'art', 'cityscape', 'landscape', 'mural', 'plaza', 'public-art', 'sculpture', 'street', 'street-art', 'street-life'}
    elif photo['id'].startswith('C'):
        assert captured.date().isoformat() in {'2026-11-18', '2026-11-19', '2026-11-20', '2026-11-21'}
        assert photo['lat'] is not None and photo['lng'] is not None
        assert photo['locationLabel'] in {'Santiago, Chile', 'Las Condes, Santiago', 'Valparaíso, Chile', 'Viña del Mar, Chile'}
        assert photo['category'] in {'art', 'cityscape', 'plaza', 'public-art', 'sculpture', 'street-life', 'valparaiso'}
    elif photo['id'].startswith('V'):
        expected_date = '2026-11-16' if int(photo['id'][1:]) <= 51 else '2026-11-17'
        assert captured.date().isoformat() == expected_date
        if expected_date == '2026-11-17':
            assert photo['lat'] is not None
            assert photo['locationLabel'] in {'Viña del Mar, Chile', 'Valparaíso, Chile'}
        assert photo['category'] == 'valparaiso'
        if photo['lat'] is None:
            assert photo['locationLabel'] in {'Location not recorded', 'Private location'}
    elif not photo['id'].startswith(('C', 'U')):
        assert captured.date().isoformat() <= '2026-11-10'
    for field in ('image', 'thumb'):
        path = photo[field]
        assert not path.startswith('/') and '..' not in path
        data = (root / path).read_bytes()
        assert data[:2] == b'\xff\xd8' and data[-2:] == b'\xff\xd9'
        assert b'Exif\x00\x00' not in data, path
additions = [p for p in photos if re.fullmatch(r'N\d{2}', p['id'])]
assert {p['id'] for p in additions} == {f'N{i:02}' for i in range(1, 18)}
assert all(isinstance(p['capturedAt'], str) and p['capturedAt'].strip() for p in additions)
assert all(datetime.fromisoformat(p['capturedAt'].replace(' ', 'T')).date().isoformat() in {'2026-11-08', '2026-11-09', '2026-11-10'} for p in additions)
# N08 and N09 have source GPS in the private audit, but are deliberately unpinned because they show private homes.
unmapped_additions = {p['id'] for p in additions if p['lat'] is None}
assert unmapped_additions == {'N08', 'N09'}
assert all(p['lat'] is not None and p['lng'] is not None for p in additions if p['id'] not in {'N08', 'N09'})
assert all(p['locationLabel'] == 'Private location' for p in additions if p['id'] in {'N08', 'N09'})
mapped_count = sum(p['lat'] is not None for p in photos)
baseline_mapped_count = sum(p['lat'] is not None for p in baseline_photos)
assert baseline_mapped_count == 95, 'Only source-backed, cleared GPS belongs on the existing photo map'
market_additions = [p for p in photos if re.fullmatch(r'M\d{2}', p['id'])]
assert {p['id'] for p in market_additions} == {f'M{i:02}' for i in range(1, 34)} - {'M11'}
assert all(p['lat'] is not None and p['lng'] is not None for p in market_additions)
assert all(p['category'] == 'market' and p['locationLabel'] == 'La Vega Central, Santiago' for p in market_additions)
assert all(datetime.fromisoformat(p['capturedAt'].replace(' ', 'T')).date().isoformat() == '2026-11-12' for p in market_additions)
assert all((root / p['image']).exists() and (root / p['thumb']).exists() for p in market_additions)
sounds = json.loads((root / 'sounds.json').read_text())
assert {sound['id'] for sound in sounds} == {'sunset', 'fountain', 'street','valparaiso-street','montevideo-rambla','punta-ocean'}
assert len(sounds) == 6
public_photo_ids = {p['id'] for p in photos if p['lat'] is not None}
for sound in sounds:
    assert set(sound) == {'id', 'title', 'src', 'durationLabel', 'photoIds', 'match', 'note', 'cityIds'}
    assert set(sound['photoIds']) <= public_photo_ids
    assert sound['photoIds'] or sound['match']=='collection'
    assert sound['src'].startswith('assets/audio/') and '..' not in sound['src']
    assert (root / sound['src']).stat().st_size > 1000
    assert sound['title'] and sound['durationLabel'] and sound['note']
    if sound['match'] == 'provisional':
        assert 'unconfirmed' in sound['note']
    elif sound['match']!='collection':
        assert sound['id'] == 'sunset' and sound['match'] == 'confirmed'
assert next(s for s in sounds if s['id'] == 'fountain')['photoIds'] == ['N06']
assert next(s for s in sounds if s['id'] == 'street')['photoIds'] == ['N04']
# N10 and N11 are explicitly supplied Metro exceptions in the new library batch.
assert {'N10', 'N11'} <= {p['id'] for p in additions}
for reference in re.findall(r'(?:src|href)="([^"#]+)"', (root / 'index.html').read_text()):
    if not reference.startswith(('https:', 'http:')):
        assert (root / reference.split('?', 1)[0]).exists(), reference
scouting = json.loads((root / 'scouting.json').read_text())
assert scouting['window'] == {'start': '2026-11-08', 'end': '2026-11-22'}
places = scouting['locations']
place_ids = {p['id'] for p in places}
assert len(place_ids) == len(places)
assert {'bocanariz', 'lastarria', 'bellavista', 'san-cristobal', 'plaza-de-armas', 'casa-colorada', 'divina-providencia', 'palacio-schacht', 'puente-purisima', 'la-merced', 'vega-central', 'persa-victor-manuel', 'yungay'} <= place_ids
assert scouting['checkedAt'] == '2026-11-12'
groups = scouting['groups']
group_ids = {group['id'] for group in groups}
assert len(groups) == len(group_ids) == 6
assert group_ids == {'providencia', 'east', 'centre', 'north', 'west', 'southeast'}
assert all(group['title'].strip() and group['description'].strip() for group in groups)
def verify_shots(shots):
    assert shots and len({shot['id'] for shot in shots}) == len(shots)
    assert all(re.fullmatch(r'[a-z0-9-]+', shot['id']) and shot['text'].strip() for shot in shots)

verify_shots(scouting['generalShots'])
photo_ids = {p['id'] for p in photos}
for place in places:
    assert re.fullmatch(r'[a-z0-9-]+', place['id'])
    assert set(place['photoIds']) <= photo_ids, place['id']
    if place['photoIds']:
        assert place['heroId'] in place['photoIds'], place['id']
    else:
        assert 'heroId' not in place
    for field in ('name', 'area', 'kind', 'address', 'idea', 'light', 'sound', 'hours', 'access'):
        assert isinstance(place[field], str) and place[field].strip(), (place['id'], field)
    assert place['sources'] and all(s['url'].startswith('https://') and s['title'] for s in place['sources'])
    assert place['group'] in group_ids
    assert not place.get('privateLocation'), 'Private homes are excluded from the public filming guide'
    assert not ({'lat', 'lng'} & set(place)), 'New guide candidates use verified names, not invented GPS pins'
    verify_shots(place['shots'])
assert sum(bool(p['photoIds']) for p in places) >= 10
assert {'P7897', 'P7900'} <= set(next(p for p in places if p['id'] == 'bocanariz')['photoIds'])
routes = scouting['routes']
assert len({route['id'] for route in routes}) == len(routes)
assert {route['group'] for route in routes} == group_ids
for route in routes:
    assert re.fullmatch(r'[a-z0-9-]+', route['id']) and route['group'] in group_ids
    assert route['mode'] in {'walking', 'driving'}
    assert route['title'].strip() and route['note'].strip()
    assert 2 <= len(route['placeIds']) <= 5  # Google Maps mobile web: at most three waypoints.
    assert len(set(route['placeIds'])) == len(route['placeIds'])
    assert set(route['placeIds']) <= place_ids
    assert all(next(p for p in places if p['id'] == id)['group'] == route['group'] for id in route['placeIds'])
plan = json.loads((root / 'shoot-plan.json').read_text())
assert plan['date'] == '2026-11-10'
stops = plan['stops']
assert len({s['id'] for s in stops}) == len(stops)
shot_ids = []
for stop in stops:
    assert re.fullmatch(r'[a-z0-9-]+', stop['id'])
    for field in ('time', 'title', 'status', 'address', 'notes'):
        assert stop[field].strip(), (stop['id'], field)
    assert ('lat' in stop) == ('lng' in stop)
    if 'lat' in stop:
        assert -33.6 < stop['lat'] < -33.3 and -70.8 < stop['lng'] < -70.5
    if 'photoId' in stop:
        reference = next(p for p in photos if p['id'] == stop['photoId'])
        assert abs(reference['lat'] - stop['lat']) < .00002
        assert abs(reference['lng'] - stop['lng']) < .00002
    for shot in stop['shots']:
        assert shot['id'] and shot['text']
        shot_ids.append(shot['id'])
assert len(shot_ids) == len(set(shot_ids))
for pending in ('interview-holds', 'jorge'):
    stop = next(s for s in stops if s['id'] == pending)
    assert not ({'lat', 'lng', 'mapQuery'} & set(stop)), pending
mapped_stops = [s for s in stops if 'lat' in s]
assert len(mapped_stops) == 10
for venue in ('la-vega', 'codelco', 'alameda', 'goran', 'fuel'):
    stop = next(s for s in stops if s['id'] == venue)
    assert {'lat', 'lng', 'coordinateSource'} <= set(stop)
    assert stop['coordinateSource']['url'].startswith('https://')
fuel = next(s for s in stops if s['id'] == 'fuel')
assert fuel['mapQuery'] == f"{fuel['lat']},{fuel['lng']}", 'Use the operator-confirmed station, not a same-brand search match'
for leg in plan['legs']:
    assert leg['mode'] in {'driving', 'walking'}
    assert leg['origin'] and leg['destination']
    assert len(leg.get('waypoints', [])) <= 3  # Google Maps mobile web limit
assert all(s['title'] and s['url'].startswith('https://') for s in plan['sources'])
day3 = json.loads((root / 'shoot-plan-day3.json').read_text())
assert day3['date'] == '2026-11-11' and day3['dayNumber'] == 3
assert 'Interviews only' in day3['summary']
assert 'los-leones-pickups' not in {stop['id'] for stop in day3['stops']}
assert len({s['id'] for s in day3['stops']}) == len(day3['stops'])
day3_shots = []
for stop in day3['stops']:
    for field in ('time', 'title', 'status', 'address', 'notes'):
        assert stop[field].strip(), (stop['id'], field)
    assert ('lat' in stop) == ('lng' in stop)
    if 'lat' in stop:
        assert -33.6 < stop['lat'] < -33.3 and -70.8 < stop['lng'] < -70.5
    if stop.get('privateLocation'):
        assert not ({'lat', 'lng', 'mapQuery', 'coordinateSource'} & set(stop))
    day3_shots.extend(shot['id'] for shot in stop['shots'] if shot['text'].strip())
assert len(day3_shots) == len(set(day3_shots))
assert len([s for s in day3['stops'] if 'lat' in s]) == 2
assert next(s for s in day3['stops'] if s['id'] == 'davor-interview')['privateLocation']
for venue in ('estadio-croata',):
    stop = next(s for s in day3['stops'] if s['id'] == venue)
    assert stop['coordinateSource']['url'].startswith('https://www.openstreetmap.org/')
for leg in day3['legs']:
    assert leg['mode'] in {'driving', 'walking'}
    assert leg['origin'] and leg['destination']
    assert len(leg.get('waypoints', [])) <= 3
assert sum(bool(leg.get('privateLocation')) for leg in day3['legs']) == 2
assert all(s['title'] and s['url'].startswith('https://') for s in day3['sources'])
day4 = json.loads((root / 'shoot-plan-day4.json').read_text())
assert day4['date'] == '2026-11-12' and day4['dayNumber'] == 4
day4_stops = {s['id']: s for s in day4['stops']}
assert len(day4_stops) == len(day4['stops']) == 6
day4_shots = []
for stop in day4['stops']:
    assert re.fullmatch(r'[a-z0-9-]+', stop['id'])
    for field in ('time', 'title', 'status', 'address', 'notes'):
        assert stop[field].strip(), (stop['id'], field)
    assert ('lat' in stop) == ('lng' in stop)
    if 'lat' in stop:
        assert -33.6 < stop['lat'] < -33.3 and -70.8 < stop['lng'] < -70.5
    if stop['shots']:
        verify_shots(stop['shots'])
    day4_shots.extend(shot['id'] for shot in stop['shots'])
assert len(day4_shots) == len(set(day4_shots)) == 9
assert {s['id'] for s in day4['stops'] if 'lat' in s} == {'hotel', 'david-interview'}
for pending in ('morning-broll', 'lunch-providencia', 'hrvoj-interview'):
    assert 'TBC' in day4_stops[pending]['address']
    assert not ({'lat', 'lng', 'mapQuery', 'coordinateSource'} & set(day4_stops[pending])), pending
david = day4_stops['david-interview']
assert david['coordinateSource']['url'] == 'https://www.openstreetmap.org/way/13910379'
assert david['coordinateSource']['checkedAt'] == '2026-11-12'
assert david['mapQuery'] == 'Plaza Patricio Aylwin Azócar, Providencia, Santiago, Chile'
assert david['time'] == '10:15 setup · 10:45–13:00 interview'
assert day4_stops['hrvoj-interview']['time'] == '14:30 setup · 15:00–17:00 interview'
assert day4_stops['morning-broll']['time'] == '08:15–10:00 · B-roll'
assert any('Timing conflict' in note and 'including setup' in note for note in day4['notices'])
assert len(day4['legs']) == 4
for leg in day4['legs']:
    assert leg['mode'] == 'driving' and not leg['waypoints']
    assert 'TBC' in leg['origin'] or 'TBC' in leg['destination']
assert day4['sources'] and all(s['title'] and s['url'].startswith('https://') for s in day4['sources'])
public_text = '\n'.join((root / name).read_text() for name in ('shoot-plan.json', 'shoot-plan-day3.json', 'shoot-plan-day4.json', 'scouting.json', 'README.md', 'AGENTS.md', 'index.html', 'app.js'))
assert '/Users/' not in public_text
assert not re.search(r'\b(?:Apt|Apartment|Depto)\.?\s*\d', public_text, re.I), 'Private apartment details must not be published'
assert not re.search(r'\+56\s*\d', (root / 'shoot-plan-day4.json').read_text()), 'Crew and source contact numbers stay in the private call sheet'
assert not list(root.glob('*.pdf')), 'Production source PDFs must remain outside public site'
print(f'PASS: {len(photos)} photos (48 original selections + 17 supplied additions + {len(market_additions)} market photos + {len(valparaiso)} Valparaíso photos + {len(chile_additions)} Chile photos + {len(chile_edits)} Chile artwork edits + {len(uruguay_additions)} Montevideo photos + {len(punta_additions)} Punta coast photos + {len(buenos_aires_additions)} Buenos Aires photos; {mapped_count} mapped), exclusions, stripped EXIF and assets; {len(places)} guide locations; {len(stops)} plan stops, {len(shot_ids)} shot tasks, references, pending locations and route legs.')
print(f'PASS: Day 3 has {len(day3["stops"])} entries, {len(day3_shots)} tasks, 2 public pins, and private-address/route checks.')
print(f'PASS: Day 4 has {len(day4["stops"])} entries, {len(day4_shots)} tasks, 2 public pins; TBC venues, transfer holds and source timing conflict are preserved.')
print(f'PASS: Master B-roll guide has {len(groups)} zones, {len(routes)} public route links and {sum(len(p["shots"]) for p in places) + len(scouting["generalShots"])} stable checklist tasks.')

# City/media relationships are explicit; public assets carry no private provenance.
cities=json.loads((root/'cities.json').read_text())
films=json.loads((root/'films.json').read_text())
city_ids={city['id'] for city in cities}
assert len(city_ids)==len(cities)
assert {'santiago','valparaiso','vina-del-mar','montevideo','punta','buenos-aires'} <= city_ids
assert next(city for city in cities if city['id']=='buenos-aires')['photoIds'] == [f'BA{i:02}' for i in range(1, 96)]
city_members = {city['id']: set(city['photoIds']) for city in cities}
assert 'CL01' in city_members['santiago']
assert {'CL02', 'CL03', 'CL04'} <= city_members['valparaiso']
assert sum(len(city['photoIds']) for city in cities) == len(photos)
assert set().union(*(set(city['photoIds']) for city in cities)) == photo_ids
for city in cities:
    assert city['name'] and city['country'] and city['description']
    assert city['photoIds'] and set(city['photoIds']) <= photo_ids
    assert len(city['photoIds']) == len(set(city['photoIds']))
for sound in sounds:
    assert sound['cityIds'] and set(sound['cityIds']) <= city_ids
assert len(films)==5 and len({film['id'] for film in films})==5
ba_film = next(film for film in films if film['id']=='buenos-aires')
assert ba_film['cityIds'] == ['buenos-aires'] and ba_film['poster'] == 'assets/photos/BA58.jpg'
assert ba_film['src'] == 'assets/video/buenos-aires-todavia-no-me-voy.mp4'
for film in films:
    assert film['cityIds'] and set(film['cityIds']) <= city_ids
    assert film['title'] and film['description'] and film['durationLabel']
    assert (root/film['poster']).is_file()
    if 'src' in film:
        assert film['src'].startswith('assets/video/') and '..' not in film['src']
        assert 1000 < (root/film['src']).stat().st_size < 95_000_000
    else:
        assert film['url'].startswith('https://youtu.be/')
for filename in ['photos.json','sounds.json','cities.json','films.json']:
    data=(root/filename).read_text()
    assert '/Users/' not in data and 'source_sha256' not in data and 'source_path' not in data
print(f'City collections verified: {len(cities)} collections, {len(films)} films, {len(sounds)} recordings.')
