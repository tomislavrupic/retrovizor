/* Retrovizor · the archive is static. Only the Map view needs Leaflet. */
'use strict';
const $ = id => document.getElementById(id);
const version = '20261218-archive5';
const defaultOrder = 'oldest';
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
const state = {
  cities: [], photos: [], films: [], visible: [], current: null,
  city: 'all', view: 'gallery', query: '', place: '', order: defaultOrder,
  feature: 0, searching: false, map: null, clusters: null, markers: new Map()
};
const byId = new Map();
const cityFor = new Map();
const searchText = new Map();
const featuredCities = ['santiago', 'vina-del-mar', 'valparaiso', 'montevideo', 'punta', 'buenos-aires', 'la-plata'];
// Only used when the visitor selects Curated.
const opening = [
  'BA53','R03','BA22','V54','R04','V33','U25','BA58','PU35','R02','BA42','V59',
  'R43','R54','R35','R48','R33','R53','R36','R34',
  'R06','BA75','N01','U34','R09','BA54','R11','BA92','R05','V37','PU30','R08',
  'U39','R07','BA79','BA68','BA77','R12','R10','BA95','R01','V30','BA81','PU07',
  'R15','R20','R19','R24','R27','R18','R14','R21','R25','R17','R28','R22','R13','R26','R16','R23','U64','BA55','M07','BA50','PU36','BA49','V53','U07','BA28','BA90','BA35','PU14'
];
const rank = new Map(opening.map((id, i) => [id, i]));
// A cross-city selection. Reuse existing photographs and their original links.
const crew = {
  id: 'bts', name: 'Behind the scenes', covers: ['BTS23', 'BTS14', 'BTS39'],
  photoIds: [
    'BTS41','BTS24','BTS07','BTS16','BTS40','BTS01','BA85','BTS22',
    'BTS02','BTS10','BTS03','BTS14','BTS04','R03','N09','BTS05',
    'BTS06','BTS08','BTS09','BTS11','BTS12','BTS13','BTS15','BTS17',
    'BTS18','BTS19','BTS20','BTS21','PU02','BTS23','BTS25','BTS26',
    'BTS27','BTS28','BTS29','BTS30','BTS31','BTS32','BTS33','BTS34',
    'BTS35','BTS36','BTS37','BTS38','BA83','BTS39'
  ]
};
const crewRank = new Map(crew.photoIds.map((id, i) => [id, i]));
const collection = id => id === crew.id ? crew : state.cities.find(c => c.id === id);
const hasFilm = id => id === 'all' || state.films.some(f => f.cityIds.includes(id));
const inCollection = (photo, id) => id === 'all' || (id === crew.id
  ? crewRank.has(photo.id) : cityFor.get(photo.id)?.id === id);
const pad = n => String(n).padStart(2, '0');
const normalize = text => text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
const hasPhotoLocation = p => Number.isFinite(p?.lat) && Number.isFinite(p?.lng);
const announce = text => { $('announcement').textContent = text; };
const dateFormat = new Intl.DateTimeFormat('en-GB', {
  day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC'
});
function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}
function photoTime(photo) {
  if (!photo.capturedAt) return 'Date not recorded';
  // Use the calendar day recorded by the camera regardless of the visitor's time zone.
  return dateFormat.format(new Date(photo.capturedAt.slice(0, 10)));
}
const isEdited = photo => photo.id.startsWith('BA') || photo.id.startsWith('CL') || photo.id === 'R01';
function details(photo) {
  return [photo.locationLabel, photoTime(photo), isEdited(photo) ? 'AI edit' : ''].filter(Boolean).join('  ·  ');
}
function titleFor(photo) { return photo.title.replace(/ · AI edit$/, ''); }
function matches(text) {
  return normalize(state.query).split(/\s+/).every(word => text.includes(word));
}
function ordered(a, b) {
  if (state.order === 'curated') {
    if (state.city === crew.id) return crewRank.get(a.id) - crewRank.get(b.id);
    const diff = (rank.get(a.id) ?? Infinity) - (rank.get(b.id) ?? Infinity);
    if (diff) return diff;
  }
  if (a.timestamp == null || b.timestamp == null) return Number(a.timestamp == null) - Number(b.timestamp == null);
  return (a.timestamp - b.timestamp) * (state.order === 'latest' ? -1 : 1);
}
function photoDirectionsUrl(photo) {
  const url = new URL('https://www.google.com/maps/dir/');
  url.searchParams.set('api', '1');
  url.searchParams.set('destination', photo.lat + ',' + photo.lng);
  return url.href;
}
function setLink(node, href) {
  node.hidden = !href;
  if (href) node.href = href;
  else node.removeAttribute('href');
}
function archiveHash(view = state.view, city = state.city, photo, filters = true) {
  const params = new URLSearchParams({city, view});
  if (photo) params.set('photo', photo.id);
  if (filters && state.query) params.set('q', state.query);
  if (filters && view === 'map' && city === state.city && state.place) params.set('place', state.place);
  if (filters && view === 'gallery' && state.order !== defaultOrder) params.set('sort', state.order);
  return '#' + params;
}
function replaceHash() { history.replaceState(null, '', archiveHash()); }
async function copyPhoto(event) {
  const button = event.currentTarget;
  const url = new URL(location.href);
  url.hash = 'photo=' + state.current.id;
  try {
    await navigator.clipboard.writeText(url.href);
    button.querySelector('span').textContent = 'Copied';
    announce('Photograph link copied');
    setTimeout(() => { button.querySelector('span').textContent = 'Copy link'; }, 1800);
  } catch { window.prompt('Copy the link to this photograph', url.href); }
}
function renderNavigation() {
  const available = state.view === 'films' ? state.cities.filter(c => hasFilm(c.id)) : [crew, ...state.cities];
  const collections = [{id: 'all', name: 'All'}, ...available];
  const citySelect = $('city-select');
  if (citySelect.length !== collections.length) {
    citySelect.replaceChildren(...collections.map(c => new Option(c.id === 'all' ? 'All places' : c.name, c.id)));
  }
  citySelect.value = state.city;
  $('city-name').textContent = citySelect.selectedOptions[0].textContent;
  $('city-navigation').replaceChildren(...collections.map(city => {
    const link = element('a', 'city-button', city.name);
    link.href = archiveHash(state.view, city.id);
    link.dataset.city = city.id;
    if (city.id === state.city) link.setAttribute('aria-current', 'true');
    return link;
  }));
  document.querySelectorAll('[data-view]').forEach(link => {
    if (link.dataset.view === state.view) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
    const allFilms = link.dataset.view === 'films' && !hasFilm(state.city);
    link.href = archiveHash(link.dataset.view, allFilms ? 'all' : state.city);
  });
  const active = document.querySelector('.city-button[aria-current]');
  $('city-navigation').scrollLeft = active.offsetLeft - $('city-navigation').offsetLeft - 32;
}
function renderFeature() {
  $('feature').hidden = state.view !== 'gallery' || state.searching;
  if ($('feature').hidden) return;
  const single = state.city !== 'all';
  const slides = single ? collection(state.city).covers :
    featuredCities.map(id => state.cities.find(c => c.id === id).covers[0]);
  state.feature = (state.feature + slides.length) % slides.length;
  const p = byId.get(slides[state.feature]);
  const city = single ? collection(state.city) : cityFor.get(p.id);
  $('feature-image').src = p.image;
  $('feature-image').alt = p.title;
  $('open-feature').dataset.id = p.id;
  $('open-feature').setAttribute('aria-label', 'Open ' + p.title);
  $('feature-meta').textContent = (city === crew ? crew.photoIds.length + ' photographs' : city.country) + '  /  2026';
  $('city-title').textContent = city.name;
  $('feature-city').href = archiveHash('gallery', city.id, single ? p : undefined);
  $('feature-city').setAttribute('aria-label', single ? 'Open ' + p.title : 'View ' + city.name + ' photographs');
  $('frame-number').textContent = pad(state.feature + 1);
  $('frame-total').textContent = pad(slides.length);
  $('feature').style.setProperty('--progress', (state.feature + 1) / slides.length);
}
function stepFeature(delta) {
  state.feature += delta;
  renderFeature();
  announce($('city-title').textContent + ', ' + $('feature-image').alt);
}
function buildPhotoButton(photo, index) {
  const button = element('button', 'gallery-card');
  button.dataset.id = photo.id;
  button.setAttribute('aria-label', titleFor(photo) + ', ' + details(photo));
  const img = element('img');
  img.alt = '';
  img.loading = index < 4 ? 'eager' : 'lazy';
  img.decoding = 'async';
  img.src = photo.thumb;
  const caption = element('span', 'caption');
  caption.append(element('span', '', titleFor(photo)));
  if (photo.locationLabel) caption.append(element('small', '', photo.locationLabel));
  button.append(img, caption);
  return button;
}
function renderCityFilms() {
  const films = state.films.filter(film => {
    const cities = film.cityIds.map(id => state.cities.find(c => c.id === id));
    const text = [film.title, film.description, ...cities.map(c => c.name + ' ' + c.country)].join(' ');
    return (state.city === 'all' || film.cityIds.includes(state.city)) && matches(normalize(text));
  });
  $('film-grid').replaceChildren(...films.map(film => {
    const card = element('article', 'film-card');
    if (film.src) {
      const video = element('video');
      video.controls = true;
      video.preload = 'none';
      video.playsInline = true;
      video.src = film.src;
      video.poster = film.poster;
      video.setAttribute('aria-label', film.title);
      video.addEventListener('play', () => {
        document.querySelectorAll('#film-grid video').forEach(other => { if (other !== video) other.pause(); });
      });
      card.append(video);
    } else {
      const link = element('a', 'film-poster');
      link.href = film.url;
      link.target = '_blank';
      link.rel = 'noopener';
      const img = element('img');
      img.src = film.poster;
      img.alt = film.title;
      link.append(img, element('span', '', 'Watch on YouTube ↗'));
      card.append(link);
    }
    const body = element('div', 'film-body');
    body.append(element('p', 'eyebrow', film.durationLabel), element('h2', '', film.title), element('p', 'sub', film.description));
    card.append(body);
    return card;
  }));
  return films.length;
}

function makeIcon(photo, selected) {
  const img = element('img');
  // Most of the markers are hidden inside clusters until the visitor zooms in.
  img.loading = 'lazy';
  img.src = photo.thumb;
  img.alt = '';
  return L.divIcon({html: img, className: 'photo-pin' + (selected ? ' selected' : ''), iconSize: [52, 40], iconAnchor: [26, 44]});
}
function script(src) {
  return new Promise((resolve, reject) => {
    const node = document.createElement('script');
    node.onload = resolve;
    node.onerror = reject;
    node.src = 'assets/vendor/' + src;
    document.head.append(node);
  });
}
let mapLoading;
async function initMap() {
  await script('leaflet.js');
  await script('leaflet.markercluster.js');
  const map = L.map('map', {
    zoomControl: false, zoomAnimation: !reduceMotion, fadeAnimation: !reduceMotion,
    markerZoomAnimation: !reduceMotion, scrollWheelZoom: true
  }).setView([-34, -64], 5);
  L.control.zoom({position:'bottomright'}).addTo(map);
  const tiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors'
  }).addTo(map);
  let errors = 0;
  tiles.on('tileerror', () => {
    if (++errors >= 4) {
      $('map-message').textContent = 'Map tiles unavailable. You can still browse the pins.';
      $('map-message').hidden = false;
    }
  });
  tiles.on('tileload', () => { errors = 0; $('map-message').hidden = true; });
  state.clusters = L.markerClusterGroup({
    maxClusterRadius: 56, showCoverageOnHover: false, animate: !reduceMotion,
    spiderfyOnMaxZoom: true, iconCreateFunction(cluster) {
      const content = element('div', 'cluster-photo');
      const image = element('img');
      image.src = cluster.getAllChildMarkers()[0].options.photoThumb;
      image.alt = '';
      content.append(image, element('span','',String(cluster.getChildCount())));
      return L.divIcon({html:content, className:'cluster-icon', iconSize:[64,48]});
    }
  }).addTo(map);
  state.photos.filter(hasPhotoLocation).forEach(photo => {
    const marker = L.marker([photo.lat, photo.lng], {
      icon: makeIcon(photo, false), title: photo.title, alt: photo.title, photoThumb: photo.thumb, riseOnHover: true
    });
    marker.bindTooltip(photo.title, {direction:'top',offset:[0,-44]});
    marker.on('click', () => selectPhoto(photo, false));
    state.markers.set(photo.id, marker);
  });
  state.map = map;
  new ResizeObserver(() => map.invalidateSize({pan:false})).observe($('map'));
}
function overview() {
  if (!state.map || !state.visible.length) return;
  state.map.fitBounds(state.visible.map(p => [p.lat,p.lng]), {padding:[48,52], maxZoom:16, animate:false});
}
function focusPin(photo) {
  if (state.map && hasPhotoLocation(photo)) {
    state.map.setView([photo.lat, photo.lng], Math.max(state.map.getZoom(), 16), {animate:false});
  }
}
async function renderMap(requested) {
  const first = requested || state.visible[0];
  selectPhoto(first, false, false);
  try {
    mapLoading ||= initMap();
    await mapLoading;
  } catch {
    $('map-message').textContent = 'Map unavailable. You can still open the photographs and directions.';
    $('map-message').hidden = false;
    return;
  }
  if (state.view !== 'map' || !state.visible.length) return;
  state.map.invalidateSize({pan:false});
  state.clusters.clearLayers();
  state.clusters.addLayers(state.visible.map(p => state.markers.get(p.id)));
  overview();
  if (requested && state.current === requested) focusPin(requested);
  highlightMarker(state.current);
}
let highlighted;
function highlightMarker(photo) {
  if (!state.map || photo === highlighted) return;
  if (highlighted) state.markers.get(highlighted.id).setIcon(makeIcon(highlighted, false)).setZIndexOffset(0);
  state.markers.get(photo.id).setIcon(makeIcon(photo, true)).setZIndexOffset(1000);
  highlighted = photo;
}
function selectPhoto(photo, pan = true, updateHash = true) {
  state.current = photo;
  const index = state.visible.indexOf(photo);
  const count = (index + 1) + ' / ' + state.visible.length;
  if (state.view === 'map') {
    highlightMarker(photo);
    if (pan) focusPin(photo);
    $('selected-image').src = photo.image;
    $('selected-image').alt = titleFor(photo);
    $('photo-title').textContent = titleFor(photo);
    $('photo-place').textContent = photo.locationLabel;
    $('photo-time').textContent = photoTime(photo) + (isEdited(photo) ? ' · AI edit' : '');
    $('photo-coordinates').textContent = Math.abs(photo.lat).toFixed(4) + '° S · ' + Math.abs(photo.lng).toFixed(4) + '° W';
    $('photo-index').textContent = count;
    setLink($('photo-directions'), photoDirectionsUrl(photo));
    $('previous').disabled = $('next').disabled = state.visible.length < 2;
  }
  if ($('lightbox').open) {
    $('lightbox-image').src = photo.image;
    $('lightbox-image').alt = titleFor(photo);
    $('lightbox-index').textContent = count;
    $('lightbox-title').textContent = titleFor(photo);
    $('lightbox-details').textContent = details(photo);
    $('lightbox-prev').disabled = $('lightbox-next').disabled = state.visible.length < 2;
    setLink($('lightbox-directions'), hasPhotoLocation(photo) ? photoDirectionsUrl(photo) : null);
    setLink($('locate'), hasPhotoLocation(photo) && state.view !== 'map'
      ? archiveHash('map', cityFor.get(photo.id).id, photo, false) : null);
  }
  if (updateHash) history.replaceState(history.state, '', archiveHash(state.view, state.city, photo));
  announce(titleFor(photo) + ', ' + count);
}
function openLightbox(photo, fromLink = false) {
  if (!$('lightbox').open) $('lightbox').showModal();
  if (!fromLink && state.view === 'gallery') {
    history.pushState({viewer:true}, '', archiveHash('gallery', state.city, photo));
  }
  selectPhoto(photo, false, !fromLink);
}
function closeLightbox() {
  $('lightbox').close();
  if (state.view === 'gallery') {
    if (history.state?.viewer) history.back();
    else replaceHash();
  }
}
function stepPhoto(delta) {
  const n = state.visible.length;
  if (n) selectPhoto(state.visible[(state.visible.indexOf(state.current) + delta + n) % n]);
}
function showSearch(open) {
  state.searching = open;
  $('search-bar').hidden = !open;
  $('open-search').setAttribute('aria-expanded', String(open));
  if (open) {
    $('query').focus();
  } else {
    $('query').value = state.query = '';
    $('open-search').focus({preventScroll:true});
    refresh();
  }
  renderFeature();
}
let galleryPhotos = [];
function render(requested) {
  const gallery = state.view === 'gallery', map = state.view === 'map';
  const name = collection(state.city)?.name;
  const title = $(state.view + '-tab').textContent;
  document.title = (name || title) + ' — Retrovizor';
  $('archive-title').textContent = [title, name].filter(Boolean).join(' · ');
  $('toolbar').hidden = false;
  $('photo-tools').hidden = $('gallery').hidden = !gallery;
  $('map-tools').hidden = !map;
  $('films').hidden = state.view !== 'films';
  $('order').value = state.order;
  $('sort-name').textContent = $('order').selectedOptions[0].textContent;
  $('search-bar').hidden = !state.searching;
  $('open-search').setAttribute('aria-expanded', String(state.searching));
  $('query').value = state.query;
  renderFeature();
  renderNavigation();
  const pool = state.photos.filter(p => inCollection(p, state.city) && matches(searchText.get(p.id)) && (!map || hasPhotoLocation(p)));
  if (map) {
    const places = [...new Set(pool.map(p => p.locationLabel))].sort();
    if (!places.includes(state.place)) state.place = '';
    $('place-filter').replaceChildren(new Option('All locations', ''), ...places.map(s => new Option(s,s)));
    $('place-filter').value = state.place;
  }
  state.visible = pool.filter(p => !map || !state.place || p.locationLabel === state.place).sort(ordered);
  if (!state.visible.includes(requested)) requested = null;
  $('map-region').hidden = !map || !state.visible.length;
  $('overview').disabled = !state.visible.length;
  document.querySelectorAll('#film-grid video').forEach(video => video.pause());
  let count = state.visible.length;
  if (gallery) {
    // Preserve the focused thumbnail and scroll position on return from the viewer.
    if (count !== galleryPhotos.length || state.visible.some((photo, i) => photo !== galleryPhotos[i])) {
      $('gallery').replaceChildren(...state.visible.map(buildPhotoButton));
      galleryPhotos = state.visible;
    }
    if (requested) openLightbox(requested, true);
  } else if (map) {
    if (count) renderMap(requested);
  } else count = renderCityFilms();
  const noun = gallery ? 'photograph' : map ? 'mapped photograph' : 'film';
  $('collection-count').textContent = count + ' ' + noun + (count === 1 ? '' : 's');
  $('empty').hidden = count > 0;
  $('empty-text').textContent = 'No ' + noun + 's match these filters.';
  if (!requested) announce($('collection-count').textContent);
}
function refresh() {
  render();
  replaceHash();
}
function selectHash() {
  const params = new URLSearchParams(location.hash.slice(1));
  const requested = byId.get(params.get('photo'));
  const city = params.get('city');
  const view = params.get('view');
  const oldView = state.view, oldCity = state.city;
  state.view = ['gallery','films','map'].includes(view) ? view : 'gallery';
  if (requested && (state.view === 'films' || !hasPhotoLocation(requested))) state.view = 'gallery';
  state.city = collection(city) && (state.view !== 'films' || hasFilm(city)) ? city : 'all';
  if (requested && !inCollection(requested, state.city)) state.city = 'all';
  state.place = state.view === 'map' ? params.get('place') || '' : '';
  state.order = ['latest','curated'].includes(params.get('sort')) ? params.get('sort') : defaultOrder;
  state.query = params.get('q') || '';
  state.searching = Boolean(state.query);
  if (oldCity !== state.city) state.feature = 0;
  if ($('lightbox').open) $('lightbox').close();
  render(requested);
  if (oldView !== state.view || oldCity !== state.city) window.scrollTo(0,0);
}

function swipe(node, step) {
  let start;
  node.addEventListener('touchstart', event => {
    start = event.touches.length === 1 ? event.touches[0] : null;
  }, {passive:true});
  node.addEventListener('touchend', event => {
    if (!start || window.visualViewport?.scale > 1) return;
    const dx = event.changedTouches[0].clientX - start.clientX;
    const dy = event.changedTouches[0].clientY - start.clientY;
    if (Math.abs(dx) > 50 && Math.abs(dx) > 2 * Math.abs(dy)) step(dx < 0 ? 1 : -1);
    start = null;
  }, {passive:true});
}
function bindControls() {
  $('gallery').addEventListener('click', event => {
    const button = event.target.closest('button[data-id]');
    if (button) openLightbox(byId.get(button.dataset.id));
  });
  $('open-feature').onclick = () => openLightbox(byId.get($('open-feature').dataset.id));
  $('feature-prev').onclick = () => stepFeature(-1);
  $('feature-next').onclick = () => stepFeature(1);
  $('open-search').onclick = () => showSearch(!state.searching);
  $('close-search').onclick = () => showSearch(false);
  $('query').oninput = () => {
    state.query = $('query').value;
    state.place = '';
    refresh();
  };
  $('place-filter').onchange = () => { state.place = $('place-filter').value; refresh(); };
  $('city-select').onchange = () => { location.hash = archiveHash(state.view, $('city-select').value); };
  $('order').onchange = () => { state.order = $('order').value; refresh(); };
  $('reset').onclick = () => {
    state.query = state.place = '';
    state.searching = false;
    state.city = 'all';
    state.feature = 0;
    refresh();
  };
  for (const mode of ['grid','contact']) {
    $(mode + '-view').onclick = () => {
      $('gallery').classList.toggle('compact', mode === 'contact');
      $('grid-view').setAttribute('aria-pressed', String(mode === 'grid'));
      $('contact-view').setAttribute('aria-pressed', String(mode === 'contact'));
    };
  }
  $('overview').onclick = overview;
  $('open-photo').onclick = () => openLightbox(state.current);
  $('previous').onclick = $('lightbox-prev').onclick = () => stepPhoto(-1);
  $('next').onclick = $('lightbox-next').onclick = () => stepPhoto(1);
  $('share-photo').onclick = $('lightbox-copy').onclick = copyPhoto;
  $('close-lightbox').onclick = closeLightbox;
  $('lightbox').oncancel = e => { e.preventDefault(); closeLightbox(); };
  $('lightbox').onclick = e => {
    if (e.target.matches('dialog, .viewer-stage')) closeLightbox();
  };
  swipe($('feature'), stepFeature);
  swipe($('lightbox'), stepPhoto);
  $('to-top').onclick = () => window.scrollTo(0,0);
  document.querySelector('.skip-link').onclick = e => {
    e.preventDefault();
    $('archive').focus({preventScroll:true});
    $('toolbar').scrollIntoView();
  };
  document.addEventListener('keydown', event => {
    if ($('lightbox').open) {
      if (event.key === 'ArrowLeft') stepPhoto(-1);
      if (event.key === 'ArrowRight') stepPhoto(1);
    } else if (event.key === 'Escape' && state.searching) {
      event.preventDefault();
      showSearch(false);
    } else if (event.key === '/' && event.target !== $('query') && !event.metaKey && !event.ctrlKey) {
      event.preventDefault();
      showSearch(true);
    }
  });
  window.addEventListener('hashchange', selectHash);
}
async function load(name) {
  const response = await fetch(name + '.json?v=' + version);
  if (!response.ok) throw new Error('Could not load ' + name);
  return response.json();
}
async function start() {
  try {
    [state.photos,state.cities,state.films] = await Promise.all(['photos','cities','films'].map(load));
    for (const city of state.cities) {
      for (const id of city.photoIds) cityFor.set(id, city);
    }
    for (const photo of state.photos) {
      photo.timestamp = photo.capturedAt ? Date.parse(photo.capturedAt.replace(' ','T')) : null;
      byId.set(photo.id, photo);
      const city = cityFor.get(photo.id);
      const tags = crewRank.has(photo.id) ? 'BTS crew behind the scenes' : '';
      searchText.set(photo.id, normalize([photo.title, details(photo), photo.category, city?.name, city?.country, tags].join(' ')));
    }
    bindControls();
    selectHash();
  } catch (error) {
    console.error(error);
    $('load-error').hidden = false;
    $('retry').onclick = () => location.reload();
  } finally { $('loading').hidden = true; }
}
start();
