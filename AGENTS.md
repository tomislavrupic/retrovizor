# Retrovizor

Static travel archive for Tomislav Rupić. GitHub Pages serves the root of `main` at [Retrovizor](https://tomislavrupic.github.io/retrovizor/). Publish only the intended site files to this branch. Keep the public site focused on photographs, films and places.

## Structure

- `index.html`, `style.css` and `app.js` provide the photo viewer, search, collection filters, films and map. Keep the existing hash links for individual photographs, cities and views. Default to oldest first across the archive and collections. Preserve explicit newest and curated links. Undated photos follow dated ones in chronological views.
- `photos.json` holds 490 photographs, including 436 with public GPS. Use stable IDs and relative asset paths. Preserve the 48 original selections and the N, M, V, C, U, PU, BA, CL, R and BTS additions.
- `cities.json` lists the seven city collections and their cover sequences. Each photograph belongs to a single city except R01 and BTS41. Keep both unlocated with no map link, city association or directions. R01 belongs only to the main archive. BTS41 has no confirmed date.
- The La Plata collection covers Gonnet and Plaza Moreno. Keep the camera originals as standalone images. Exclude partial frames intended for stitching. Only show cities with a film in the Films filter.
- The Behind the scenes filter in `app.js` spans all seven cities. It reuses R03, N09, PU02, BA83 and BA85 alongside BTS01–BTS41. Keep crew portraits and candid moments in this selection. Preserve all existing photo links and the `#city=bts&view=gallery` link.
- `films.json` holds five films with collection IDs, posters and local video or YouTube links. Preserve the original film assets. BA01–BA58 match the film selection for *Todavía no me voy*. Its approved v06 edit includes the full song at 720p24 and uses BA58 as the poster.
- `assets/photos` contains full-frame web derivatives. `assets/thumbs` holds smaller, intentionally cropped previews. Strip EXIF and private metadata. Use camera photos and supplied edits for the gallery. Never substitute frames from animations. Identify AI edits in the viewer.
- `assets/vendor` holds pinned Leaflet 1.9.4 and MarkerCluster 1.5.3 with licenses. Load the map on demand and keep OpenStreetMap attribution visible. Use normal tile caching and Referer behavior without prefetching.

## Selection and location privacy

- Preserve the original curated exclusions including A03, A04, A10, A22, A30 and A42. The original selection excludes subway scenes, window and dinner portraits and self-portraits. Keep the separately supplied Metro photographs N10 and N11. Keep Bocanáriz food and wine details and Lastarria restaurant fronts. Exclude receipts.
- Preserve all 17 supplied N additions, the distinct N17 sunset, and the 32 La Vega market photographs M01–M33 excluding M11. The last four unrelated market folder images stay excluded.
- Keep V01–V78, C01–C12 and U01–U64 stable. Preserve all Montevideo selections from *Sin apuro*. The Punta coast journey spans several places. PU01 lacks an original date and GPS. Keep it undated and unpinned.
- BA01–BA104 (excluding BA66), CL01–CL04 and R01 use supplied AI edits. Keep BA66 out of the archive and leave the remaining IDs unchanged. R02–R54 and BTS01–BTS41 are additional originals. BA96–BA104 are the 18 December edits. Use a date without a time for verified sequences with no single confirmed source frame. Only use camera GPS and capture dates from the original photograph or a visually verified match. For composites without a single confirmed frame, use a supported broad location label and omit precise GPS and time. Preserve the absence of GPS for R29, R30, N08, N09, CL01, BA73 and BA80–BA85. Do not make private settings public.
- Never publish source filenames, source hashes, paths, private coordinates, source manifests, camera identifiers, addresses, planning documents, personal contacts or credentials. Keep provenance outside the public repository.
- Every located photo links to Google Maps directions using the verified coordinates. Missing coordinates mean no pin and no directions link. Do not invent locations, dates or routes. Show “Date not recorded” for missing capture dates.

## Verification and release

- Keep full images uncropped in the viewer and map detail. Preserve responsive navigation, reduced motion, keyboard controls, touch support and manual film playback.
- Local preview uses `python3 -m http.server 4173 --bind 127.0.0.1`.
- Run `node --check app.js`, `python3 scripts/verify.py` and `git diff --check`.
- Test the actual desktop and phone layouts. Check destination filters, photo links, search, sort, grid sizes, lightbox, copy link, keyboard and swipe navigation, map pins and clusters, directions, unlocated photos and film controls.
- Change the cache version for CSS and JavaScript in the HTML together with the catalogue version in the script. Push to the existing GitHub Pages site and check the deployment and live assets.
