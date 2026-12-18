"""Validate the public photo collection and deployment asset references."""
import json
import re
from datetime import datetime
from pathlib import Path

root = Path(__file__).resolve().parent.parent
photos = json.loads((root / 'photos.json').read_text())
cities = json.loads((root / 'cities.json').read_text())
city_by_photo = {pid: city['id'] for city in cities for pid in city['photoIds']}
photo_ids = {p['id'] for p in photos}
archive_additions = [p for p in photos if re.fullmatch(r'R\d{2}', p['id'])]
assert {p['id'] for p in archive_additions} == {f'R{i:02}' for i in range(1, 55)}
valparaiso = [p for p in photos if re.fullmatch(r'V\d{2}', p['id'])]
chile_additions = [p for p in photos if re.fullmatch(r'C\d{2}', p['id'])]
uruguay_additions = [p for p in photos if re.fullmatch(r'U\d{2}', p['id'])]
punta_additions = [p for p in photos if re.fullmatch(r'PU\d{2}', p['id'])]
buenos_aires_additions = [p for p in photos if re.fullmatch(r'BA\d{2,3}', p['id'])]
crew_additions = {f'BTS{i:02}' for i in range(1, 42)}
assert {pid for pid in photo_ids if pid.startswith('BTS')} == crew_additions
unplaced = {'R01', 'BTS41'}
chile_edits = [p for p in photos if re.fullmatch(r'CL\d{2}', p['id'])]
assert {p['id'] for p in chile_edits} == {'CL01', 'CL02', 'CL03', 'CL04'}
expected_ba_ids = [f'BA{i:02}' for i in range(1, 105) if i != 66]
assert {p['id'] for p in buenos_aires_additions} == set(expected_ba_ids)
for folder in ('photos', 'thumbs'):
    assert not (root / 'assets' / folder / 'BA66.jpg').exists()
assert len(punta_additions) == 37
assert {p['id'] for p in punta_additions} == {f'PU{i:02}' for i in range(1,38)}
assert len(uruguay_additions) == 64
assert {p['id'] for p in uruguay_additions} == {f'U{i:02}' for i in range(1, len(uruguay_additions) + 1)}
assert len(chile_additions) == 12
assert {p['id'] for p in chile_additions} == {f'C{i:02}' for i in range(1, 13)}
assert len(photos) == 97 + len(archive_additions) + len(valparaiso) + len(chile_additions) + len(chile_edits) + len(uruguay_additions) + len(punta_additions) + len(buenos_aires_additions) + len(crew_additions)
assert {p['id'] for p in valparaiso} == {f'V{i:02}' for i in range(1, len(valparaiso) + 1)}
baseline_photos = [p for p in photos if not p['id'].startswith(('V', 'C', 'U', 'PU', 'BA', 'R', 'BTS'))]
assert len(baseline_photos) == 97
assert len({photo['id'] for photo in photos}) == len(photos)
assert not ({'A03', 'A04', 'A10', 'A22', 'A30', 'A42'} & {p['id'] for p in photos})
allowed = {'id', 'title', 'lat', 'lng', 'capturedAt', 'locationLabel', 'category', 'image', 'thumb'}
for photo in photos:
    assert set(photo) == allowed
    assert (photo['lat'] is None) == (photo['lng'] is None)
    if photo['lat'] is not None:
        collection = city_by_photo[photo['id']]
        if photo['id'] == 'R28':
            assert collection == 'buenos-aires' and -34.6 < photo['lat'] < -34.5 and -59.2 < photo['lng'] < -59.1
        elif collection == 'la-plata':
            assert -34.94 < photo['lat'] < -34.87 and -58.04 < photo['lng'] < -57.94
        elif collection == 'buenos-aires':
            assert -34.8 < photo['lat'] < -34.4 and -58.6 < photo['lng'] < -58.2
        elif collection == 'punta':
            assert -35 < photo['lat'] < -34.5 and -55.5 < photo['lng'] < -54.4
        elif collection == 'montevideo':
            assert -35.1 < photo['lat'] < -34.6 and -56.7 < photo['lng'] < -55.8
        elif collection in {'valparaiso', 'vina-del-mar'}:
            assert -33.2 < photo['lat'] < -32.9 and -71.7 < photo['lng'] < -71.45
        else:
            assert -33.6 < photo['lat'] < -33.3 and -70.8 < photo['lng'] < -70.5
    if photo['capturedAt'] is None:
        assert photo['lat'] is None
        assert photo['id'] in {'PU01', 'BTS41'} or photo['id'].startswith(('BA', 'CL'))
        captured=None
    else:
        assert isinstance(photo['capturedAt'], str) and photo['capturedAt'].strip()
        captured = datetime.fromisoformat(photo['capturedAt'].replace(' ', 'T'))
        assert captured.date().isoformat() >= '2026-11-07'
    if photo['id'].startswith(('BA', 'CL', 'R', 'BTS')):
        assert photo['title'].strip()
        if photo['id'] not in unplaced:
            assert photo['locationLabel'].strip()
        assert photo['image'] == f"assets/photos/{photo['id']}.jpg"
        assert photo['thumb'] == f"assets/thumbs/{photo['id']}.jpg"
    if photo['id'] in crew_additions:
        assert (captured is None) == (photo['id'] == 'BTS41')
        assert (photo['locationLabel'] is None) == (photo['id'] == 'BTS41')
        if photo['id'] in {'BTS05', 'BTS09', 'BTS15', 'BTS17', 'BTS21', 'BTS27', 'BTS29', 'BTS30', 'BTS35', 'BTS37', 'BTS38', 'BTS40'}:
            assert photo['lat'] is None
    elif photo['id'].startswith('R'):
        assert captured is not None and captured.tzinfo is not None
        if photo['id'] == 'R01':
            assert photo['lat'] is None and photo['locationLabel'] is None
            assert photo['id'] not in city_by_photo
        elif photo['id'] in {'R29', 'R30'}:
            assert photo['lat'] is None and city_by_photo[photo['id']] == 'vina-del-mar'
        else:
            assert photo['lat'] is not None
    elif photo['id'].startswith('CL'):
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
# N10 and N11 are explicitly supplied Metro exceptions in the new library batch.
assert {'N10', 'N11'} <= {p['id'] for p in additions}
for reference in re.findall(r'(?:src|href)="([^"#]+)"', (root / 'index.html').read_text()):
    if not reference.startswith(('https:', 'http:')):
        assert (root / reference.split('?', 1)[0]).exists(), reference

# City/media relationships are explicit; public assets carry no private provenance.
films=json.loads((root/'films.json').read_text())
city_ids={city['id'] for city in cities}
assert len(city_ids)==len(cities)
assert {'santiago','valparaiso','vina-del-mar','montevideo','punta','buenos-aires','la-plata'} <= city_ids
assert next(city for city in cities if city['id']=='buenos-aires')['photoIds'][:len(expected_ba_ids)] == expected_ba_ids
city_members = {city['id']: set(city['photoIds']) for city in cities}
assert city_members['la-plata'] == {'BTS35'} | {f'R{i}' for i in range(42,48)}
assert 'CL01' in city_members['santiago']
assert {'CL02', 'CL03', 'CL04'} <= city_members['valparaiso']
assert sum(len(city['photoIds']) for city in cities) == len(photos) - len(unplaced)
assert set(city_by_photo) == photo_ids - unplaced
assert mapped_count == 436
for city in cities:
    assert len(city['covers']) == len(set(city['covers'])) == 3
    assert set(city['covers']) <= set(city['photoIds'])
    assert city['name'] and city['country'] and city['description']
    assert city['photoIds'] and set(city['photoIds']) <= photo_ids
    assert len(city['photoIds']) == len(set(city['photoIds']))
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
# Only the three public catalogues belong in the deployed root.
catalogues = {'photos.json', 'cities.json', 'films.json'}
assert {p.name for p in root.glob('*.json')} == catalogues
assert not list(root.rglob('*.pdf'))
for filename in catalogues | {'index.html', 'app.js', 'style.css'}:
    data = (root / filename).read_text()
    assert not any(token in data for token in ('/Users/', '/Volumes/', 'source_sha256', 'source_path'))
    assert not re.search(r'IMG_\w+\.(jpg|heic|png)', data, re.I)
app = (root / 'app.js').read_text()
html = (root / 'index.html').read_text()
assert set(re.findall(r'data-view="(\w+)"', html)) == {'gallery', 'films', 'map'}
version = re.search(r"const version = '([^']+)'", app).group(1)
assert all(f'{file}?v={version}' in html for file in ['app.js', 'style.css'])
opening = re.findall(r"'([A-Z0-9]+)'", app.split('const opening = [')[1].split(']')[0])
assert len(opening) == len(set(opening)) and set(opening) <= photo_ids
crew = app.split('const crew = {')[1].split('};')[0]
covers, selection = crew.split('photoIds:')
crew_ids = re.findall(r"'([A-Z0-9]+)'", selection)
assert len(crew_ids) == 46
assert set(crew_ids) == crew_additions | {'R03', 'N09', 'PU02', 'BA83', 'BA85'}
assert set(crew_ids) <= photo_ids
assert set(re.findall(r"'([A-Z0-9]+)'", covers)) <= set(crew_ids)
print(f'PASS · {len(photos)} photographs · {mapped_count} mapped · {len(cities)} collections · {len(films)} films')
print('PASS · media, metadata, private locations, navigation, catalogues and cache versions')
