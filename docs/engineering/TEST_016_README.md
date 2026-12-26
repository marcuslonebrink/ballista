# TONITRUS AUDIO — BALLISTA Engineering 016
## Monterings-, kalibrerings- och funktionstestplan · 2026-12-21

**HOLD — plan färdig i utkast, alla fysiska prov EJ UTFÖRDA.** Ingen kontakt med fabrik, ingen offert, ingen beställning. Ingen kretsändring. Paketet är ett tillägg till 014A och 015C, inte nya produktionsfiler.

### Resultat
- Ny KiCad-XML-export direkt från aktuella 014A-schemat är identisk med tidigare verifiering gällande komponentvärden, footprints och pinnät. 687 logiska anslutningar matchade båda aktuella PCB (inklusive två avsiktligt NC J4/J5 TN). 241 elektriska/testreferenser, varav 229 monterade elektroniska och 12 testpads. Alla 14 trimmare verifierade individuellt mot schema och PCB.
- Diagrammen visar bakifrån, toppen upp, samma orientering som J6-renderingen. TP-centra från faktisk PCB; trimmerskruvcentrum är uppskattat (013), inte uppmätt. Alla koordinater är från huvudkortets bakre vänster/överkanter, i mm. Extra probpunkter listade utifrån faktiska pinnät. Anslut mätjord endast till riktig GND, aldrig till distanserna i monteringshålen (hålen är opläterade och elektriskt isolerade).
- Monteringsordning innefattar godkända exakta MPN, 14 DIP-socklar, korrekt riktning, provpassning av två kort och front, fyra 12 mm distanser, kabelverifiering, mekanisk test. Panel 015C svart FR4/2 mm och vitt tryck är fortfarande kandidat; verifiera material, tjocklek, gängingrepp/axlar/knappar/artwork före tillverkning. Inget i 016 bekräftar faktisk fysisk passform.
- Stegvis strömtest: tomma socklar -> opampar -> klockor -> BBD, strömbegränsad symmetrisk bänkmatning, rätt polaritet och verifiering av +5 V under avsedd last. Mät strömmar/temperaturer, kontrollera först VGG, BBD-bias och tvåfasig klocka. Innan kalibrering verifiera alla 4 fördröjningslinjer. Stoppa vid fel.
- BBD-balans: fyra 20k-trimmare. Klocka: tre offset/gain-par, fjärde är fast referens. Feedback: fyra 2M-trimmare, iterativ kalibrering med kort testburst och verifierad avklingning utan ihållande oavsiktlig självoscillation. Anpassning av originalets pp. 49–51. Ingen ny ljudfunktion, inga trimvärden från proxy som hårt fabrikskrav.
- Funktionsprova externa reglage (6), CV-ingångar (2), audioingång och två utgångar (3), både torr/våt/mix, signalens avklingning, klockbrus, varmkontroll, leverera uppmätta railströmmar och mätlogg. Kontrollera faktiskt ljud och nivå, inte bara DRC.

### Klock- och feedbackrisk
V3208D anger 10–100 kHz enligt Coolaudio. Tidigare 006-proxy gav vid minimum Room Size utan CV ungefär 4.38 kHz på kanal 4, under databladets område. Detta är inte ett uppmätt fel. 016 instruerar teknikern att kartlägga gräns och stoppa vid överskridande, sätta HOLD och inte ändra krets eller medvetet underklocka utan separat beslut. Då målet är oförändrad ljudkaraktär är detta inte en order om att bygga in en begränsning. Kalibrera samma två fysiska punkter som Klein, med faktiskt frekvensvärde för kanal 4, inte det historiska exemplet 24.7 kHz som absolut krav.
Tidigare BC548C-modeller gav olika användbara gain och DC-offset. Lång reverbsvans nära självoscillation går inte att garantera förrän verklig mätning. 016A ska bedöma sannolikt beteende med verkliga netlistan och dokumenterade modellgränser innan offert. 
SCREEN-gränser (2% ratiofel på ankarpunkter, strömbegränsad fixtur 150/100mA, steady 130/80mA granskningströskel, 70°C konservativ termisk stoppgräns, torr gain 0.9–1.1 och output DC 100mV) är föreslagna initiala teknikerkriterier. De är inte tillverkargarantier eller färdiga produktspecifikationer. För +5V under specificerade last/Vin-villkor gäller ST L7805A:s 4.8–5.2V. Avstäm mot 016A och actual first article, ingen garanti om exakt ljud eller leverantör.

### Filer
- factory/FACTORY_TEST_PLAN_EN.md: detaljerad instruktion för offert och kommande tekniker.
- factory/channel_1–4_locator.svg/.png + power_locator.svg/.png: kartor över huvudkortet, framtagna från faktisk 014A geometri och tidigare kroppsenvelopper.
- factory/trim_register.csv, testpoint_register.csv, additional_probe_register.csv: pinnät, refdes och positioner. 
- factory/*record*.csv: tomma mätprotokoll. Varje test står NOT_RUN.
- factory/clock_targets.py: räknar mål från faktisk uppmätt TP42; ingen simulering.
- evidence/current_014A.net.xml, audit_016.json, CHECKED_DESIGN_SHA256.txt: färsk digital invariantkontroll, reproducerbar (tools/build_test_maps.py, system Python pcbnew). Ingen PCB eller schematic tillagd eller modifierad.
- PREORDER_SIMULATION_GATE.md: nästa steg, oförändrad obligatorisk plan.

### Nästa gate
016A: kör integrerad signalvägs- och reverbsimulering, exakt nät, alla fyra kanaler och tvåfasig klocka i dokumenterad approximation vid behov; ljudexempel, avklingningskurva, våt/mix/torr, CV och riskredovisning. Om iakttagelser visar fel: pausa, inte kreativa korrigeringar. Uppdatera 016:s provisoriska kriterier innan 017 offertpaket. Ingen beställning före separat beslut (018).
