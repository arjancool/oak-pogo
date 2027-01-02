# Changelog

Alle noemenswaardige wijzigingen in OAK. De opbouw volgt [Keep a Changelog](https://keepachangelog.com/nl/1.1.0/) en de versies volgen [Semantic Versioning](https://semver.org/lang/nl/).

## [Nog niet uitgebracht]

### Toegevoegd

- Mislukt een CI-run op `main`, dan maakt CI een issue aan met de jobs en stappen die faalden, en wijst het toe aan de eigenaar. Zo valt op dat er geen nieuwe image verschijnt. Dat bleef eind 2026 vijf weken onopgemerkt. Zolang `main` faalt, komt er per run een opmerking bij. Zodra `main` weer groen is, sluit het issue vanzelf.
- Een filter *Enig exemplaar* in de Cleanup Manager. Klik je er twee keer op, dan zie je geen Pokémon meer die het enige exemplaar van hun soort en vorm in je inventaris zijn, zoals de meldingen *Enige exemplaar van deze soort in je collectie, maar zonder waarde in gevechten*. De API kent hiervoor `only_copy` bij `/api/v1/cleanup/recommendations`.
- Een eventvorm, zoals Charmander, Charmeleon en Charizard met de bril van 2026, telt als kostuum: beschermd en met de kostuumpunten in de bewaarscore, met de reden *Eventvorm* en een eigen label. Het gaat om een vorm met een jaartal in de naam. Die staat in de export, dus het werkt ook als de Game Data de vorm nog niet kent. De analyses worden opnieuw berekend (engine cleanup-2.7).
- De CSV-exports, de printbare checklist en de namen van items volgen de gekozen taal. De interface maakt de CSV en de checklist van de actielijst zelf, zodat ook de redenen vertaald zijn. De CSV van de Pokémon Box krijgt kolomnamen in de taal van de interface, of anders in de taal die de gebruiker koos. De Engelse itemnamen komen uit de spelteksten van Pokémon GO, zie `docs/DATA_SOURCES.md`.
- De detailpagina toont de herkomst van een Pokémon: uitgebroed uit een ei, gevangen in een raid, in een Max Battle of na een gevecht met Team GO Rocket. Alleen die vier zijn met een echte export gecontroleerd. Een andere waarde staat er als `onbekend`, met de code. `docs/PGSHARP_INTEGRATION.md` legt uit hoe iedere waarde is gecontroleerd.
- De pagina Game Data toont van wanneer de gegevens zijn: de Game Master en PvPoke van de actieve versie, en de nieuwste Game Master bij PokeMiners. OAK leest daarvoor `timestamp.txt` van PokeMiners. Het resultaat van de laatste controle blijft op de pagina staan, met *Je hebt de nieuwste versie* of *Er is een nieuwere versie*. Een onbekende datum staat er als `onbekend`, met de reden.
- De eigenaar ziet onder Instellingen, bij Systeem, naast de draaiende versie de nieuwste release van OAK op GitHub, met de datum en een link als er een nieuwere is. OAK bewaart het antwoord 12 uur. Met `OAK_RELEASE_CHECK=false` vraagt OAK niets aan GitHub. Is GitHub niet bereikbaar, dan staat er `onbekend` met de reden.

### Beveiliging

- react-router gaat van 7.18.4 naar 7.18.8, jsdom van 26 naar 31 en de Python-image naar een nieuwere build van 3.13.18. Ook cross-spawn, semver, parse5 en minimatch zijn bijgewerkt. `npm audit` en Grype vonden hierin lekken met ernst hoog en kritiek, waardoor CI sinds 30 november faalde en er geen nieuwe image meer verscheen.
- `frontend/package.json` zet minimatch niet meer vast met `overrides`. eslint en typescript-eslint vragen nu zelf minimatch 11.
- opentelemetry-api, dat met FastAPI meekomt, gaat van 1.45.1 naar 1.45.2. Grype vond in 1.45.1 een lek met ernst gemiddeld (GHSA-mf5v-w3w3-f6cg). Dependabot werkt alleen pakketten bij die OAK zelf noemt, dus deze update bleef liggen.
- De image bevat geen pip meer. pip is alleen nodig tijdens het bouwen, en het nam eigen, oudere kopieën van urllib3, msgpack en setuptools mee. Trivy meldde daarin vijf lekken met ernst hoog. CI controleert nu dat pip ontbreekt.
- De ontwikkelgereedschappen gebruiken minimatch 11.0.4 in plaats van 10.2.6, zodat `npm audit` geen meldingen meer geeft. eslint en typescript-eslint vragen zelf nog versie 10. Daarom zet `frontend/package.json` de versie vast met `overrides`, zie `docs/SECURITY.md`. eslint controleert dezelfde bestanden als voorheen. De image verandert hierdoor niet.
- Over https heten de cookies `__Host-oak_session` en `__Host-oak_csrf`. Een subdomein kan ze dan niet zetten of vervangen. Wie OAK over https gebruikt, moet na deze update één keer opnieuw inloggen.
- Het auditlogboek bewaart een regel 365 dagen (`OAK_AUDIT_RETENTION_DAYS`). Een beëindigde of verlopen sessie verdwijnt 30 dagen later uit de database. Bij een mislukte inlogpoging met een onbekende naam bewaart OAK alleen de eerste twee tekens en de lengte.
- De ID van een verwijderd traineraccount komt nooit meer terug (migratie 0009). Migraties draaien voortaan met foreign keys uit en worden daarna gecontroleerd, zodat het herbouwen van een tabel geen rijen van andere tabellen meeneemt.
- Ieder verzoek mag hoogstens 1 MB groot zijn. Alleen de webhook en de twee uploads houden hun grens van `OAK_MAX_IMPORT_MB`. Pas de grens in je reverse proxy aan zoals in `docs/DEPLOYMENT.md`.
- Een export heeft grenzen aan zijn opbouw: hoogstens 25.000 Pokémon-records, 500.000 objecten en lijsten, 4 miljoen waarden, 32 niveaus en 1.000 velden per object. OAK leest, filtert en bewaart een export voordat het de database op slot zet, en hoogstens twee tegelijk.
- Een import bewaart per ernst hoogstens 500 meldingen. Een taak die drie keer is onderbroken, start niet opnieuw.
- De blokkade na mislukte inlogpogingen geldt per gebruikersnaam en adres. Vanaf een ander adres kan een gebruiker gewoon inloggen. Veel mislukte pogingen voor één naam vanaf verschillende adressen vertragen alleen. Pogingen die tegelijk binnenkomen, kunnen een grens niet meer passeren, en een IPv6-adres telt per /64-blok.
- `docs/DEPLOYMENT.md` raadt aan om in `OAK_TRUSTED_PROXY_CIDRS` alleen het adres van de proxy te zetten, niet de hele Docker-range.
- Inloggen, de setup en registreren hashen of controleren het wachtwoord buiten de schrijftransactie. Andere schrijvers hoeven daar niet meer op te wachten.
- De geheime sleutel in `/data/.secret_key` heeft vanaf het begin de rechten 600. Is het bestand leeg of te kort, dan start OAK niet en zegt waarom, in plaats van stil een nieuwe sleutel te maken. De datamap krijgt de rechten 700 en nieuwe bestanden `umask 077`.
- De opgeslagen kopie van een export bewaart van een Pokémon alleen de velden die OAK leest, en onbekende velden alleen als ze onschuldig zijn. Het privacyfilter herkent meer gevoelige veldnamen, ook met cijfers zoals `s2Id`. Bewaarde exports worden bij de volgende start opnieuw gefilterd.

- Wachtwoord wijzigen heeft een grens op foute pogingen, en iedere foute poging komt in het auditlogboek. Na een wijziging eindigen alle sessies, ook de huidige, en krijgt de browser een nieuwe sessie. Hoogstens vier Argon2-berekeningen draaien tegelijk.
- Een eigen spritebron moet een `https://`-adres met een gewone hostnaam zijn. Alleen de host en de poort komen in de Content-Security-Policy. Een ongeldige `OAK_SPRITE_URL_TEMPLATE` negeert OAK met een melding.
- Downloads van de Game Data en de eventkalender hebben een maximale grootte, gaan alleen over https en volgen een doorverwijzing alleen naar dezelfde host. Bij een dataset staat het adres waar de inhoud echt vandaan kwam.
- Een lege eventkalender laat de vorige events staan, met een melding. Eerder verdwenen dan alle events en de regels voor *even bewaren*.
- Een geldig webhook-token werkt ook vanaf een adres dat eerder veel ongeldige tokens stuurde. Alleen ongeldige tokens worden dan geweigerd.
- Handmatige uploads en nieuwe pogingen zijn begrensd op 30 per gebruiker per uur, en per traineraccount wacht hoogstens één handmatige import.
- De structuursamenvatting van een import houdt per lijst hoogstens 200 namen, en een sleutel die geen veldnaam is, staat er als `*`.
- Geldige maar onverwachte JSON, zoals tekst met een losse surrogate of `NaN`, geeft een geweigerde import in plaats van een fout 500. Een onverwachte structuur in de Game Data of de eventkalender wordt een mislukte versie of update op de pagina.
- De volledige systeemstatus en de controle op nieuwe Game Data zijn alleen voor de eigenaar. De versie van OAK is pas na het inloggen te zien.
- Paginanummers, id's, voorkeuren, volledigheidsinstellingen en teamleden hebben een type en een grens. Een te groot getal of een onbekend veld geeft 422 in plaats van een fout 500 of opslag zonder grens.
- De images van BuildKit en QEMU in CI staan op een digest. Dependabot stelt een nieuwe versie pas een week na verschijnen voor.
- Kleine verbeteringen uit de audit: beveiligingsheaders ook bij een fout 500, uitloggen wist altijd de cookies, inloggen beëindigt een oude sessie van dezelfde browser, het verwijderen van een back-up komt in het auditlogboek, alleen https-links bij cups, een vaste controle op bestandsnamen van Game Data en back-ups, geen waarden van databasefouten in het logboek, geen verwerking meer voor een uitgeschakelde gebruiker, en een entrypoint die alleen numerieke PUID en PGID accepteert en zonder enige capability start.

### Gewijzigd

- De vertalingen gebruiken i18next 27 en react-i18next 18. i18next 27.2.17 verhelpt ook een paar lekken, waaronder een lange waarde die de pagina kon laten hangen. Namen in een vertaalde zin worden nog steeds letterlijk getoond. Voor de ontwikkelomgeving zijn @types/node 26, gelijk aan de Node-versie van de build, en globals 17 bijgewerkt.
- De Cleanup Manager filtert met dezelfde knop *Filters* als de Pokémon Box, in plaats van een rij keuzelijsten. De knop toont hoeveel filters aan staan en opent een paneel met keuzes die je aanklikt: één keer voor alleen deze, twee keer voor juist niet, drie keer voor geen filter. *Wissen* zet alle filters uit. Beide pagina's gebruiken dezelfde component, zodat een andere pagina hem ook kan krijgen.
- De frontend gebruikt @vitejs/plugin-react 6 en TanStack Table 9. Plugin-react 6 werkt zonder Babel, met de JSX-omzetting en fast refresh van Vite 8 zelf. De tabel in de Pokémon Box is omgezet naar de nieuwe opbouw van TanStack Table 9. Hij registreert alleen het verbergen van kolommen, omdat sorteren en bladeren op de server gebeuren. Voor de gebruiker verandert er niets. De bundel is ongeveer 14 kB kleiner. Nieuwe tests bewaken het verbergen en onthouden van kolommen en het aanvinken van rijen.
- De frontend gebruikt Vite 8 en lucide-react 1. Vite 8 bouwt met Rolldown in plaats van Rollup. De bundel blijft ongeveer even groot. Drie iconen hebben de namen uit lucide 1 gekregen: `CircleQuestionMark`, `LoaderCircle` en `CloudUpload`. Ook de indirecte pakketten zijn minstens een week oud, net als bij Dependabot.
- Naast beschermde exemplaren blijft er altijd minstens één gewoon exemplaar van iedere soort. Een shiny, een kostuum, een speciale achtergrond of een vintage Pokémon telt niet meer mee voor *Minimaal aantal exemplaren per soort*. Was zo'n beschermd exemplaar ook het beste, dan konden voorheen alle gewone exemplaren transferkandidaat worden. Nu blijft het beste gewone exemplaar, met de reden *Beste gewone exemplaar van deze soort*. Zet je op de actielijst alle gewone exemplaren van een soort, dan vraagt OAK eerst een bevestiging. De analyses worden opnieuw berekend (engine cleanup-2.13).
- De frontend wordt gebouwd en getest met Node 26 in plaats van 22, zowel in CI als in de Docker-build.
- De Python-image blijft op 3.13. Dependabot stelt alleen nog updates binnen 3.13 voor. Een nieuwe workflow draait iedere maandag de backendtests op Python 3.14 en op de nieuwste stabiele versie, zonder iets te blokkeren. Zo is te zien wanneer een overstap kan.
- Kleine updates van Dependabot (patch en minor) worden automatisch gemerged zodra alle verplichte controles slagen. Dat gebeurt alleen als de ruleset voor `main` verplichte controles heeft. Een nieuwe hoofdversie blijft handwerk. De wekelijkse controle op maandag publiceert `latest` opnieuw, zodat die updates ook in de image komen. Zie `docs/SECURITY.md`.
- In de Master League en in cups zonder CP-limiet tellen op de battlepagina's en in de Team Builder alleen Pokémon vanaf 2500 CP mee. Dat is een nieuwe cleanupregel (`master_min_cp`), die je kunt aanpassen of op 0 zetten. Het team van nu kijkt naar de huidige CP, beperkte upgrades naar de CP na de upgrades en het beste toekomstige team naar de beste CP. De leaguepagina en de Team Builder noemen de ondergrens (engine cleanup-2.12).
- De eerste variant van de Team Builder is *Sterkste team zoals je Pokémon nu zijn*, in plaats van *Beste direct inzetbare team*. Hij kiest uit iedere Pokémon die nu mee mag en rekent met het statproduct op het huidige level. Zo krijg je ook in de Master League een team met wat je nu hebt. Daar haalt bijna geen Pokémon 95 procent van zijn CP op level 40, zodat die variant leeg bleef, ook bij een collectie met een Gyarados van 3054 CP op level 34. De leaguepagina heeft een kolom *Nu* en de sortering *Sterkst nu eerst* (engine cleanup-2.11, migratie 0010).
- Het enige exemplaar van een soort met bruikbaarheid 0, zoals een zwakke Shelmet, krijgt *Beoordelen* in plaats van *Bewaren*. Zo zie je het terug in de Cleanup Manager. Het wordt nooit vanzelf transfer-kandidaat, en de actielijst vraagt nog steeds een bevestiging voor het laatste exemplaar (engine cleanup-2.8).
- De Game Master komt standaard van alexelgt/game_masters in plaats van PokeMiners (ADR-0028, vervangt ADR-0017). De Game Master van PokeMiners is sinds 28 augustus 2026 niet bijgewerkt en kende nieuwe vormen niet, zoals de bril van 2026. Met `OAK_GAMEDATA_POKEMINERS_URL` kies je nog steeds zelf de bron. Zonder `timestamp.txt` komt de datum van de laatste wijziging op GitHub. De pagina Game Data noemt de bron.
- *Controleren op updates* op de pagina Game Data is een POST geworden, omdat OAK het resultaat nu bewaart. De verzoeken naar buiten lopen buiten iedere transactie.
- Engels heet in de taalkeuze gewoon *English*, zonder *(beta)*. Bij een eerste bezoek zonder gekozen taal volgt OAK de taal van de browser.
- De actielijst vraagt een bevestiging voor een Pokémon die volgens het advies bewaard moet worden, en voor het beste exemplaar van een soort als alle exemplaren op de lijst staan. Zonder bevestiging staat hij niet in de zoekteksten.
- Het filter op dubbelen (`dup`) is bij een grote collectie veel sneller. Dezelfde zoekterm twee keer telt als één.
- De actielijst bundelt de zoekteksten voor Pokémon GO tot hoogstens 10 Pokémon per zoektekst, ook van verschillende soorten. OAK rekent iedere bundel na tegen de hele collectie. Zou een bundel ook een Pokémon vinden die niet op de lijst staat, dan krijgt de Pokémon die dat veroorzaakt een andere zoektekst.

### Opgelost

- Als het CSRF-cookie in de browser niet meer bij de sessie paste, werd iedere wijziging geweigerd met *Ongeldige of ontbrekende CSRF-token*, ook uitloggen. Dat gebeurde bijvoorbeeld met een oud cookie `oak_csrf` van voor de `__Host-`-namen, een cookie dat de browser niet bewaarde of een gewijzigde geheime sleutel. De inlogstatus zet het cookie nu bij ieder bezoek goed en ruimt de oude namen op. Weigert de server toch een token, dan haalt de interface één keer het token van de huidige sessie op en probeert het opnieuw.
- Het movesetadvies hield geen rekening met de aanvallen die een Pokémon al kent. Een Garchomp met Earth Power kreeg in de Master League een ander advies, omdat Earth Power een Elite TM vraagt en die volgens de instellingen niet beschikbaar is. Een aanval die de Pokémon al kent, telt nu als beschikbaar, alleen niet na een evolutie. De detailpagina zegt erbij dat hij die aanval al kent. Overschrijft het advies een elite-aanval, een legacy-aanval of Return, dan waarschuwt de detailpagina dat je die met een normale TM niet terugkrijgt (engine cleanup-2.10).
- In de Master League was een Pokémon op level 40 nooit *Direct inzetbaar*, omdat OAK de CP vergeleek met de CP op level 50. Die laatste levels kosten XL Candy. De Team Builder vond daardoor geen direct inzetbaar team en, binnen een normaal budget, ook geen team met beperkte upgrades. Zonder CP-limiet rekent OAK nu vanaf het level waarvoor geen XL Candy nodig is, volgens de Game Master level 40. Beperkte upgrades gaan tot dat level, en de Team Builder toont bij ieder teamlid de CP en het level waar de kosten naartoe gaan. Het beste toekomstige team blijft level 50 als doel houden. Vindt een variant te weinig Pokémon, dan zegt de melding hoeveel er gevonden zijn en hoeveel er nodig zijn (engine cleanup-2.9).
- De hint bij *Minimaal aantal exemplaren per soort* zei dat het beste exemplaar altijd blijft. Bij 0 klopt dat niet: dan kan ook het enige exemplaar transfer-kandidaat worden. De hint en `docs/ANALYSIS_ENGINE.md` zeggen dat nu.
- Een nieuwere Game Master noemt een paar vormen alleen met een nummer, zoals 3362. Daarop liep het bouwen van de Game Data vast, zodat de hele update mislukte. OAK leest zo'n nummer nu als de naam van de vorm.
- In de Pokédex stond een naam met een apostrof, zoals Sirfetch'd, bij een evolutie als `Sirfetch&#39;d`.
- Een paar itemnamen waren fout. `LegendaryRaidTicket` heet nu EX Raid Pass, `OtherEvolutionStoneA` Gimmighoul Coins, `ShadowGem` Purified Gem en `Breakfast` Zygarde Cube, zoals in het spel. De verzonnen naam voor `SoftSfida` is weg, dat item heet nu naar de export.
- Een bevestigde favoriet op de actielijst was met de zoektekst niet te vinden, omdat die altijd `!favorite` bevatte. Een zoektekst laat nu de veiligheidstermen weg die een Pokémon van de bundel zelf zouden verbergen, zoals `!favorite` of `!shadow`.
- Het opruimen van bewaarde exports kon een bestand verwijderen dat een nieuwe poging nog nodig had. De bewaartermijn telt nu vanaf de nieuwste import die het bestand gebruikt.
- Een Pokémon met een vorm die de Game Master als kostuum markeert, zoals een Pikachu met een eventhoed, telt nu als kostuum. Dat gold eerder alleen als PGSharp het kostuumveld vulde, en dat doet PGSharp niet altijd. Zo'n Pokémon krijgt nu de kostuumbescherming, de kostuumpunten in de bewaarscore, het label en de plek in het filter en de telling van kostuums. Migratie 0008 voegt daarvoor een afgeleide kolom toe.

## [2.0.0] - 2026-10-27

De eerste openbare versie van OAK.

### Toegevoegd

- Koppeling met PGSharp *Export Account Data* via een persoonlijke webhook of een upload van `PGSStats.json`, met dezelfde verwerking voor beide. Een upload kan worden geannuleerd en stopt na tien minuten.
- Verliesvrije Pokémon- en tag-ID's als tekst, van database tot frontend.
- Importclassificatie: volledig, gedeeltelijk, ongeldig, verouderd of dubbel. Een import vervangt de inventaris alleen als vaststaat dat de export bij het gekoppelde account hoort en wanneer hij is gemaakt. Alleen een volledige import markeert Pokémon als niet meer in inventaris. Een gedeeltelijke import kun je na controle als volledig bevestigen.
- Synchronisatiehistorie met een gebeurtenis per verschenen, gewijzigde, verdwenen of teruggekeerde Pokémon.
- Een privacyfilter dat locaties, namen van andere spelers en interne spelers-ID's op iedere diepte uit een export verwijdert.
- Game Data van PokeMiners en PvPoke, met versiebeheer, controle vóór activering, terugrollen en installatie zonder internet. Spelregels die daar niet in staan, zoals die voor purify, levert OAK zelf aan met bron (ADR-0022).
- Komende events uit de kalender van LeekDuck.com via ScrapedDuck (ADR-0021). Een transfer-kandidaat uit de evolutielijn van een Pokémon met een Community Day in de komende 14 dagen blijft bewaard tot na het event. Bij dubbele Transfer Candy krijg je een tip om te wachten. Per traineraccount kun je een event negeren of zelf een event toevoegen.
- PvP-analyse voor Great, Ultra en Master League, movesetadvies, een evolutie- en power-upplanner en een Team Builder. De league- en raidtabellen zijn te sorteren.
- Cups zoals de Fantasy Cup, met de regels en ranglijsten van PvPoke (ADR-0027). Per cup zie je welke Pokémon uit je collectie mee mogen, nu of na evolutie, en de Team Builder stelt er teams voor samen. Een Pokémon toont op zijn detailpagina in welke cups hij past.
- Raid-, Rocket- en Max Battle-overzichten en je beste gymverdedigers. De waarde als gymverdediger telt mee in het cleanupadvies, en de beste verdediger per soort blijft bewaard (ADR-0026). Een Pokémon die in een gym staat, stelt OAK niet voor als transfer. In de Cleanup Manager kun je filteren op de beste verdediger per soort en op Pokémon die nu in een gym staan.
- Een Pokédex: zoek iedere Pokémon uit de Game Data op naam of nummer. Je ziet zijn waarden, aanvallen, CP met 15/15/15, plaats in de leagues en als gymverdediger, hoeveel je er hebt en welke Pokémon uit je collectie ernaartoe kunnen evolueren, met candy, item en CP na evolutie.
- Op de detailpagina van een Shadow Pokémon rekenen met de Pokémon zoals hij is of zoals hij na purify wordt.
- Cleanup Manager met harde bescherming, zachte bescherming voor favorieten, vintage-bescherming voor 2016–2019, een bruikbaarheidsscore en een bewaarscore (ADR-0019) en dubbelen. Een actielijst met bevestiging per Pokémon en per beschermingsreden, zoekteksten voor in het spel, een CSV-export en een printbare checklist. XXL en XXS krijgen extra punten in de bewaarscore. In het tabblad Dubbelen zet je de transfer-kandidaten van een soort met één knop op de actielijst.
- React-interface met standaard dark mode en een responsive opmaak. Nederlands is de standaardtaal. De interface is ook in het Engels beschikbaar. Die kies je rechtsboven of op de inlogpagina (ADR-0025). Ook de uitleg en meldingen die de server maakt, zoals de redenen in het cleanupadvies en foutmeldingen, verschijnen in de gekozen taal. De CSV-export, de printbare checklist en een paar itemnamen zijn nog Nederlands.
- Meerdere gebruikers en traineraccounts. De eigenaar maakt gebruikers aan en kan een wachtwoord opnieuw instellen. Argon2id, sessiecookies, CSRF, throttling, gehashte webhook-tokens en een auditlog.
- Docker-image met PUID/PGID, healthcheck en `compose.yaml`, voor Docker Compose 2.24 of nieuwer. De basisimages staan vast op een digest.
- CI met tests, end-to-endtests, een Docker-controle, beveiligingscontroles tegen de draaiende container, een kwetsbaarheidsscan met Grype en `npm audit`. De image wordt alleen gepubliceerd naar `ghcr.io/arjancool/oak-pogo`, voor amd64 en arm64, als alle controles slagen. Dependabot stelt iedere week updates voor.
- Documentatie in `docs/` en deze changelog.

### Beveiliging

Herstel na de audit van 25 oktober 2026:

- Een vangstdatum die bij een latere import verandert, past nu ook het vangstjaar aan. De transferlijst kijkt bovendien naar de actuele vangstdatum, zodat een Pokémon uit 2016–2019 nooit zonder bevestiging op de lijst komt. OAK berekent de afgeleide gegevens van alle Pokémon een keer opnieuw.
- De limiet op inlogpogingen houdt zijn geheugengebruik begrensd. Een geweigerd verzoek legt niets meer vast.
- Het privacyfilter werkt ook voor een bestand dat geen export blijkt te zijn, en bewaart het exporttijdstip alleen als tekst. Eerder opgeslagen exports filtert OAK opnieuw.
- Een webhook stopt zodra de gebruiker wordt uitgeschakeld of de webhook wordt ingetrokken, ook als de upload al bezig was.
- Een analyse mislukt niet meer als tegelijk iets anders wordt opgeslagen.
- Alle Python-pakketten, ook de indirecte, staan met controlesom in `backend/uv.lock`. De releasejob publiceert precies de image die hij per platform heeft getest.
- `tzdata` hoort bij de installatie, zodat OAK ook op Windows de tijdzones kent.
- Een back-up sluit zijn databaseverbindingen.
