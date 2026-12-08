# Store texts for Dirtshot (Google Play + App Store), 7 languages. Run: python3 make_texts.py -> listing.json + checks limits.
import json
FEAT = {
'en-US': dict(
 title="Dirtshot: Drill Dive", short="Dive a rocket drill into the earth, dig tunnels and fly to new planets!",
 sub="Dive, drill and fly to space", promo="Steer a heavy drill from the sky into the ground, chase gems and build a rocket to reach new planets – all the way to the sun.",
 kw="drill,dig,tunnel,mine,digger,miner,dive,rocket,planet,space,physics,arcade,upgrade,gems,offline",
 body="""A heavy drill falls from the sky. Steer it into the ground, tear through soil, clay, rock and magma – then burst out again, fly through the air and dive back in.

HOW TO PLAY
• Hold the right side of the screen to turn one way, the left side to turn the other
• Let go and the drill flies straight
• Keep your speed: pop out of the ground, fly, and dive again
• Hit gas pockets to refuel – but watch out for old bombs and nitro!

DIG DEEPER, FLY FURTHER
• Real cave-ins, boulders, water, lava and caverns
• Meadows, deserts, tundra and volcanoes
• Old mine shafts, fossils and hidden treasures
• Daily run against the ghost of your best run

UPGRADE AND EXPLORE
• Diamond tip, engine, cooling, hull, wings, lamp, boost rocket and more
• 14 drill types – Heavy, Light, Bomber, Magnet, Laser and many others
• Build a rocket part by part and fly to new planets with their own moons
• The final goal: upgrade your drill enough to dig into the core of the sun

Plays offline. No account needed. Free to play with optional reward videos and one optional purchase. Made by the small indie studio Studio.grane."""),
'no-NO': dict(
 title="Dirtshot: Borespill", short="Styr en rakettbor ned i jorda, grav tunneler og fly til nye planeter!",
 sub="Stup, bor og fly ut i rommet", promo="Styr et tungt bor fra himmelen ned i bakken, jakt på edelsteiner og bygg en rakett til nye planeter – helt inn til sola.",
 kw="bor,grave,tunnel,gruve,graver,rakett,planet,rommet,fysikk,arkade,oppgradere,edelstein,offline,spill",
 body="""Et tungt bor faller fra himmelen. Styr det ned i bakken, riv deg gjennom jord, leire, stein og magma – og skyt ut igjen, fly gjennom lufta og stup ned på nytt.

SLIK SPILLER DU
• Hold på høyre side av skjermen for å svinge den ene veien, venstre side for den andre
• Slipp, og boret flyr rett fram
• Hold farten: sprett opp av bakken, fly og stup igjen
• Treff gasslommer for å fylle drivstoff – men pass deg for gamle bomber og nitro!

GRAV DYPERE, FLY LENGRE
• Ekte ras, steinblokker, vann, lava og grotter
• Enger, ørken, tundra og vulkaner
• Gamle gruvesjakter, fossiler og skjulte skatter
• Dagens løp mot spøkelset av ditt beste løp

OPPGRADER OG UTFORSK
• Diamantspiss, motor, kjøling, skrog, vinger, lykt, boostrakett og mer
• 14 bortyper – tung, lett, bombe, magnet, laser og mange flere
• Bygg en rakett del for del og fly til nye planeter med egne måner
• Det store målet: oppgrader boret nok til å bore inn i kjernen av sola

Kan spilles uten nett. Ingen konto trengs. Gratis å spille med valgfrie belønningsvideoer og ett valgfritt kjøp. Laget av det lille indiestudioet Studio.grane."""),
'de-DE': dict(
 title="Dirtshot: Bohr-Abenteuer", short="Steuere einen Raketenbohrer in die Erde, grabe Tunnel, fliege zu Planeten!",
 sub="Tauchen, bohren, ab ins All", promo="Steuere einen schweren Bohrer vom Himmel in den Boden, sammle Edelsteine und baue eine Rakete zu neuen Planeten – bis zur Sonne.",
 kw="bohrer,graben,tunnel,mine,bagger,bergbau,rakete,planet,weltall,physik,arcade,upgrade,juwelen,offline",
 body="""Ein schwerer Bohrer fällt vom Himmel. Steuere ihn in den Boden, reiß dich durch Erde, Lehm, Fels und Magma – dann schieß wieder heraus, flieg durch die Luft und tauch erneut ein.

SO WIRD GESPIELT
• Halte die rechte Bildschirmseite für die eine Richtung, die linke für die andere
• Loslassen: Der Bohrer fliegt geradeaus
• Halte das Tempo: raus aus dem Boden, fliegen, wieder eintauchen
• Gastaschen füllen den Tank – aber Vorsicht vor alten Bomben und Nitro!

TIEFER GRABEN, WEITER FLIEGEN
• Echte Einstürze, Felsbrocken, Wasser, Lava und Höhlen
• Wiesen, Wüsten, Tundra und Vulkane
• Alte Minenschächte, Fossilien und versteckte Schätze
• Tageslauf gegen den Geist deines besten Laufs

AUFRÜSTEN UND ERKUNDEN
• Diamantspitze, Motor, Kühlung, Panzerung, Flügel, Lampe, Boost-Rakete und mehr
• 14 Bohrertypen – schwer, leicht, Bomber, Magnet, Laser und viele weitere
• Baue Stück für Stück eine Rakete und fliege zu neuen Planeten mit eigenen Monden
• Das große Ziel: rüste deinen Bohrer auf, bis er in den Kern der Sonne bohrt

Offline spielbar. Kein Konto nötig. Kostenlos spielbar mit optionalen Belohnungsvideos und einem optionalen Kauf. Vom kleinen Indie-Studio Studio.grane."""),
'fr-FR': dict(
 title="Dirtshot : Foreuse plongeante", short="Plonge une foreuse-fusée sous terre, creuse des tunnels, vise les planètes !",
 sub="Plonge, fore et vole loin", promo="Pilote une lourde foreuse du ciel jusque sous terre, ramasse des gemmes et construis une fusée vers de nouvelles planètes – jusqu'au Soleil.",
 kw="foreuse,creuser,tunnel,mine,mineur,fusée,planète,espace,physique,arcade,améliorer,gemmes,hors ligne",
 body="""Une lourde foreuse tombe du ciel. Dirige-la dans le sol, traverse terre, argile, roche et magma – puis jaillis à nouveau, vole dans les airs et replonge.

COMMENT JOUER
• Maintiens le côté droit de l'écran pour tourner dans un sens, le côté gauche pour l'autre
• Relâche : la foreuse file tout droit
• Garde ta vitesse : sors du sol, vole et replonge
• Les poches de gaz font le plein – mais attention aux vieilles bombes et à la nitro !

CREUSE PLUS PROFOND, VOLE PLUS LOIN
• Vrais éboulements, rochers, eau, lave et cavernes
• Prairies, déserts, toundra et volcans
• Vieux puits de mine, fossiles et trésors cachés
• Course du jour contre le fantôme de ta meilleure course

AMÉLIORE ET EXPLORE
• Pointe diamant, moteur, refroidissement, coque, ailes, lampe, fusée d'appoint et plus
• 14 types de foreuses – lourde, légère, bombardier, aimant, laser et bien d'autres
• Construis une fusée pièce par pièce et vole vers de nouvelles planètes et leurs lunes
• Le but ultime : améliorer ta foreuse jusqu'à creuser le cœur du Soleil

Jouable hors ligne. Aucun compte requis. Gratuit, avec des vidéos bonus facultatives et un achat facultatif. Créé par le petit studio indépendant Studio.grane."""),
'es-ES': dict(
 title="Dirtshot: Taladro en picado", short="¡Lanza un taladro cohete bajo tierra, cava túneles y vuela a otros planetas!",
 sub="Bucea, perfora y vuela lejos", promo="Guía un taladro pesado desde el cielo hasta el subsuelo, consigue gemas y construye un cohete hacia nuevos planetas, hasta el Sol.",
 kw="taladro,cavar,túnel,mina,minero,excavar,cohete,planeta,espacio,física,arcade,mejoras,gemas,offline",
 body="""Un taladro pesado cae del cielo. Guíalo bajo tierra, atraviesa tierra, arcilla, roca y magma, y luego sal disparado, vuela por el aire y vuelve a sumergirte.

CÓMO SE JUEGA
• Mantén pulsado el lado derecho de la pantalla para girar hacia un lado y el izquierdo para el otro
• Suelta y el taladro va recto
• Mantén la velocidad: sal del suelo, vuela y vuelve a bajar
• Las bolsas de gas rellenan el combustible, ¡pero cuidado con las bombas viejas y el nitro!

CAVA MÁS HONDO, VUELA MÁS LEJOS
• Derrumbes reales, rocas, agua, lava y cavernas
• Praderas, desiertos, tundra y volcanes
• Viejos pozos mineros, fósiles y tesoros ocultos
• Carrera diaria contra el fantasma de tu mejor carrera

MEJORA Y EXPLORA
• Punta de diamante, motor, refrigeración, casco, alas, lámpara, cohete turbo y más
• 14 tipos de taladro: pesado, ligero, bombardero, imán, láser y muchos más
• Construye un cohete pieza a pieza y vuela a nuevos planetas con sus propias lunas
• El gran objetivo: mejorar tu taladro hasta perforar el núcleo del Sol

Se juega sin conexión. Sin cuenta. Gratis, con videos de recompensa opcionales y una compra opcional. Hecho por el pequeño estudio indie Studio.grane."""),
'es-419': dict(
 title="Dirtshot: Taladro en picada", short="¡Lanza un taladro cohete bajo tierra, cava túneles y vuela a otros planetas!",
 sub="Clávate, perfora y vuela lejos", promo="Guía un taladro pesado desde el cielo hasta el subsuelo, junta gemas y construye un cohete hacia nuevos planetas, hasta el Sol.",
 kw="taladro,cavar,túnel,mina,minero,excavar,cohete,planeta,espacio,física,arcade,mejoras,gemas,offline",
 body="""Un taladro pesado cae del cielo. Guíalo bajo tierra, atraviesa tierra, arcilla, roca y magma, y luego sal disparado, vuela por el aire y vuelve a clavarte.

CÓMO SE JUEGA
• Mantén presionado el lado derecho de la pantalla para girar hacia un lado y el izquierdo para el otro
• Suelta y el taladro va derecho
• Mantén la velocidad: sal del suelo, vuela y vuelve a bajar
• Las bolsas de gas recargan el combustible, ¡pero cuidado con las bombas viejas y el nitro!

CAVA MÁS PROFUNDO, VUELA MÁS LEJOS
• Derrumbes reales, rocas, agua, lava y cavernas
• Praderas, desiertos, tundra y volcanes
• Viejos pozos mineros, fósiles y tesoros escondidos
• Carrera diaria contra el fantasma de tu mejor carrera

MEJORA Y EXPLORA
• Punta de diamante, motor, enfriamiento, casco, alas, lámpara, cohete turbo y más
• 14 tipos de taladro: pesado, ligero, bombardero, imán, láser y muchos más
• Construye un cohete pieza por pieza y vuela a nuevos planetas con sus propias lunas
• La gran meta: mejorar tu taladro hasta perforar el núcleo del Sol

Se juega sin conexión. Sin cuenta. Gratis, con videos de recompensa opcionales y una compra opcional. Hecho por el pequeño estudio indie Studio.grane."""),
'pt-BR': dict(
 title="Dirtshot: Broca Mergulhadora", short="Mergulhe uma broca-foguete na terra, cave túneis e voe para novos planetas!",
 sub="Mergulhe, perfure, voe longe", promo="Guie uma broca pesada do céu para dentro da terra, colete gemas e construa um foguete rumo a novos planetas – até o Sol.",
 kw="broca,cavar,túnel,mina,mineiro,escavar,foguete,planeta,espaço,física,arcade,melhorias,gemas,offline",
 body="""Uma broca pesada cai do céu. Guie-a para dentro do chão, atravesse terra, argila, rocha e magma – depois saia disparado, voe pelo ar e mergulhe de novo.

COMO JOGAR
• Segure o lado direito da tela para virar para um lado e o esquerdo para o outro
• Solte e a broca segue reto
• Mantenha a velocidade: saia do chão, voe e mergulhe outra vez
• Bolsões de gás reabastecem o combustível – mas cuidado com bombas antigas e nitro!

CAVE MAIS FUNDO, VOE MAIS LONGE
• Desmoronamentos reais, pedregulhos, água, lava e cavernas
• Campos, desertos, tundra e vulcões
• Antigos poços de mina, fósseis e tesouros escondidos
• Corrida diária contra o fantasma da sua melhor corrida

MELHORE E EXPLORE
• Ponta de diamante, motor, resfriamento, casco, asas, lanterna, foguete turbo e mais
• 14 tipos de broca – pesada, leve, bombardeira, ímã, laser e muitas outras
• Construa um foguete peça por peça e voe para novos planetas com suas próprias luas
• O grande objetivo: melhorar sua broca até perfurar o núcleo do Sol

Joga offline. Sem conta. Grátis, com vídeos de recompensa opcionais e uma compra opcional. Feito pelo pequeno estúdio indie Studio.grane."""),
}
LIM = dict(title=30, short=80, sub=30, promo=170, kw=100, body=4000)
out = {}; bad = 0
for loc, t in FEAT.items():
    for k, n in LIM.items():
        if len(t[k]) > n: print(f'TOO LONG {loc} {k}: {len(t[k])}/{n}'); bad += 1
    out[loc] = {
      'googlePlay': {'title': t['title'], 'shortDescription': t['short'], 'fullDescription': t['body']},
      'appStore': {'name': t['title'], 'subtitle': t['sub'], 'promotionalText': t['promo'], 'keywords': t['kw'], 'description': t['body']}}
json.dump(out, open('listing.json', 'w'), ensure_ascii=False, indent=1)
print('ok' if not bad else f'{bad} over limit', {l: (len(t['title']), len(t['short']), len(t['sub']), len(t['promo']), len(t['kw'])) for l, t in FEAT.items()})
