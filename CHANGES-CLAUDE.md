# Endringer fra Claude-chatter (nyeste øverst)

## 2026-12-26 (3) – Realistic: bildene som males inn i bakken ligger i vanlig minne (v333, bare main/beta – ikke live)
Ørjans opptak av v332 har begge stilene på samme telefon: Classic holdt 60 bilder i sekundet (work 5–10 ms, 3 trege bilder), Realistic 27–60 (work 13–23 ms, over 200 trege bilder). Nesten hele forskjellen lå i «terrain».
- **Sannsynlig årsak:** bakkerutene males i vanlig minne, men Realistic malte dem med bilder som kan ligge på grafikkbrikken (gress, snø, fjell, tømmer, stein, hus). Da må bildet hentes tilbake for hvert strøk, 64 per rute bare for gresset. Classic gjør det aldri. Et søk under spilling fant over 10 000 slike strøk på 22 s i Realistic og 0 i Classic.
- Nå ligger disse bildene i vanlig minne fra de lastes (`KITCPU`). Samme søk finner bare noen få engangsbilder.
- **Bekreftet på Ørjans telefon (opptak 26.12. kl. 09.50):** Realistic holder 59–60 bilder i sekundet ved høyeste oppløsning, work 6–11 ms, som Classic. Rundt 20 trege bilder på halvannet minutt, mot over 200 før. Testmaskinen har ikke grafikkort og viser ingen forskjell.

## 2026-12-26 (2) – ny bakke males i jevnt tempo (v332, bare main/beta – ikke live)
Nytt skjermopptak fra Ørjan (v331): bedre enn v330 (arbeid per bilde på det verste 38 ms mot 54), men fortsatt 20–28 bilder i sekundet når mye ny bakke kommer inn i høy fart. Så låste spillet seg i 30-bilders modus i ca. 25 sekunder.
- **Årsak:** nettleseren utsetter malingen av en ny rute til den tegnes første gang. Grensene for nye ruter per bilde så derfor bare omtrent halve kostnaden. Nå males ruta ferdig med en gang, tiden måles, og neste rute venter til den er «betalt» (`TDEBT`, `tilePay`).
- Urørt bakke i ett lag deler ferdige stand-in-bilder (`phOne`), og maling av stand-ins er begrenset til ca. 3 ms per bilde.
- Spillet går ut av 30-bilders modus etter ca. 4 sekunder med ro, før 6.
- **Målt** (testmaskin uten grafikkort, CPU bremset 4×): rask graving i ny bakke, Realistic ca. 50 → 28–39 ms arbeid per bilde, Classic ca. 36 → 30. Krasj ca. 10 % mindre. Ikke målt på telefon.

## 2026-12-26 – mindre hakking ved lydmur og store kratere, begge stiler (v331, bare main/beta – ikke live)
Ørjan sendte skjermopptak med tall fra telefonen (v330, Realistic). Vanlig flyging og graving holdt 50–60 bilder i sekundet. Rundt lydmuren, fart opp mot overflaten og krasj falt det til 15–30, med 30–55 ms arbeid per bilde.
- **Bakke som ikke er ferdig malt:** stand-in-bildet ble malt på nytt og sendt til grafikkbrikken for hver rute i hvert bilde. Nå beholdes det til ruta er ferdig (`PHM`), og i Realistic har det tekstur i stedet for flat farge.
- **Trykkbølgen** kopierte hele skjermen og bøyde lyset to ganger per bølge. Nå bare på telefoner med overskudd (`w.lens`). Ringen vises alltid.
- **Tunnelvegger** skygges først når det er et hull i ruta. Rettet samtidig: lysebrune firkanter i ferske kratere i Realistic.
- Færre nye ruter og lysflekker per bilde når det går tregt. Etter et krasj regnes fysikken i halvparten så mange steg.
- **Målt** (testmaskin uten grafikkort, CPU bremset 4×, tre krasj, 5 s fra hvert): Realistic ca. 240 → 153 ms per bilde, Classic ca. 230 → 120 ms. Ikke målt på telefon.
- Prøvesiden viser også hva som bruker tid i de trege bildene («SLOW»).

## 2026-12-25 (2) – Realistic: mindre hakking, rolige åser, bytte uten omstart (v330, bare main/beta – ikke live)
Ørjan testet v329 på telefon: hakket mye, verden gynget opp og ned, og Look kunne ikke byttes.
- **Hakking:** himmel, sol, måne og stjerner males i ett bilde 2–4 ganger i sekundet i stedet for opptil åtte lag i hvert bilde. Åser og skyer har dagslyset i seg i stedet for tre kopier oppå hverandre. Bildene holdes utpakket (ImageBitmap). Halvparten så mye røyk når det er trangt, og høyst én ny vann- eller gasslomme per bilde.
- **Målt** (testmaskin uten grafikkort, CPU bremset 4×, graving i 14 s, snitt av tre): Classic 52 ms per bilde, Realistic v329 67 ms, v330 58 ms. Det tegnes ca. 4 skjermer per bilde mot 7,6 før (Classic 1,7). Ikke målt på telefon.
- **Gynging:** åsene fulgte det høyeste av sju punkter som flyttet seg med kameraet, og ble rundet av til hele piksler. Nå følger de et jevnt snitt av landet. Bevegelse mot bakken på 8 s jevn flukt: fra 214–290 til 26–56 piksler. Kamera og zoom følger nå tiden og ikke antall bilder (`K60`), i begge stiler. Uendret ved jevne 60 bilder i sekundet.
- **Look** bytter med en gang, uten å laste siden på nytt, også fra pause midt i en runde. Testet med og uten lagring i nettleseren.
- Prøvesiden viser bilder per sekund i en boks øverst til venstre, så tallene kan leses av på telefon.

## 2026-12-25 – Realistisk grafikk som valg (v329, bare main/beta – ikke live)
Ørjan ba om å få hele spillet i realistisk stil (Blender), med valg i Settings.
- **Settings → Look: Classic / Realistic.** Classic er standard og uendret. Ved første bytte trykker spilleren to ganger (viser størrelsen, ca. 13 MB), bildene hentes, og siden lastes på nytt. Bildene lagres i IndexedDB `dirtshot-gfx`, så de hentes bare én gang og virker uten nett etterpå. «Delete my data» sletter dem også.
- Alt er med: 14 driller (med lakk og stiler), bakke, tunneler, huler, krystaller, vann, lava, funn, gems, tårn, 15 bygningstyper, biler, tog, fly, demninger, flamme, røyk, eksplosjoner, vær, himmel med dag og natt, alle seks planeter, måner, komet og rom.
- **Til den felles chatten:** mappa `gfx/*.js` (8 filer) må kopieres til nettsiden sammen med spillet: `studio.grane.app/dirtshot/gfx/` (og `dirtshot/beta/gfx/` for beta). Appene henter bildene derfra. Uten filene står det «No connection – try again» når noen velger Realistic. Ingen ny butikkversjon trengs.
- Koden: blokken «Realistic graphics» i `index.html` (`KIT`), bilder i `gfx/img/<pakke>/`, Blender-skript i `gfx/blender/`. Etter endring av bilder: `python3 gfx/build.py`, så vanlig bygg. Skjermbilder: `node gfx/dev/shot.js <mappe> gfx/dev/all.json`. Prøveside: `python3 gfx/build.py --test ut.html`.
- Testet i nettleser: begge stiler på alle planeter uten sidefeil, nedlasting, uten nett, bytte fram og tilbake, planetbytte. (Tallet som sto her, 10–17 % mer tid per bilde, var feil: prøven gravde nesten ikke. Se v330.) Ikke testet på telefon.

## 2026-12-22 (2) – «Delete my data» i Settings (v328, lagt ut på live 22.12)
Ørjan sa ja til denne 22.12, og til live samme kveld. Spillkoden er commit 35ac860. «Games live» må kjøres av den felles chatten.
- **Settings → Delete my data** (skjult når spillet er på pause i en runde), med bekreftelse. Sletter først på serveren med kitets `Studio.cloud.deleteMyData()`, deretter alt på telefonen (fremgang, innstillinger, gravde verdener), og starter spillet på nytt.
- Feiler serveren, slettes ingenting på telefonen, og spilleren kan prøve igjen. Det regnes også som feil hvis bare statistikken ikke ble slettet.
- Sikkerhetskopi og statistikk er stanset mens slettingen pågår, så ingenting sendes opp igjen.
- Beholdes: kjøp (`own2x`, `kit.iap-*`, `kit.noads`), alderssvar og tekniske nøkler (`DELKEEP`). Spørsmålet om statistikk stilles på nytt.
- `privacy.html`: knappen er beskrevet, dato 22. desember. Tilbakemeldinger sendt med statistikk av er ikke knyttet til koden og må fortsatt slettes på e-post.
- Testet med Playwright mot en etterlignet server: vellykket, uten nett, og feil på statistikken. Ikke testet mot den ekte databasen eller på telefon.

## 2026-12-22 – v327 lagt ut på live, kit 1.4.13, app 1.0.9 (felles chat)
- Ørjan sa ja 22.12. Siden er bygget på nytt med studio-kit 1.4.13. Spillkoden er ikke endret.
- Nytt i kitet: `Studio.haptic('light'|'medium'|'heavy'|'success'|'warning'|'error')` og `Studio.canHaptic()`. Virker på iPhone fra app 1.0.9, gjør ingenting ellers.
- `dirtshot_gems2x` var aldri sendt til Apple. Sendes med iPhone-versjon 1.0.9.
- Supabase: høyst 300 hendelser per spiller per time (resten forkastes stille), testtelefoner er filtrert bort i `studio_daily` og `studio_player_days`.
- Testet i nettleser: starter og kan spilles uten feil.

## 2026-12-21 (2) – lettere start for nye spillere (v327, bare main/beta – ikke live)
Ørjan ba om dette etter en gjennomgang. Bakgrunn: 32 av 50 spillere med statistikk stoppet etter høyst 3 runder, og 281 av 285 runder endte med «Hull destroyed».
- **Opplæringen:** ingen skade så lenge den varer (`hurt()` gjør ingenting når `tut`), høyst 300 gems i den. Den henger ikke lenger på steg 1 når drillen går i bakken. Uten styring snur drillen selv opp. Den kommer tilbake (høyst 3 ganger) til spilleren har styrt selv, fra alle startknapper.
- **Driller:** 10 i en ny verden (før 3), +7 én gang i eksisterende verdener. Pris 200 × 1,12 per kjøp, høyst 1 500 (før 1 500 × 1,15). Tom for driller: én gratis med en gang, deretter én hvert 10. minutt (`SV.fdr`). «Watch ad · +3 drills» er som før.
- **Første runde:** banken fylles til 250 gems hvis ingen oppgradering er kjøpt (`SV.frb`, én gang).
- **Dødsårsak:** all skade går gjennom `hurt(kind, d)`. Sluttskjermen viser f.eks. «Overheated», «Crooked hit», «Crash landing» med et tips. Statistikken `run` har nye felt `by` (årsak) og `tutr` (opplæringsrunde). `why` er uendret.
- **Utseende:** mindre mørke i dypet (0,8 → 0,62), tydeligere opplæringstekst (vises ikke på tårnet), rekordlinjen vises bare før start, større dybde/fart, kortere tekst på Rocket.
- **Ytelse:** oppløsningsnivået huskes mellom starter (`SV.rl`), og senkes to trinn om gangen når det er svært tregt (over 30 ms per bilde).
- Testet med Playwright: passiv ny spiller, overoppheting, krasj, eldre lagring, tom for driller, pause, sprengninger. Ikke testet på telefon.

## 2026-12-21 – «Watch ad · +3 drills» viser nå en ekte video (felles chat)
- Før ga knappen på Drills-skjermen 3 bor uten å vise noen reklame, og den var alltid synlig.
- Nå: knappen vises bare når en video kan vises (`kitAds()`), +3 bor bare for en ferdig sett video (`Studio.ads.rewarded()`), kort «Thanks for watching!» / «No drills this time», hendelse `ad` med `what: 'drills'`.
- Testet i nettleser med etterlignet reklame: skjult uten reklame, 3→6 bor etter ferdig video, ingen endring når videoen ikke fullføres, ingen feil.

## 2026-12-14 (2) – kjøpet tilbys på et godt øyeblikk (studio-kit 1.4.12, felles chat)
- Ørjan: kjøpet («dobbel for alltid») lå bare i innstillingene. Nå tilbys det rolig i `Studio.goodMoment` via `hooks.offer`: et kort nederst med tittel, tekst, pris og «No thanks».
- Kitets regler:
  - spilleren er hektet: 20 min spilt totalt og 2. økt eller senere
  - ikke de første 2 min av en økt
  - aldri etter tap og aldri mens man spiller
  - høyst én gang per døgn og 5 ganger totalt
  - bare når butikken har en pris
  - vises i stedet for en mellomreklame i det øyeblikket
- Eier man kjøpet allerede, vises ingenting. Hendelsen `offer` logges i statistikken.
- Røyktestet i alle fire spill, og tilbudet ble vist med riktig tekst og pris. Det kommer ikke etter tap og ikke to ganger samme dag.

## 2026-12-14 – studio-kit 1.4.11 (felles chat)
Rettinger fra Crusher-chattens QA-liste:
- **Tilbakeknappen:** `Studio.kitBack()` lukker kitets egne vinduer (feedback, «your stats», gjenopprettingskode og oppdateringsstriper). Statistikkspørsmålet blir stående til spilleren har svart.
- **Skylagring:** `kit.noads` står i `KIT_KEYS`, så en gjenopprettingskode kopierer aldri «ingen reklame» videre.
- **Uten nett ved oppstart:** reklame og butikk starter også fra bryteren som er lagret på telefonen.
- **Belønningsvideo:** lastingen gir opp etter 15 s, med melding, og visningen etter 120 s.
- **Gjenopprett kjøp:** `iap.restore()` gir `{ok, found}` og sier «No purchases to restore» når det ikke er noe å hente.
- **Kjøpssperren** på 10 s gjelder bare etter et ekte kjøp, ikke etter et avbrutt kjøp.
- **Kitets egen toast** ligger øverst, ikke over spillknappene.
- Merk: Dirtshot har ingen egen håndtering av tilbakeknappen, og kitets app-modul er ikke med i `modules`. `kitBack` brukes derfor ikke av tilbakeknappen ennå.
- Bygget på nytt og røyktestet: kit 1.4.11, ingen feil i konsollen, og feedback-vinduet lukkes med `kitBack`.

## 2026-12-12 – ingen lyd når appen er lagt bort (main + live)
- Samme feil som Ørjan fant i Crusher: lyden gikk videre når appen ble lagt bort. AudioContext settes nå på pause ved `visibilitychange` (skjult) og `pagehide`, og vekkes igjen når siden er synlig. I `audio()` vekkes lyden ikke lenger mens siden er skjult. Spillversjon v326.
- Testet i Playwright: running → suspended når skjult → running når synlig, ingen feil.

## 2026-12-11 – Daily fjernet (v325, main + live)
- Ørjan: «Ta bort daily». Knappen «Daily run» er skjult i menyen, merket «Regular – Play 7 daily challenges» er tatt ut av Badges (merker lagres per nøkkel, så ingenting annet flytter seg), og linjen om Daily er fjernet fra How to play. Daily-koden ligger igjen, men ingenting starter den.
- Testet med Playwright (390×844): meny uten Daily, How to play og Progress uten «daily», ingen feil.

## 2026-12-11 – første DRILL! starter opplæringsrunden (v324, main + live)
- Ny spiller (ikke guide, ikke tut, best 0): DRILL! starter nå opplæringsrunden (TUTREQ) med en gang. Før kom to sider «How to play»-tekst først, og den trinnvise opplæringen kjørte bare hvis man valgte «Play the tutorial run». How to play ligger fortsatt i menyen.
- Hvorfor: statistikken (fra 1.12) har 35 spillere som aldri fullførte en runde mot 33 som gjorde det.
- Testet med Playwright (390×844): DRILL! → tårnet med «HOLD ANYWHERE TO CHARGE», «TUTORIAL 1/4 – Point the LEFT joystick…» vises, styring virker, ingen feil. Bygget med komprimert kit.

## 2026-12-09 – riktig statistikk (v323)
- Dirtshot bruker nå kitets statistikkmodul som Molten/Quack/Crusher: `"stats": "feedback-only"` er fjernet fra `studio.config.json` (`"statsAsk": true` beholdt). Kitet sender `start`, `beat` hvert 60. s og `hide` med `play` (synlige sekunder i økta, menyer med, står stille når appen er skjult) og `game` (sekunder i en runde), samme player/session/device/ver som de andre spillene, og host/device `app-ios`/`app-android` i appene.
- `Studio.hooks.statsInfo` gir gv (spillversjon), best, deep, bank, planet, pmax, tut, runs, where og fps.
- Egne rader (run, progress, upgrade, tutorial, milestone, error, ad) går via `Studio.stats.event` (samme spiller og økt). Egen sending, egen beat/start, egne flush- og feillyttere er fjernet (ingen dobbeltsending). `ad`-raden ble aldri sendt før (`AN.ev` fantes ikke) – nå gjør den det.
- `run` sendes nå også ved Quit og Restart (før bare når boret døde).
- Gammel spillerkode `dirtshot.pid` kan ikke bli kitets kode i samme økt (kitet leser sin før spillet kjører), så en rad `pid-merge` {old} kobler den gamle koden til den nye én gang (bare etter Ja), og så slettes `dirtshot.pid`.
- `app/build.mjs`: app-patchene for statistikk er fjernet (kitet kjenner appen selv).
- Testet med Playwright (iPhone 14, page.clock): ingenting før samtykke; etter Ja: stats-on, start, pid-merge, beat play=60, run+progress med samme spiller/økt, hide; skjult tid telles ikke. Ja-knappen gir én start; falsk Capacitor gir `app-ios`.

## 2026-12-09 – reklamesjekk (v322, studio-kit 1.4.7)
- studio-kit 1.4.7 installert (`Studio.ads.busy`, live-oppdatering laster aldri på nytt bak en reklame).
- Video etter en runde (+◆): belønningen gis bare én gang og bare når videoen ble sett ferdig, med beløpet knappen lovet. Etter videoen kommer et tydelig kort («Thanks for watching! + ◆ X, added to your bank – now ◆ Y»). Før var det bare en liten linje i sluttkortet.
- Video som ikke blir sett ferdig: et kort sier at ingenting ble lagt til, og knappen kommer tilbake.
- Fullskjermsreklame (`Studio.goodMoment`) etter rekord/oppdrag hoppes over når en video nettopp har vist (`adBusy`/`Studio.ads.busy`). Før kunne den komme rett etter belønningsvideoen.
- Sjekket i koden: videoen vises bare på sluttskjermen (`run` er false). `visibilitychange` → `pause()` gjør derfor ingenting under videoen, og Dirtshot betaler ikke for tid borte.
- Testet med Playwright (iPhone 14, falsk video som skjuler siden i 70 s): fullført og avbrutt video, ingen dobbel belønning, ingen pausemeny, ny runde starter. Dirtshot har ingen egne testskript.

## 2026-12-09 – Dirtshot-chatten (spillfeil og ytelse, v307–v320)
Alt dette er allerede i `main` og `live` (v321 bygget av den felles chatten).
- v320: Pariserhjul og vindmøller fryses i vinkelen fra første treff, og vinkelen lagres (`t` i `WSG.bld`). Før falt gondoler ned igjen hver runde.
- v319: Trykkbølge-bufferen beholdes mellom smell. Fasecanvas for planeter settes én gang. Fjernvisningen bruker tallversjoner og bufrede lister over gravde bånd. `LODC` er LRU, med lavere tak ved `deviceMemory` ≤ 4.
- v318: Glød på laser/rail/komet/neon tegnes uten `shadowBlur` (`fakeGlow`). Skadde bygninger er ett bilde som tegnes på nytt bare når en blokk forsvinner.
- v317: Borspissen bufres (32 bilder per omdreining per utseende og zoomtrinn). Eksos og kondensstripe tegnes som få stier. Lavaglød, kjernepartikler og combo-kanter bruker ferdige sprites/gradienter.
- v316: Boks-test før ellipsesjekk i `mat()`. Lister over innsjøer bufres. Flybanen regnes hvert 3. bilde og landingsvarselet hvert 2. bilde. `DTY()` bufres. Færre nye arrays per steg.
- v315: Steinblokker utenfor skjermen tegnes ikke. `ch.polys` har tak på 400. Kropper i ro sjekkes én gang per bilde. Partikler og ringer ryddes uten nye arrays. `h1` regnes direkte (`H1C` er fjernet). Lydverdier sendes bare ved endring (`stt`). Partikkelsjanser per steg skaleres med steglengden (`PSC`).
- v314: Krater-flomfyllingen allokerer ikke (`cellQ`, `flPush1`). Det gir færre GC-hakk etter kratre.
- v313: Verden tegnes med 15 fps bak menyer og 4 fps på pause. HUD skrives bare ved endring. Oppløsningsregulatoren hopper over trinn uten effekt. `arc`/`ellipse` er patchet uten rest-arrays. Lava- og solvarme bruker ekte `dt` (`riverTick`/`sunTick` får `dt*2`, samme tempo som før på telefoner med 120 steg i sekundet).
- v312: Bil/tog som mister bakken faller hel ned og knuses der den lander (ikke «konfetti» fra den gamle bakkelinja).
- v311: Grunnmur-segmenter over tomrom fjernes stille når grunnmuren lages. Biler settes ikke ned over gamle hull.
- v310: Bare en 520 bred stripe under tårnet nullstilles hver runde (`padKeep`). Resten av utskytningsområdet beholder hullene sine.
- v309: Krater åpent mot himmelen teller som overflate for levering av last. Mindre arbeid for utgravd bakke (`bandHoles`, tak på antall gravde fliser per bilde, utkasting etter type, bakvegg i færre striper).
- v307: Gems har ekte størrelse ved utzoom og forsvinner langt ute.

Ikke gjort fra ytelsesgjennomgangen: himmelpasser i lav oppløsning, punkt 14 (`afterBlast`/`bldCells`).
