# Retrovizor · Cities in images and sound

A journal of films, photographs and field recordings from Chile, Uruguay and Argentina, by Tomislav Rupić.

**[Explore the map](https://tomislavrupic.github.io/retrovizor/)** · **[Watch the films](https://tomislavrupic.github.io/retrovizor/#city=all&view=films)**

The six collections hold 387 photographs across Santiago (106), Valparaíso (76), Viña del Mar (9), Montevideo (64), Punta coast (37), and Buenos Aires (95). The library includes 48 original selections, 17 supplied additions, 32 La Vega market photos from 12 November 2026, 78 Valparaíso photos, 12 later Chile photos, 64 Montevideo photos, 37 Punta coast photos, four AI edits of Chilean artworks, and 95 Buenos Aires photographs edited with AI. The map shows 362 photographs. Two supplied additions remain available in the archive and filmstrip with their private-home locations withheld from the public map; the Punta opening photograph has no recorded GPS or capture time. Earlier additions were captured 8–10 November 2026 and include Metro photos N10 and N11, supplied explicitly for this library; the original curated-selection exclusions remain unchanged. N17 is a distinct sun-above-horizon frame. The Punta coast collection follows a 37-photo journey from the beach and fishing community to evening light; its map labels use a broad coast-area name where a town is not verified. Choose a collection, browse the photographs, or open the archive. Nearby located photos group together on the map; zoom in or click a group to explore them. Every memory has its own shareable link; Google Maps directions appear only when its location is known. Added photos retain their full framing in resized web copies with EXIF removed.

The Montevideo collection also includes 42 additional photographs from *Sin apuro*: street scenes, the Rambla, the mural painter, and rooftops, including the nine favorites selected for the film.

The Films view presents five films alongside their related collections. The Punta film, *A otro ritmo*, pairs the selected photographs with generated motion and an original ocean recording.

The [Buenos Aires collection](https://tomislavrupic.github.io/retrovizor/#city=buenos-aires&view=gallery) includes the 58 photographs from *Todavía no me voy*, a three-minute film with music created with Suno. Another 37 photographs follow the trip from Caminito to the countryside and back to the city at dawn. The film moves from the skyline into streets, faces and tango, ending beneath a tree. Gallery images retain the full framing of the supplied edits. Pins and capture times come from visually matched camera originals. Place labels can identify a landmark even when the exact camera position is unknown. Private locations stay off the map.

The [filming guide](https://tomislavrupic.github.io/retrovizor/#scout) is a Croatian master B-roll list for the remaining filming days, with 35 locations across six areas. It retains the original photographed locations, adds the city, daily-life and memory-site brief, and offers six flexible Google Maps routes. Filter by area and photo coverage; tick individual shots or the shared Goran/street-life list. Progress stays on the current device and is separate from daily call sheets. Each location has directions, light/sound suggestions, access notes and official sources, checked on 12 November 2026. Confirm changing hours and access before travelling; filming access has not been booked.

The [10 November / Day 2 shoot plan](https://tomislavrupic.github.io/retrovizor/#plan&day=2026-11-10) combines the supplied production drafts into a provisional van-and-foot route from Hotel Diego de Velázquez. It includes timed stops, Google Maps route legs, light notes, access fallbacks and a device-local shot checklist. Conflicting interview holds and Jorge’s unlocated exterior remain pending. Private apartment details and crew contacts are excluded. Ten mapped stops use photo GPS, published venue locations and checked OpenStreetMap results; nearby stops group together and expand on selection. Private or unlocated interview holds remain unpinned. La Vega uses the market area for its pin and its official entrance address for directions. Transfers are planning allowances, not live traffic predictions or a booked schedule.

The [11 November / Day 3 plan](https://tomislavrupic.github.io/retrovizor/#plan&day=2026-11-11) follows the supplied call sheet: 10:20 hotel call, Guillermo at Estadio Croata 11:00–13:00, lunch, 14:30 transfer, Davor 15:30–17:30 and wrap/return. This is an interviews-only day, with two public pins for the hotel and Estadio Croata. The residential interview has a schedule card but no public address, pin or directions.

The [12 November / Day 4 plan](https://tomislavrupic.github.io/retrovizor/#plan&day=2026-11-12) is the default shooting day: 08:00 hotel call, B-roll 08:15–10:00, David De Luca at Plaza Patricio Aylwin 10:45–13:00 (setup 10:15), lunch 13:00–14:00, and Hrvoj Ostojić Perić 15:00–17:00 (setup 14:30), then wrap. The hotel and plaza have public pins and Google Maps directions. Morning B-roll, lunch and the afternoon venue remain TBC, without guessed pins or route legs. The plaza pin represents the mapped area, not a confirmed entrance. The call sheet's two-hour maximum including setup conflicts with its time blocks; both supplied blocks are retained and flagged for production confirmation. Switch days in the same panel; the nine Day 4 checklist tasks remain separate from other days and the master list.

One shared, manual audio player accompanies the journal across collections. The six recordings include the confirmed Santiago sunset ambience, two Santiago recordings with provisional photo associations, Valparaíso street atmosphere, a brief Montevideo Rambla recording, and the original Punta ocean recording. The 30-second sunset web MP3 retains source seconds 10.000–40.047667, removing the first 10 and final 20 seconds. Playback starts only when the listener presses play; browsing photos does not switch or restart sound. Original recordings and private provenance remain outside the site.

## Run locally

```sh
python3 -m http.server 4173 --bind 127.0.0.1
```

Open `http://127.0.0.1:4173`. No build step or API key required.

The site publishes through GitHub Pages from the root of `main`. `.nojekyll` preserves static assets as written.

## Credits

Photography © Tomislav Rupić. Photograph locations come from embedded GPS metadata and reflect camera positions, not necessarily the positions of distant subjects. Web images are resized, corrected derivatives with embedded EXIF removed. The Buenos Aires collection is explicitly identified as AI-edited photography. No recorded walking route is claimed.

Interface follows the PIX-7 design system. Mapping uses [Leaflet](https://leafletjs.com/) and [Leaflet.markercluster](https://github.com/Leaflet/Leaflet.markercluster), with their licenses in `assets/vendor`. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
