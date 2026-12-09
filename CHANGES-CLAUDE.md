# Endringer fra Claude-chatter (nyeste øverst)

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
