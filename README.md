<p align="center">
  <img src="plugin.video.xstraem/icon.jpg" width="160" alt="Xstraem">
</p>

<h1 align="center">Xstraem</h1>
<p align="center"><b>De complete Xtream Codes IPTV-ervaring voor Kodi, plus een webspeler voor in de browser.</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/Kodi-20%20%7C%2021-17B2E7?style=for-the-badge&logo=kodi&logoColor=white">
  <img src="https://img.shields.io/badge/versie-3.0.1-6FA8FF?style=for-the-badge">
  <img src="https://img.shields.io/badge/licentie-MIT-green?style=for-the-badge">
  <img src="https://img.shields.io/badge/taal-Nederlands-orange?style=for-the-badge">
</p>

---

> **Belangrijk:** Xstraem levert **zelf geen zenders, films of series**. Het is alleen een speler. Je hebt een eigen, **legaal** IPTV-abonnement nodig dat met *Xtream Codes* werkt (server-adres, gebruikersnaam en wachtwoord). Je gegevens blijven op je eigen apparaat en gaan alleen naar jouw provider.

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
- **Eerst per land, dan per categorie.** Bijvoorbeeld *Nederland → Algemeen / Sport / Films / Kinderen*. Je kiest zelf welke landen je ziet.
- **Wat er nu speelt, direct in de lijst**, met voortgang: `NPO 1 HD   Boer zoekt vrouw (45%)`. In het infovak staat ook wat er **straks** komt.
- **Programmagids** per zender (contextmenu), met de beschrijving van elk programma.
- **[R]-label** bij zenders waarop je kunt terugkijken.

### Terugkijken (catch-up)
- Alle zenders met een archief op één plek.
- Programma's per dag: *Vandaag, Gisteren, Vrijdag 27 november ...*. Eén klik en het begint.

### Kodi TV-gids (PVR)
- Met **één klik** staan je zenders in de officiële **TV**-sectie van Kodi, met een volledige programmagids, terugkijken en zenderlogo's.
- De gids wordt **gefilterd** op jouw landen, zodat hij snel laadt.

### Films
- **Nieuw toegevoegd**, **Best beoordeeld**, of bladeren per land en categorie (Netflix, Videoland, Disney+, HBO Max ...).
- Per film: **poster, achtergrond, verhaal, cast, regisseur, score, jaar, duur en trailer**.
- **Vergelijkbare films**: aanbevelingen van TMDb, maar alleen titels die jouw provider ook echt heeft.
- **Verras me!** kiest een willekeurige film met een score van 7 of hoger.

### Series
- Serie → **seizoenen** → **afleveringen**, met beschrijving, afbeelding en duur.

### Handig
| Functie | Uitleg |
|---|---|
| **Verder kijken** | Wat je het laatst keek, staat bovenaan het hoofdmenu |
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
   Kodi → ⚙️ Instellingen → **Systeem** → **Add-ons** → zet **Onbekende bronnen** aan → bevestig met **Ja**.

2. **Bron toevoegen**
   ⚙️ Instellingen → **Bestandsbeheer** → **Bron toevoegen** → klik op *&lt;Geen&gt;* en typ precies:
   ```
   https://holtenbronxnl.github.io/xstraem/kodi/
   ```
   Geef de bron de naam **xstraem** → **OK**.

3. **Repository installeren**
   ⚙️ Instellingen → **Add-ons** → **Installeren vanuit zip-bestand** → **xstraem** → `repository.xstraem-1.0.0.zip`.
   Wacht op de melding *"Xstraem Repository add-on ingeschakeld"*.

4. **Xstraem installeren**
   **Installeren vanuit repository** → **Xstraem Repository** → **Video-add-ons** → **Xstraem** → **Installeren**.

Klaar. Nieuwe versies komen voortaan automatisch binnen.

### Methode 2: los zip-bestand
Download [`plugin.video.xstraem-3.0.1.zip`](https://holtenbronxnl.github.io/xstraem/kodi/plugin.video.xstraem/plugin.video.xstraem-3.0.1.zip) (of pak hem van de [Releases](https://github.com/HoltenbronxNL/xstraem/releases)-pagina), zet het op je apparaat en kies in Kodi **Add-ons → Installeren vanuit zip-bestand**.
*Let op: met deze methode krijg je geen automatische updates.*

---

## Eerste keer instellen

1. Open **Add-ons → Video-add-ons → Xstraem**.
2. Xstraem vraagt om je gegevens (of open zelf *Extra's → Instellingen*):
   | Veld | Voorbeeld |
   |---|---|
   | Server-URL | `http://mijnprovider.nl:8080` |
   | Gebruikersnaam | van je provider |
   | Wachtwoord | van je provider |
3. Kies onder **Weergave → Landen** welke landen je wilt zien, bijvoorbeeld `NL,BE,DE,UK,EN,US`.
4. Klik op **OK**. Klaar.

> Tip: je landcodes zie je zelf terug in *Live TV → Alle landen...*. Daar staan alle landen die jouw provider aanbiedt.

---

## Zo gebruik je het

```
Xstraem
├── Verder kijken: <laatst bekeken>
├── Live TV ─────────── Nederland ─── Algemeen ─── NPO 1 HD   Journaal (40%)  [R]
│                       Belgie        Sport
│                       ...           Films ...
│                       Alle landen...
├── Films ───────────── Nieuw toegevoegd / Best beoordeeld / Per land en categorie
├── Series ──────────── land ─── categorie ─── serie ─── seizoen ─── aflevering
├── Terugkijken ─────── zender ─── Vandaag / Gisteren / ... ─── programma
├── Favorieten
├── Laatst bekeken
├── Zoeken
├── Verras me!
└── Extra's ─────────── Kodi TV-gids koppelen / Account / Zoeken in alle landen /
                        Cache vernieuwen / Instellingen
```

**Contextmenu** (rechtermuisklik, toets **C**, of lang indrukken op de afstandsbediening):

| Bij | Opties |
|---|---|
| Zender | Programmagids · Terugkijken · Toevoegen aan favorieten |
| Film | Volledige info · Trailer bekijken · Vergelijkbare films · Favoriet |
| Serie | Volledige info · Trailer bekijken · Favoriet |

> Trailers spelen via de **YouTube**-add-on. Heb je die nog niet, dan biedt Xstraem hem automatisch aan.

---

## Kodi TV-gids koppelen

1. Xstraem → **Extra's** → **Kodi TV-gids koppelen**.
2. Bevestig. Xstraem:
   - maakt een zenderlijst van jouw landen (zonder volwassen content),
   - downloadt de programmagids en houdt alleen jouw zenders over,
   - stelt **PVR IPTV Simple Client** automatisch in (en installeert hem als dat nodig is), met terugkijken.
3. Kies **Ja** om Kodi te herstarten.
4. Ga in het Kodi-hoofdmenu naar **TV** → **Gids**.

Wil je de gids verversen of een land toevoegen? Pas je landen aan en voer *Kodi TV-gids koppelen* opnieuw uit.

---

## Alle instellingen

| Tabblad | Instelling | Standaard | Uitleg |
|---|---|---|---|
| Account | Server-URL, gebruikersnaam, wachtwoord | — | Van je provider |
| Weergave | Landen | `NL,BE,DE,UK,EN,US` | Landcodes, komma-gescheiden |
| Weergave | Nu/Straks in zenderlijst | aan | Uitzetten maakt de lijsten iets sneller |
| Weergave | Items per pagina | 40 | Films en series per pagina |
| Weergave | Live als .ts | uit | Aanzetten maakt **pauzeren van live TV** mogelijk en is soms stabieler |
| Geavanceerd | Cache-duur | 12 uur | Hoe lang lijsten bewaard blijven |
| Geavanceerd | Volwassen content verbergen | aan | |
| Geavanceerd | PIN | leeg | Gevraagd bij volwassen categorieën (als die zichtbaar zijn) |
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

Zet *Instellingen → Weergave → Live als .ts* aan. Controleer ook of je niet al op meer apparaten kijkt dan je abonnement toestaat (zie *Extra's → Account*).
</details>

<details><summary><b>Ik zie mijn land niet</b></summary>

Kijk in *Live TV → Alle landen...* welke code jouw provider gebruikt en voeg die toe bij *Instellingen → Landen*.
</details>

<details><summary><b>Lijsten zijn verouderd</b></summary>

*Extra's → Cache vernieuwen.*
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
├── plugin.video.xstraem/     De Kodi add-on (Python 3)
│   ├── addon.xml
│   ├── default.py            Alle logica (router, Xtream API, cache, EPG, PVR)
│   └── resources/            Instellingen + vertalingen (nl_NL, en_GB)
├── repository.xstraem/       De Kodi-repository add-on
├── kodi/                     Gegenereerde repository (GitHub Pages)
├── build_repo.py             Bouwt kodi/ (zips, addons.xml, md5)
├── index.html + hls.min.js   Webspeler
└── *.sh / *.bat              Hulpscripts voor een thuisserver
```

**Nieuwe versie uitbrengen:** verhoog `version` in `plugin.video.xstraem/addon.xml` → `python build_repo.py` → commit en push. Kodi-gebruikers krijgen de update dan automatisch.

**Gebruikte Xtream-API's:** `get_live_categories`, `get_live_streams`, `get_vod_categories`, `get_vod_streams`, `get_vod_info`, `get_series_categories`, `get_series`, `get_series_info`, `get_short_epg`, `get_simple_data_table`, `xmltv.php`, `/timeshift/`.

**Met dank aan / geïnspireerd door:** Kodi, PVR IPTV Simple Client, TMDb, hls.js, en de open-source add-ons XCUI Streams en XStream Pro.

## Licentie
[MIT](LICENSE). Vrij te gebruiken, aan te passen en te delen.
