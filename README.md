<p align="center">
  <img src="plugin.video.xstraem/icon.jpg" width="160" alt="Xstraem">
</p>

<h1 align="center">Xstraem</h1>
<p align="center"><b>De complete Xtream Codes IPTV-ervaring voor Kodi, plus een webspeler voor in de browser.</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/Kodi-20%20%7C%2021-17B2E7?style=for-the-badge&logo=kodi&logoColor=white">
  <img src="https://img.shields.io/badge/versie-3.4.0-6FA8FF?style=for-the-badge">
  <img src="https://img.shields.io/badge/licentie-MIT-green?style=for-the-badge">
  <img src="https://img.shields.io/badge/taal-Nederlands-orange?style=for-the-badge">
</p>

---

> **Belangrijk:** Xstraem levert **zelf geen zenders, films of series**. Het is alleen een speler. Je hebt een eigen, **legaal** IPTV-abonnement nodig: een *Xtream Codes*-account (server-adres, gebruikersnaam en wachtwoord) **of** een *M3U-afspeellijst*. Je gegevens blijven op je eigen apparaat en gaan alleen naar jouw provider.

## Inhoud
- [Wat kan Xstraem?](#wat-kan-xstraem)
- [Installeren in Kodi (aangeraden: via de repository)](#installeren-in-kodi)
- [Eerste keer instellen](#eerste-keer-instellen)
- [Zo gebruik je het](#zo-gebruik-je-het)
- [Kodi TV-gids koppelen](#kodi-tv-gids-koppelen)
- [Alle instellingen](#alle-instellingen)
- [Webspeler (browser)](#webspeler-browser)
- [Veelgestelde vragen en problemen](#veelgestelde-vragen-en-problemen)
- [Voor ontwikkelaars](#voor-ontwikkelaars)

---

## Wat kan Xstraem?

### Live TV
- **Eerst per land, dan per categorie.** Bijvoorbeeld *Nederland â†’ Algemeen / Sport / Films / Kinderen*. Je kiest zelf welke landen je ziet.
- **Wat er nu speelt, direct in de lijst**, met voortgang: `NPO 1 HD   Boer zoekt vrouw (45%)`. In het infovak staat ook wat er **straks** komt.
- **Programmagids** per zender (contextmenu), met de beschrijving van elk programma.
- **[R]-label** bij zenders waarop je kunt terugkijken.
- **Live TV pauzeren en terugspoelen** (timeshift) via InputStream FFmpeg Direct.
- **Live sport nu**: alleen sportzenders en PPV-kanalen waar nu echt een wedstrijd of evenement op staat.
- **Alle zenders van een land** in één lijst, naast de losse categorieën.

### Terugkijken (catch-up)
- Alle zenders met een archief op Ã©Ã©n plek.
- Programma's per dag: *Vandaag, Gisteren, Vrijdag 27 november ...*. EÃ©n klik en het begint.

### Kodi TV-gids (PVR)
- Met **Ã©Ã©n klik** staan je zenders in de officiÃ«le **TV**-sectie van Kodi, met een volledige programmagids, terugkijken en zenderlogo's.
- De gids wordt **gefilterd** op jouw landen, zodat hij snel laadt.

### Films
- **Nieuw toegevoegd**, **Best beoordeeld**, of bladeren per land en categorie (Netflix, Videoland, Disney+, HBO Max ...).
- Per film: **poster, achtergrond, Nederlands verhaal, Kijkwijzer-leeftijd, score met aantal stemmen, cast met foto's en rollen, regisseur, schrijvers, studio, land, IMDb-nummer, duur en trailer**. Deze info haalt Xstraem bij TMDb, zodat je ook mooie posters ziet als de plaatjes van je provider niet werken.
- **Vergelijkbare films**: aanbevelingen van TMDb, maar alleen titels die jouw provider ook echt heeft.
- **Verras me!** kiest een willekeurige film met een score van 7 of hoger.

### Series
- Serie â†’ **seizoenen** â†’ **afleveringen**, met beschrijving, afbeelding en duur.

### Films en series in de Kodi-bibliotheek (nieuw in 3.3)
Net zoals live TV in Kodi's **TV**-sectie staat, kun je je films en series in Kodi's eigen **Films** en **Series** zetten:
- *Extra's → Kodi-bibliotheek* → kies de categorieën (bijv. Netflix NL, Videoland, Disney+).
- Kodi haalt zelf posters, Nederlandse beschrijvingen, cast en afleveringsinfo op (via TMDb). Waar de provider het TMDb-nummer kent, is de match exact.
- Je gebruikt alle Kodi-functies: bekeken-vinkjes, filters, "Recent toegevoegd" op het startscherm, slimme afspeellijsten.
- **Dagelijks automatisch bijwerken**: nieuwe titels komen erbij, verdwenen titels gaan eruit (nooit tijdens het kijken).
- *Bibliotheek weghalen* haalt alles netjes weer uit Kodi.

> Bij duizenden titels heeft Kodi de eerste keer even nodig om alle info op te halen. Dat gebeurt op de achtergrond.

### Nieuw in 3.2
| Functie | Uitleg |
|---|---|
| **Meerdere profielen** | Meerdere providers of accounts naast elkaar. Wisselen via *Extra's → Profielen*. Elk profiel heeft een eigen cache |
| **M3U-afspeellijsten** | Werkt ook met providers die alleen een M3U-link geven: zenders, films en series per groep, met landen, zoeken, favorieten en de Kodi TV-gids (met eigen EPG-link). Een M3U-link mét gebruikersnaam en wachtwoord gebruikt Xstraem automatisch als Xtream-account, voor alle extra functies |
| **Automatisch volgende aflevering** | Met de officiële **Up Next**-add-on krijg je een mooi venster met aftelling aan het einde van een aflevering. Zonder Up Next toont Xstraem zelf een aftelling van 10 seconden |
| **Downloaden** | Films en afleveringen downloaden via het contextmenu. De download loopt op de achtergrond met voortgang, is te stoppen, en de bestanden staan onder *Extra's → Downloads* (ook naar een netwerkmap) |

### Handig
| Functie | Uitleg |
|---|---|
| **Verder kijken** | Wat je het laatst keek, staat bovenaan het hoofdmenu |
| **Volgende aflevering** | Na een aflevering staat de volgende (ook over seizoenen heen) klaar in het hoofdmenu |
| **Zoekgeschiedenis** | Je laatste 15 zoekopdrachten, met één klik opnieuw te zoeken |
| **Laatst bekeken** | Je geschiedenis (40 items), te wissen |
| **Favorieten** | Zenders, films en series, via het contextmenu |
| **Zoeken** | In zenders, films en series tegelijk |
| **Kinderslot** | Volwassen content verbergen, optioneel met PIN |
| **Account** | Verloopdatum, aantal verbindingen, formaten. Je krijgt een waarschuwing als je abonnement binnen 7 dagen afloopt |
| **Snel en zuinig** | Lijsten worden op schijf bewaard. Xstraem stuurt nooit te veel verzoeken tegelijk (sommige providers blokkeren je anders tijdelijk). Reageert de provider even niet, dan gebruikt hij de laatst bekende lijst |
| **Nette titels** | `NL - THE MATRIX REVOLUTIONS 4K` wordt `The Matrix Revolutions 4K (2003)` |

---

## Installeren in Kodi

Werkt op **Windows, Android / Android TV, Fire TV, Nvidia Shield, Linux, macOS en Raspberry Pi** (Kodi 20 Nexus of Kodi 21 Omega).

### Methode 1: via de repository (aangeraden, met automatische updates)

1. **Onbekende bronnen toestaan**
   Kodi â†’ âš™ï¸ Instellingen â†’ **Systeem** â†’ **Add-ons** â†’ zet **Onbekende bronnen** aan â†’ bevestig met **Ja**.

2. **Bron toevoegen**
   âš™ï¸ Instellingen â†’ **Bestandsbeheer** â†’ **Bron toevoegen** â†’ klik op *&lt;Geen&gt;* en typ precies:
   ```
   https://holtenbronxnl.github.io/xstraem/kodi/
   ```
   Geef de bron de naam **xstraem** â†’ **OK**.

3. **Repository installeren**
   âš™ï¸ Instellingen â†’ **Add-ons** â†’ **Installeren vanuit zip-bestand** â†’ **xstraem** â†’ `repository.xstraem-1.0.0.zip`.
   Wacht op de melding *"Xstraem Repository add-on ingeschakeld"*.

4. **Xstraem installeren**
   **Installeren vanuit repository** â†’ **Xstraem Repository** â†’ **Video-add-ons** â†’ **Xstraem** â†’ **Installeren**.

Klaar. Nieuwe versies komen voortaan automatisch binnen.

### Methode 2: los zip-bestand
Download [`plugin.video.xstraem-3.4.0.zip`](https://holtenbronxnl.github.io/xstraem/kodi/plugin.video.xstraem/plugin.video.xstraem-3.4.0.zip) (of pak hem van de [Releases](https://github.com/HoltenbronxNL/xstraem/releases)-pagina), zet het op je apparaat en kies in Kodi **Add-ons â†’ Installeren vanuit zip-bestand**.
*Let op: met deze methode krijg je geen automatische updates.*

---

## Eerste keer instellen

1. Open **Add-ons â†’ Video-add-ons â†’ Xstraem**.
2. Xstraem vraagt om je gegevens (of open zelf *Extra's â†’ Instellingen*):
   | Veld | Voorbeeld |
   |---|---|
   | Server-URL | `http://mijnprovider.nl:8080` |
   | Gebruikersnaam | van je provider |
   | Wachtwoord | van je provider |
3. Kies onder **Weergave â†’ Landen** welke landen je wilt zien, bijvoorbeeld `NL,BE,DE,UK,EN,US`.
4. Klik op **OK**. Klaar.

**Heb je alleen een M3U-link?** Zet in de instellingen **Bron** op *M3U-afspeellijst* en vul de **M3U-link** in (en eventueel een **EPG-link** voor de programmagids).
**Meer accounts?** Voeg ze toe via *Extra's → Profielen → Profiel toevoegen*.

> Tip: je landcodes zie je zelf terug in *Live TV â†’ Alle landen...*. Daar staan alle landen die jouw provider aanbiedt.

---

## Zo gebruik je het

```
Xstraem
â”œâ”€â”€ Verder kijken: <laatst bekeken>
â”œâ”€â”€ Live TV â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ Nederland â”€â”€â”€ Algemeen â”€â”€â”€ NPO 1 HD   Journaal (40%)  [R]
â”‚                       Belgie        Sport
â”‚                       ...           Films ...
â”‚                       Alle landen...
â”œâ”€â”€ Films â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ Nieuw toegevoegd / Best beoordeeld / Per land en categorie
â”œâ”€â”€ Series â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ land â”€â”€â”€ categorie â”€â”€â”€ serie â”€â”€â”€ seizoen â”€â”€â”€ aflevering
â”œâ”€â”€ Terugkijken â”€â”€â”€â”€â”€â”€â”€ zender â”€â”€â”€ Vandaag / Gisteren / ... â”€â”€â”€ programma
â”œâ”€â”€ Favorieten
â”œâ”€â”€ Laatst bekeken
â”œâ”€â”€ Zoeken
â”œâ”€â”€ Verras me!
â””â”€â”€ Extra's â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ Kodi TV-gids koppelen / Account / Zoeken in alle landen /
                        Cache vernieuwen / Instellingen
```

**Contextmenu** (rechtermuisklik, toets **C**, of lang indrukken op de afstandsbediening):

| Bij | Opties |
|---|---|
| Zender | Programmagids Â· Terugkijken Â· Toevoegen aan favorieten |
| Film | Volledige info Â· Trailer bekijken Â· Vergelijkbare films Â· Favoriet |
| Serie | Volledige info Â· Trailer bekijken Â· Favoriet |

> Trailers spelen via de **YouTube**-add-on. Heb je die nog niet, dan biedt Xstraem hem automatisch aan.

---

## Kodi TV-gids koppelen

1. Xstraem â†’ **Extra's** â†’ **Kodi TV-gids koppelen**.
2. Kies welke categorieën in de gids komen (de gewone zenders staan al aangevinkt; PPV, radio en dubbele 4K-versies niet) en bevestig. Xstraem:
   - maakt een zenderlijst van jouw landen (zonder volwassen content),
   - downloadt de programmagids en houdt alleen jouw zenders over,
   - stelt **PVR IPTV Simple Client** automatisch in (en installeert hem als dat nodig is), met terugkijken.
3. Kies **Ja** om Kodi te herstarten.
4. Ga in het Kodi-hoofdmenu naar **TV** â†’ **Gids**.

Wil je de gids verversen of een land toevoegen? Pas je landen aan en voer *Kodi TV-gids koppelen* opnieuw uit.

---

## Alle instellingen

| Tabblad | Instelling | Standaard | Uitleg |
|---|---|---|---|
| Account | Server-URL, gebruikersnaam, wachtwoord | â€” | Van je provider |
| Weergave | Landen | `NL,BE,DE,UK,EN,US` | Landcodes, komma-gescheiden |
| Weergave | Nu/Straks in zenderlijst | aan | Uitzetten maakt de lijsten iets sneller |
| Weergave | Items per pagina | 40 | Films en series per pagina |
| Weergave | Live TV pauzeren/terugspoelen | aan | Gebruikt InputStream FFmpeg Direct (standaard aanwezig in Kodi) |
| Weergave | Automatisch volgende aflevering | aan | Via Up Next, of een eigen aftelling van 10 seconden |
| Weergave | Live als .ts | uit | Aanzetten maakt **pauzeren van live TV** mogelijk en is soms stabieler |
| Geavanceerd | Cache-duur | 12 uur | Hoe lang lijsten bewaard blijven |
| Geavanceerd | Volwassen content verbergen | aan | |
| Geavanceerd | PIN | leeg | Gevraagd bij volwassen categorieÃ«n (als die zichtbaar zijn) |
| Geavanceerd | Downloadmap | add-onmap | Elke map, ook een netwerkmap (smb://, nfs://) |
| Geavanceerd | Bibliotheekmap | add-onmap | Waar de film- en serieverwijzingen komen |
| Geavanceerd | Bibliotheek dagelijks bijwerken | aan | |
| Geavanceerd | Eigen TMDb-sleutel | leeg | Optioneel, voor *Vergelijkbare films* |

---

## Webspeler (browser)

In deze repository zit ook een **webspeler** (`index.html`): Xtream-login, Live TV / Films / Series, landen- en genrefilters, EPG en 10 indelingen.

- **Lokaal:** download de repo en open `index.html`, of start `start-server.bat` en ga naar `http://localhost:8080` (ook bereikbaar vanaf je telefoon of Xbox in hetzelfde netwerk via `http://<ip-van-je-pc>:8080`).
- **Online:** <https://holtenbronxnl.github.io/xstraem/>
  *Let op:* de meeste providers gebruiken `http://`, en browsers blokkeren `http`-streams op een `https`-website. Werkt het online niet, gebruik de webspeler dan lokaal.
- **Linux-server / VM:** `bash setup-server.sh` en daarna, voor automatisch starten, `sudo bash install-service.sh`.

---

## Veelgestelde vragen en problemen

<details><summary><b>"Je provider reageert niet"</b></summary>

Je provider is niet bereikbaar. Mogelijke oorzaken:
- een storing bij de provider (wacht even),
- **een tijdelijke blokkade** omdat er te veel verbindingen waren. Die verdwijnt meestal na een paar uur vanzelf,
- een **VPN**: veel providers blokkeren VPN-adressen (fout 403). Zet je VPN uit,
- een **virusscanner of firewall** (bijv. F-Secure) blokkeert het adres van je provider. Zet het op de lijst met toegestane sites.
</details>

<details><summary><b>Wel geluid, geen beeld</b></summary>

Meestal gaat het om een **4K/HEVC**-zender en kan je apparaat die codec niet afspelen. Kies de HD-versie van de zender. Op Windows kun je ook *HEVC Video Extensions* uit de Microsoft Store installeren.
</details>

<details><summary><b>Zender hapert of stopt</b></summary>

Zet *Instellingen â†’ Weergave â†’ Live als .ts* aan. Controleer ook of je niet al op meer apparaten kijkt dan je abonnement toestaat (zie *Extra's â†’ Account*).
</details>

<details><summary><b>Ik zie mijn land niet</b></summary>

Kijk in *Live TV â†’ Alle landen...* welke code jouw provider gebruikt en voeg die toe bij *Instellingen â†’ Landen*.
</details>

<details><summary><b>Downloaden lukt niet of zender stopt tijdens downloaden</b></summary>

Een download gebruikt een verbinding van je abonnement. Mag je maar 1 verbinding tegelijk gebruiken, dan kun je tijdens het downloaden niet kijken.
</details>

<details><summary><b>Lijsten zijn verouderd</b></summary>

*Extra's â†’ Cache vernieuwen.*
</details>

<details><summary><b>Geen programmagids</b></summary>

Niet elke zender heeft EPG-gegevens. Dat hangt af van je provider.
</details>

<details><summary><b>Is dit legaal?</b></summary>

Xstraem is een speler, net als VLC of Kodi zelf. Het levert geen content. Zorg dat je abonnement legaal is.
</details>

Een foutmelding gevonden? Maak een [Issue](https://github.com/HoltenbronxNL/xstraem/issues) aan, met je Kodi-versie, je apparaat en het logbestand (`kodi.log`). **Zet nooit je inloggegevens in een issue.**

---

## Voor ontwikkelaars

```
xstraem/
â”œâ”€â”€ plugin.video.xstraem/     De Kodi add-on (Python 3)
â”‚   â”œâ”€â”€ addon.xml
â”‚   â”œâ”€â”€ default.py            Alle logica (router, Xtream API, cache, EPG, PVR)
â”‚   â””â”€â”€ resources/            Instellingen + vertalingen (nl_NL, en_GB)
â”œâ”€â”€ repository.xstraem/       De Kodi-repository add-on
â”œâ”€â”€ kodi/                     Gegenereerde repository (GitHub Pages)
â”œâ”€â”€ build_repo.py             Bouwt kodi/ (zips, addons.xml, md5)
â”œâ”€â”€ index.html + hls.min.js   Webspeler
â””â”€â”€ *.sh / *.bat              Hulpscripts voor een thuisserver
```

**Nieuwe versie uitbrengen:** verhoog `version` in `plugin.video.xstraem/addon.xml` â†’ `python build_repo.py` â†’ commit en push. Kodi-gebruikers krijgen de update dan automatisch.

**Gebruikte Xtream-API's:** `get_live_categories`, `get_live_streams`, `get_vod_categories`, `get_vod_streams`, `get_vod_info`, `get_series_categories`, `get_series`, `get_series_info`, `get_short_epg`, `get_simple_data_table`, `xmltv.php`, `/timeshift/`.

**Met dank aan / geÃ¯nspireerd door:** Kodi, PVR IPTV Simple Client, TMDb, hls.js, en de open-source add-ons XCUI Streams en XStream Pro.

## Licentie
[MIT](LICENSE). Vrij te gebruiken, aan te passen en te delen.
