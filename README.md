<p align="center">
  <img src="plugin.video.xstraem/icon.jpg" width="160" alt="Xstraem">
</p>

<h1 align="center">Xstraem</h1>
<p align="center"><b>De complete IPTV-ervaring voor Kodi: live TV, films en series, netjes in het Nederlands.</b><br>
Werkt met Xtream Codes en M3U-afspeellijsten. Inclusief een webspeler voor in de browser.</p>

<p align="center">
  <img src="https://img.shields.io/badge/Kodi-20%20%7C%2021-17B2E7?style=for-the-badge&logo=kodi&logoColor=white">
  <img src="https://img.shields.io/badge/versie-3.7.0-6FA8FF?style=for-the-badge">
  <img src="https://img.shields.io/badge/licentie-MIT-green?style=for-the-badge">
  <img src="https://img.shields.io/badge/taal-Nederlands-orange?style=for-the-badge">
</p>

---

> **Belangrijk:** Xstraem levert **zelf geen zenders, films of series**. Het is alleen een speler. Je hebt een eigen, **legaal** IPTV-abonnement nodig: een *Xtream Codes*-account (server-adres, gebruikersnaam en wachtwoord) **of** een *M3U-afspeellijst*. Je gegevens blijven op je eigen apparaat en gaan alleen naar jouw provider.

## Inhoud
- [Wat kan Xstraem?](#wat-kan-xstraem)
- [Installeren in Kodi](#installeren-in-kodi)
- [Eerste keer instellen](#eerste-keer-instellen)
- [Zo gebruik je het](#zo-gebruik-je-het)
- [Live TV in de Kodi TV-gids](#live-tv-in-de-kodi-tv-gids)
- [Films en series in de Kodi-bibliotheek](#films-en-series-in-de-kodi-bibliotheek)
- [Skins, widgets en TMDb Helper](#skins-widgets-en-tmdb-helper)
- [Profielen, M3U en downloads](#profielen-m3u-en-downloads)
- [Alle instellingen](#alle-instellingen)
- [Webspeler (browser)](#webspeler-browser)
- [Veelgestelde vragen en problemen](#veelgestelde-vragen-en-problemen)
- [Privacy en veiligheid](#privacy-en-veiligheid)
- [Versiegeschiedenis](#versiegeschiedenis)
- [Voor ontwikkelaars](#voor-ontwikkelaars)

---

## Wat kan Xstraem?

### 📺 Live TV
- **Eerst per land, dan per categorie**, precies zoals je provider ze indeelt. Bijvoorbeeld *Nederland → Algemeen / Sport / Viaplay / Films / Kinderen*. Je kiest zelf welke landen je ziet.
- **Alle zenders van een land** in één lijst, naast de losse categorieën.
- **Wat er nu speelt, direct in de lijst**, met voortgang: `NPO 1 HD   Boer zoekt vrouw (45%)`. In het infovak staat ook wat er straks komt.
- **Programmagids** per zender, met de beschrijving van elk programma.
- **Live TV pauzeren en terugspoelen** (timeshift).
- **Zenders verbinden automatisch opnieuw** als de stream hapert of wegvalt: je ziet hooguit een korte hapering, in plaats van een zwart scherm. Xstraem sluit eerst de oude verbinding, zodat je bij een abonnement met 1 verbinding geen foutmelding krijgt.
- **[R]-label** bij zenders waarop je kunt terugkijken.
- **Live sport nu**: alleen sportzenders en PPV-kanalen waar nú echt een wedstrijd of evenement op staat, gesorteerd op tijd:
  `16:55  LIVE  Formule 1 Grand Prix van Qatar   Viaplay PPV 16`

### ⏪ Terugkijken (catch-up)
- Alle zenders met een archief op één plek.
- Programma's per dag (*Vandaag, Gisteren, Vrijdag 27 november ...*). Eén klik en het begint.

### 🎬 Films
- **Nieuw toegevoegd**, **Best beoordeeld**, of bladeren per land en categorie (Netflix, Videoland, Disney+, HBO Max ...).
- Per film een **volledig info-scherm in het Nederlands**: poster en achtergrond, verhaal, Kijkwijzer-leeftijd, score met aantal stemmen, cast met foto's en rollen, regisseur, schrijvers, studio, land, IMDb-nummer, duur en trailer.
- **Vergelijkbare films**: aanbevelingen van TMDb, maar alleen titels die jouw provider ook echt heeft.
- **Verras me!** kiest een willekeurige film met een score van 7 of hoger.

### 📚 Series
- Serie → **seizoenen** (met seizoensposter) → **afleveringen**, met eigen afbeelding, Nederlandse beschrijving, uitzenddatum, gastrollen en duur.
- **Volgende aflevering**: na het kijken staat de volgende klaar in het hoofdmenu, ook over seizoenen heen.
- **Automatisch doorkijken**: aan het einde van een aflevering start de volgende, via de **Up Next**-add-on (mooi venster met aftelling) of met de eigen aftelling van 10 seconden.

> De film- en serie-info komt van **TMDb**. Daardoor zie je ook mooie posters als de plaatjes van je provider niet werken. De info wordt 30 dagen bewaard: de eerste keer duurt een pagina een paar seconden, daarna gaat het direct.

### 🏠 Kodi zoals het hoort
- **Live TV in de Kodi TV-gids**: met één klik staan je zenders in de officiële **TV**-sectie van Kodi, met volledige programmagids en terugkijken. [Meer info](#live-tv-in-de-kodi-tv-gids)
- **Films en series in de Kodi-bibliotheek**: je films en series in Kodi's eigen **Films** en **Series**, met bekeken-vinkjes, filters en "Recent toegevoegd". [Meer info](#films-en-series-in-de-kodi-bibliotheek)
- **Werkt met skins en builds** zoals Diggz Xenon, Arctic Horizon 2 en Eminence: speel films en series van je skin-startscherm af via je eigen provider (TMDb Helper), en zet Xstraem-rijen als widget op je startscherm. [Meer info](#skins-widgets-en-tmdb-helper)

### ⭐ Handig
| Functie | Uitleg |
|---|---|
| **Verder kijken** | Wat je het laatst keek, staat bovenaan het hoofdmenu |
| **Laatst bekeken** | Je kijkgeschiedenis (40 items), te wissen |
| **Favorieten** | Zenders, films en series, via het contextmenu |
| **Zoeken** | In zenders, films en series tegelijk, met je laatste 15 zoekopdrachten |
| **Meerdere profielen** | Meerdere providers of accounts naast elkaar, met één klik wisselen |
| **M3U-afspeellijsten** | Ook voor providers zonder Xtream-login |
| **Downloaden** | Films en afleveringen op de achtergrond downloaden, ook naar een netwerkmap |
| **Kinderslot** | Volwassen content verbergen, optioneel met PIN |
| **Account** | Verloopdatum, aantal verbindingen en formaten. Je krijgt een waarschuwing als je abonnement binnen 7 dagen afloopt |
| **Snel en zuinig** | Lijsten verschijnen direct; ontbrekende posters en info komen op de achtergrond binnen en de lijst ververst zichzelf. Lijsten worden op schijf bewaard. Xstraem stuurt nooit te veel verzoeken tegelijk (providers blokkeren je anders tijdelijk). Reageert je provider even niet, dan zie je de laatst bekende lijsten |
| **Nette namen** | `NL - THE MATRIX REVOLUTIONS 4K` wordt `The Matrix Revolutions 4K (2003)`, en speciale tekens zoals `ᴿᴬᵂ` worden gewone tekst |

---

## Installeren in Kodi

Werkt op **Windows, Android / Android TV, Fire TV, Nvidia Shield, Linux, macOS en Raspberry Pi**, met Kodi 20 (Nexus) of Kodi 21 (Omega).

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
Download [`plugin.video.xstraem-3.7.0.zip`](https://holtenbronxnl.github.io/xstraem/kodi/plugin.video.xstraem/plugin.video.xstraem-3.7.0.zip) (of haal hem van de [Releases](https://github.com/HoltenbronxNL/xstraem/releases)-pagina), zet hem op je apparaat en kies in Kodi **Add-ons → Installeren vanuit zip-bestand**.
*Let op: met deze methode krijg je geen automatische updates.*

---

## Eerste keer instellen

1. Open **Add-ons → Video-add-ons → Xstraem**. Xstraem vraagt nu om je gegevens (je kunt ook zelf *Extra's → Instellingen* openen).
2. **Heb je een Xtream Codes-account?** Laat **Bron** op *Xtream Codes* staan en vul in:
   | Veld | Voorbeeld |
   |---|---|
   | Server-URL | `http://mijnprovider.nl:8080` |
   | Gebruikersnaam | van je provider |
   | Wachtwoord | van je provider |

   **Heb je alleen een M3U-link?** Zet **Bron** op *M3U-afspeellijst* en vul de **M3U-link** in, en eventueel een **EPG-link** voor de programmagids.
3. Kies onder **Weergave → Landen** welke landen je wilt zien, bijvoorbeeld `NL,BE,DE,UK,EN,US`.
4. Klik op **OK**. Klaar.

> **Tip:** welke landcodes je provider gebruikt, zie je in *Live TV → Alle landen...*.

---

## Zo gebruik je het

```
Xstraem
├── Volgende aflevering:  <na het kijken van een aflevering>
├── Verder kijken:        <wat je het laatst keek>
├── Live TV ─────────── Nederland ─── Alle zenders / Algemeen / Sport / ...
│                       Belgie
│                       ...
│                       Alle landen...
├── Films ───────────── Nieuw toegevoegd / Best beoordeeld / Per land en categorie
├── Series ──────────── land ─── categorie ─── serie ─── seizoen ─── aflevering
├── Live sport nu ───── evenementen nu en straks + sportzenders met wat er speelt
├── Terugkijken ─────── zender ─── Vandaag / Gisteren / ... ─── programma
├── Favorieten
├── Laatst bekeken
├── Zoeken ──────────── nieuwe zoekopdracht / zoeken in alle landen / eerdere zoekopdrachten
├── Verras me!
└── Extra's ─────────── Kodi TV-gids koppelen / Kodi-bibliotheek / TMDb Helper / Widgets /
                        Profielen / Downloads / Up Next installeren / Account / Cache vernieuwen /
                        Instellingen
```

**Contextmenu** (rechtermuisklik, toets **C**, of lang indrukken op de afstandsbediening):

| Bij | Opties |
|---|---|
| Zender | Programmagids · Terugkijken · Toevoegen aan favorieten |
| Film | Volledige info · Trailer bekijken · Vergelijkbare films · Downloaden · Favoriet |
| Serie | Volledige info · Trailer bekijken · Favoriet |
| Aflevering | Volledige info · Downloaden |

> Trailers spelen via de **YouTube**-add-on, of via **TMDbM Trailers** als je die hebt (die werkt zonder YouTube-add-on). Heb je geen van beide, dan biedt Xstraem de YouTube-add-on aan.

---

## Live TV in de Kodi TV-gids

Met één klik staan je zenders in de officiële **TV**-sectie van Kodi, met volledige programmagids, terugkijken en zenderlogo's.

1. Xstraem → **Extra's** → **Kodi TV-gids koppelen**.
2. Kies welke categorieën in de gids komen. Van je eerste land staan alle gewone zenders al aangevinkt, van de andere landen de hoofdcategorieën (algemeen, nieuws, sport, kids, documentaire, entertainment). PPV, radio en dubbele 4K-versies staan uit, zodat de gids snel blijft.
3. Xstraem maakt de zenderlijst, downloadt de programmagids, houdt alleen jouw zenders over en stelt **PVR IPTV Simple Client** automatisch in (en installeert hem als dat nodig is).
4. Kies **Ja** om Kodi te herstarten, en ga daarna in het Kodi-hoofdmenu naar **TV** → **Gids**.

Heb je de **Diggz TV Guide Lite** (programmagids in rasterweergave)? Dan vult Xstraem die meteen ook met dezelfde zenders en gids.

Wil je de gids verversen of andere categorieën kiezen? Voer *Kodi TV-gids koppelen* gewoon opnieuw uit.

---

## Films en series in de Kodi-bibliotheek

Net zoals live TV in Kodi's **TV**-sectie staat, zet Xstraem je films en series in Kodi's eigen **Films** en **Series**, volledig automatisch en snel.

1. Xstraem → **Extra's** → **Kodi-bibliotheek (Films & Series)**.
2. Kies **Alles automatisch**. Xstraem neemt de film- en seriecategorieën van je hoofdland. Liever zelf kiezen? Gebruik *Films: categorieën kiezen* of *Series: categorieën kiezen*.
3. Klaar. Je ziet rechtsboven een klein voortgangsbalkje, en je kunt gewoon doorkijken. Daarna staan je films en series in het Kodi-hoofdmenu onder **Films** en **Series**.

**Waarom het zo snel is:** Xstraem haalt zelf alle info op, met 10 verzoeken tegelijk bij TMDb, en schrijft per film, serie en aflevering een volledig infobestand. Kodi hoeft daardoor niets meer op te zoeken. In onze test kreeg Xstraem de info van **7.696 films in 5 minuten** binnen; Kodi's eigen scraper deed er ruim een uur over. De dagelijkse update duurt daarna **een paar seconden**, omdat alleen nieuwe titels info nodig hebben.

Wat je krijgt:
- Per film en serie: Nederlandse beschrijving, poster, achtergrond, titel-logo, landschapsafbeelding, Kijkwijzer, score met stemmen, genres, studio, land, regisseur, schrijvers, cast met foto's en rollen, trailer en IMDb-nummer.
- Per aflevering: titel, beschrijving, afbeelding, uitzenddatum, duur, regie en gastrollen. Seizoenen krijgen een eigen poster.
- Alle Kodi-functies: bekeken-vinkjes, filters, sorteren, "Recent toegevoegd" op het startscherm, slimme afspeellijsten en zoeken.
- **Dagelijks automatisch bijwerken**: nieuwe titels komen erbij, verdwenen titels gaan eruit, nooit tijdens het kijken. Voor series vraagt Xstraem alleen opnieuw afleveringen op als je provider meldt dat de serie veranderd is.
- Afspelen loopt via Xstraem, dus *Volgende aflevering*, Up Next en het automatisch opnieuw verbinden werken ook vanuit de bibliotheek.
- Wordt Kodi tijdens het vullen afgesloten, dan maakt Xstraem het na de volgende start vanzelf af.
- **Bibliotheek weghalen** haalt alles netjes weer uit Kodi.

> Voor series moet Xstraem bij je provider per serie de afleveringen opvragen. Dat gebeurt bewust rustig (5 tegelijk), zodat je provider je niet blokkeert. De eerste keer kan dat bij duizenden series een tijdje duren; daarna gaat het vanzelf en snel.

---

## Skins, widgets en TMDb Helper

Gebruik je een skin of build zoals **Diggz Xenon**, **Arctic Horizon 2** of **Eminence**? Dan past Xstraem daar naadloos in.

**Afspelen vanaf je skin-startschermen (TMDb Helper)**
Die skins tonen rijen als *Trending films* en *Populaire series* via **TMDb Helper**. Xstraem meldt zich daar automatisch aan als speler: *Xstraem (eigen IPTV)*. Kies je zo'n film of aflevering, dan zoekt Xstraem hem in je eigen catalogus (op TMDb-nummer, anders op titel en jaar) en speelt hem af. Zijn er meerdere versies (bijvoorbeeld NL en 4K), dan kies je er een; versies uit je eigen land staan bovenaan. Staat hij niet bij je provider, dan krijg je een melding.
Handmatig aanmelden kan via *Extra's → TMDb Helper: afspelen via Xstraem*.

**Widgets op je startscherm**
In je skin: *Widget toevoegen → Add-on → Xstraem*, en kies een map. Aanraders staan onder *Extra's → Widgets voor je startscherm*: Verder kijken, Nieuwe films, Best beoordeelde films, Live sport nu en Favorieten. Widgets laden op de achtergrond, zonder vensters in beeld.

**Mooie artwork**
Naast posters en achtergronden geeft Xstraem ook **titel-logo's** (clearlogo) en **landschapsafbeeldingen** mee, die deze skins groot op het startscherm tonen.

---

## Profielen, M3U en downloads

**Meerdere profielen**: *Extra's → Profielen → Profiel toevoegen*. Kies *Xtream Codes* of *M3U-afspeellijst*, geef het profiel een naam en vul de gegevens in. Xstraem controleert meteen of inloggen lukt. Wisselen doe je met één klik in hetzelfde menu; elk profiel heeft een eigen cache.

**M3U-afspeellijsten**: zenders, films en series worden per groep getoond, met landen, zoeken, favorieten en de Kodi TV-gids (met je eigen EPG-link). Is je M3U-link een Xtream-link (met gebruikersnaam en wachtwoord erin), dan gebruikt Xstraem automatisch de Xtream-gegevens. Zo krijg je ook programmagids, terugkijken en film-info.

**Downloaden**: kies *Downloaden* in het contextmenu van een film of aflevering. De download loopt op de achtergrond met voortgang en is te stoppen. Je bestanden staan onder *Extra's → Downloads*. De map kies je zelf in de instellingen, ook een netwerkmap.

---

## Alle instellingen

| Tabblad | Instelling | Standaard | Uitleg |
|---|---|---|---|
| Account | Bron | Xtream Codes | *Xtream Codes* of *M3U-afspeellijst* |
| Account | Server-URL, gebruikersnaam, wachtwoord | leeg | Bij Xtream Codes |
| Account | M3U-link, EPG-link | leeg | Bij een M3U-afspeellijst |
| Weergave | Landen | `NL,BE,DE,UK,EN,US` | Landcodes, komma-gescheiden. Het eerste land is je hoofdland |
| Weergave | Nu/Straks in zenderlijst | aan | Uitzetten maakt de zenderlijsten iets sneller |
| Weergave | Items per pagina | 40 | Films en series per pagina |
| Weergave | Zenders automatisch opnieuw verbinden | aan | Houdt live TV draaiend als de stream hapert of wegvalt |
| Weergave | Live TV pauzeren en terugspoelen | aan | Gebruikt InputStream FFmpeg Direct (standaard aanwezig in Kodi) |
| Weergave | Automatisch volgende aflevering | aan | Via Up Next, of de eigen aftelling van 10 seconden |
| Weergave | Live zenders afspelen als .ts | uit | Soms stabieler bij haperende zenders |
| Geavanceerd | Cache-duur | 12 uur | Hoe lang lijsten bewaard blijven |
| Geavanceerd | Volwassen content verbergen | aan | |
| Geavanceerd | PIN voor volwassen content | leeg | Wordt gevraagd bij volwassen categorieën (als die zichtbaar zijn) |
| Geavanceerd | Downloadmap | add-onmap | Elke map, ook een netwerkmap (`smb://`, `nfs://`) |
| Geavanceerd | Bibliotheekmap | add-onmap | Waar de film- en serieverwijzingen voor de Kodi-bibliotheek komen |
| Geavanceerd | Kodi-bibliotheek dagelijks bijwerken | aan | |
| Geavanceerd | Eigen TMDb API-sleutel | leeg | Optioneel. Zonder eigen sleutel gebruikt Xstraem die van Kodi |

---

## Webspeler (browser)

In deze repository zit ook een **webspeler** (`index.html`): Xtream-login, Live TV / Films / Series, landen- en genrefilters, programmagids en 10 indelingen.

**Ingebouwde audio- en videocodecs:** de webspeler speelt zelf H.264/AAC en schakelt automatisch over op de meegeleverde **FFmpeg-codecspeler** (WebAssembly) als een stream iets anders gebruikt, zoals HEVC/H.265, 10-bit, AC-3, E-AC-3, DTS, MKV, AVI of TS. Die zet het beeld en geluid dan live om naar H.264/AAC (maximaal 1080p), zodat je ook op browsers zonder HEVC-ondersteuning beeld én geluid houdt. De codecspeler wordt pas geladen als hij nodig is (eenmalig ongeveer 32 MB) en werkt volledig lokaal in de browser. Met de knop **Codec-fix** kun je hem ook handmatig forceren, bijvoorbeeld als een stream wel beeld maar geen geluid geeft.

- **Lokaal:** download de repository en open `index.html`, of start `start-server.bat` en ga naar `http://localhost:8080`. Andere apparaten in hetzelfde netwerk (telefoon, tablet, Xbox) gebruiken `http://<ip-van-je-pc>:8080`.
- **Online:** <https://holtenbronxnl.github.io/xstraem/>
  *Let op:* de meeste providers gebruiken `http://`, en browsers blokkeren `http`-streams op een `https`-website. Werkt het online niet, gebruik de webspeler dan lokaal.
- **Linux-server of virtuele machine:** `bash setup-server.sh`, en daarna voor automatisch starten `sudo bash install-service.sh`.

---

## Veelgestelde vragen en problemen

<details><summary><b>"Je provider reageert niet"</b></summary>

Je provider is niet bereikbaar. Mogelijke oorzaken:
- een storing bij de provider (wacht even);
- **een tijdelijke blokkade** omdat er te veel verbindingen waren. Die verdwijnt meestal na een paar uur vanzelf;
- een **VPN**: veel providers blokkeren VPN-adressen (fout 403). Zet je VPN uit;
- een **virusscanner of firewall** (bijvoorbeeld F-Secure) blokkeert het adres van je provider. Zet het op de lijst met toegestane sites.

Zolang je provider niet reageert, toont Xstraem de laatst bekende lijsten.
</details>

<details><summary><b>Wel geluid, geen beeld</b></summary>

In de **webspeler** schakelt Xstraem automatisch over op de ingebouwde codecspeler (H.264/AAC). Blijft het beeld weg, klik dan op **Codec-fix**. Bij **Kodi** gaat het meestal om een **4K/HEVC**-zender die je apparaat niet kan afspelen: kies de HD-versie van de zender, of installeer op Windows *HEVC Video Extensions* uit de Microsoft Store.
</details>

<details><summary><b>Zender hapert of stopt</b></summary>

Controleer of *Instellingen → Weergave → Zenders automatisch opnieuw verbinden* aan staat. Helpt dat niet, zet dan ook *Live zenders afspelen als .ts* aan. Controleer daarnaast of je niet op meer apparaten tegelijk kijkt dan je abonnement toestaat (zie *Extra's → Account*).
</details>

<details><summary><b>Geen posters of beschrijving</b></summary>

Xstraem haalt de info bij TMDb op. Heeft een titel geen TMDb-nummer bij je provider, dan gebruikt Xstraem de info van de provider zelf. Kies eventueel *Extra's → Cache vernieuwen*.
</details>

<details><summary><b>Ik zie mijn land niet</b></summary>

Kijk in *Live TV → Alle landen...* welke code jouw provider gebruikt, en voeg die toe bij *Instellingen → Landen*.
</details>

<details><summary><b>Films of series verschijnen niet in de Kodi-bibliotheek</b></summary>

Kijk rechtsboven of het voortgangsbalkje van Xstraem nog loopt. De eerste keer kost vooral het ophalen van de afleveringen van series tijd. Kies daarna eventueel *Extra's → Kodi-bibliotheek → Bibliotheek nu bijwerken*.
</details>

<details><summary><b>Downloaden lukt niet, of de zender stopt tijdens het downloaden</b></summary>

Een download gebruikt een verbinding van je abonnement. Mag je maar 1 verbinding tegelijk gebruiken, dan kun je tijdens het downloaden niet kijken.
</details>

<details><summary><b>Lijsten zijn verouderd</b></summary>

Kies *Extra's → Cache vernieuwen*.
</details>

<details><summary><b>Geen programmagids</b></summary>

Niet elke zender heeft programmagegevens. Dat hangt af van je provider.
</details>

<details><summary><b>Is dit legaal?</b></summary>

Xstraem is een speler, net als VLC of Kodi zelf. Het levert geen content. Zorg dat je abonnement legaal is.
</details>

Een fout gevonden? Maak een [Issue](https://github.com/HoltenbronxNL/xstraem/issues) aan, met je Kodi-versie, je apparaat en het logbestand (`kodi.log`). **Zet nooit je inloggegevens in een issue.**

---

## Privacy en veiligheid

- Je inloggegevens worden alleen op je eigen apparaat opgeslagen (in de Kodi-instellingen) en alleen naar je eigen provider gestuurd.
- Voor film- en serie-info vraagt Xstraem gegevens op bij **TMDb**, alleen op basis van titel- en TMDb-nummers. Je inloggegevens gaan daar niet heen.
- Xstraem verzamelt geen gebruiksgegevens.
- Deze repository bevat **geen** inloggegevens. Het release-script controleert dat bij elke nieuwe versie automatisch.

---

## Versiegeschiedenis

| Versie | Belangrijkste wijzigingen |
|---|---|
| **3.7.0** | Lijsten verschijnen direct (info op de achtergrond), Kodi-bibliotheek veel sneller en volledig automatisch: Xstraem schrijft zelf alle info (7.696 films in 5 minuten), knop *Alles automatisch*, alles op de achtergrond, slimme dagelijkse updates, robuuster bij afwijkende series |
| **3.6.0** | Zenders verbinden automatisch opnieuw bij haperen (stream-proxy), trailers via TMDbM Trailers, Diggz TV Guide automatisch gevuld |
| **3.5.0** | Speler voor TMDb Helper (afspelen vanaf skin-startschermen), widgets zonder vensters, titel-logo's en landschapsafbeeldingen voor skins |
| **3.4.0** | Volledige Nederlandse film- en serie-info via TMDb: posters, cast met foto's, Kijkwijzer, afleveringsinfo |
| **3.3.0** | Films en series in de Kodi-bibliotheek, met dagelijks automatisch bijwerken |
| **3.2.1** | Slimmere *Live sport nu*, TV-gids met categoriekeuze (veel sneller), nette namen |
| **3.2.0** | Meerdere profielen, M3U-afspeellijsten, automatisch volgende aflevering (Up Next), downloaden |
| **3.1.0** | Live TV pauzeren, *Volgende aflevering*, *Live sport nu*, alles per land, zoekgeschiedenis |
| **3.0.1** | Kodi-repository met automatische updates |
| **3.0.0** | Volledig vernieuwd: TV-gids, terugkijken, film-info, favorieten, zoeken, *Verras me!* |

Alle versies met downloads staan op de [Releases](https://github.com/HoltenbronxNL/xstraem/releases)-pagina.

---

## Voor ontwikkelaars

```
xstraem/
├── plugin.video.xstraem/     De Kodi-add-on (Python 3)
│   ├── addon.xml
│   ├── default.py            Alle logica: Xtream/M3U, profielen, cache, EPG, TMDb, PVR, bibliotheek, downloads
│   ├── service.py            Achtergronddienst: stream-proxy (opnieuw verbinden), volgende aflevering,
│   │                         dagelijkse bibliotheek-update, TMDb Helper-speler
│   └── resources/            Instellingen en vertalingen (nl_NL, en_GB)
├── repository.xstraem/       De Kodi-repository-add-on
├── kodi/                     Gegenereerde Kodi-repository (gepubliceerd via GitHub Pages)
├── build_repo.py             Bouwt kodi/ (zips, addons.xml, md5) en controleert de XML
├── release.py                Brengt een nieuwe versie uit
├── index.html + hls.min.js   Webspeler
├── ffmpeg/                   FFmpeg-codecspeler voor de webspeler (WebAssembly, ±32 MB, wordt lui geladen)
└── *.sh / *.bat              Hulpscripts voor een thuisserver
```

**Nieuwe versie uitbrengen:**
```
python release.py <versie> "<korte samenvatting>" notities.md
```
Dit hoogt het versienummer op, bouwt de Kodi-repository, controleert dat er geen inloggegevens in de repository staan, pusht naar GitHub en maakt een release met downloads. Kodi-gebruikers met de repository krijgen de update automatisch.
De controle op inloggegevens gebruikt een lokaal bestand `.leakcheck` (één zoekwoord per regel). Dat bestand staat in `.gitignore` en gaat nooit naar GitHub.

**Gebruikte Xtream-API's:** `get_live_categories`, `get_live_streams`, `get_vod_categories`, `get_vod_streams`, `get_vod_info`, `get_series_categories`, `get_series`, `get_series_info`, `get_short_epg`, `get_simple_data_table`, `xmltv.php`, `/timeshift/`.

**Met dank aan / geïnspireerd door:** Kodi, PVR IPTV Simple Client, Up Next, TMDb Helper, TMDb, hls.js, GIPTV, en de open-source add-ons XCUI Streams en XStream Pro.

## Licentie
[MIT](LICENSE). Vrij te gebruiken, aan te passen en te delen.

<sub>Deze add-on gebruikt de TMDb API, maar wordt niet ondersteund of gecertificeerd door TMDb.</sub>
