# Xstraem

Een eenvoudige IPTV-speler voor in de browser (één HTML-bestand, geen server nodig).

Speel Xtream Codes-afspeellijsten af (server + gebruikersnaam + wachtwoord) of laad een M3U-lijst via URL of bestand.

## Functies
- Xtream Codes aanmelden (Live TV, Films, Series)
- M3U-ondersteuning (URL of lokaal bestand)
- Landen-filter en genre-filter (Sport, Nieuws, Films, ...)
- EPG "Nu & straks" (zendergids) voor kanalen die dit ondersteunen
- 10 selecteerbare indelingen + lijst tonen/verbergen
- Volledig lokaal: hls.js is meegeleverd (`hls.min.js`)

## Gebruik
1. Download of clone deze repo.
2. Open `index.html` in je browser (Chrome, Edge of Firefox).
3. Log in met je Xtream-gegevens, of laad een M3U-lijst.

## Let op
- Veel IPTV-providers gebruiken `http://` (niet `https://`). Browsers weigeren `http://`-streams vanaf een `https://`-website (mixed content). Gebruik de speler daarom **lokaal** (open `index.html` direct), niet via een https-host.
- Sommige 4K/HEVC-zenders geven alleen geluid als je browser de HEVC-codec niet ondersteunt. Installeer dan "HEVC Video Extensions from Device Manufacturer" (gratis, Microsoft Store) en gebruik Edge of Chrome.
