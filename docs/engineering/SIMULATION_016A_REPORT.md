# TONITRUS AUDIO — BALLISTA | Engineering 016A
2026-12-21 · Obligatorisk simulering före offert och beställning

## Beslut
**Funktion: villkorat godkänd. Tillverkningsbeslut: HOLD.** 014A kan i de dokumenterade modellerna föra ljud genom fyra BBD-linjer, ge en avklingande våt signal och blanda den med direktljudet. Fyrvägsmatrisen ger tätare tidiga reflexer i jämförelsen men inte automatiskt längre reverb. Några trovärdiga parameterfall närmar sig eller överskrider självsvängningsgränsen. Klockstyrningens nedersta del hamnar i DC-proxyn under det frekvensområde BBD-tillverkaren specificerar. Dessutom kan hög INPUT GAIN överskrida typisk BBD-signalamplitud. **Ingen krets, BOM, PCB eller faceplate har ändrats. Ingen beställning, uppladdning för offert eller kontakt med externa personer har gjorts.** Det tidigare 014A-kretsunderlagets SHA-256 är verifierade mot 016.

## 1. Vad testades?
- Ny export från KiCad 10 av det faktiska 014A-schemat; samma 241 komponenter, 687 pinanslutningar, 158 nät som 016:s sparade netlist. Instickskontakterna mellan huvud- och panelkort har kopplats ihop enligt schemats pinpar (J7–J8 och J9–J10). 16 motstånd i återkopplingen har respektive värde 143 kΩ.
- ngspice: DC-arbetspunkt över ROOM/CV, fyra matningsspännings-/lastfall, 19 analoginställningar med fem separata AC-injektioner (extern signal och vart och ett av de fyra BBD-utgångsparen), tre fulla transientfall på 450 ms (analoga halvledarmodeller + kontinuerliga BBD-fördröjningar) och sex stora signaltester.
- Samplad BBD-modell: komplexa AC-överföringar från ovanstående ngspice kördes som kausala FIR-kärnor vid 96 kHz; fyra linjer samplas och hålls separat, med återkopplingen sluten i modellen. 17 separata pulsförsök, dessutom tonburst, brusburst och en syntetisk musikfras. Samma insignal i de jämförda fallen.
- Det faktiska WET-jacket hämtar signal från **BBD 4:s restaureringsförstärkare**, inte från ett extra summasteg. Alla fyra deltar via matrisen. Ingen artificiell diffusion, extra allpass, stereo eller digital reverbalgoritm lades till.
- I den isolerade diagnostiken (ej designändring) dämpades matrisens signaler till noll, samtidigt som resistorernas last/virtuella jord bibehölls. Vid den första provkörningen utan motstånden konvergerade den förenklade opamp-/regulatormodellen till en ofysikalisk matningspunkt; det resultatet kasserades. Den korrigerade diagnostiken bekräftar 5 V och normal analog arbetspunkt.

## 2. Modellerna och deras gränser
Tillverkardata:
- Coolaudio V3208D: [datablad](https://www.coolaudio.com/docs/COOLAUDIO_V3208_DATASHEETS.pdf). 2048 steg, 4–10 V matning, 10–100 kHz CP-klocka, 10,24–102,4 ms delay, typiskt 0 dB med ±4 dB intervall enligt 40 kHz/1 kHz-testet; typisk 0,36 Vrms insignal vid THD 2,5 %. Vid 40 kHz klocka är specificerad bandbredd minst 10 kHz vid högst 3 dB dämpning.
- Coolaudio V3102: [datablad](https://www.coolaudio.com/docs/COOLAUDIO_V3102_DATASHEET.pdf). Tvåfasklocka, VGG och CP1/CP2, användning med BBD upp till 4096 steg.
- TI [TL072](https://www.ti.com/product/TL072), [TL074](https://www.ti.com/product/TL074). 3 MHz typisk GBW, 1,4 mA typisk viloström per kanal. Proxy: 100 000 öppen DC-förstärkning, enkelpolig 3 MHz GBW och mjuk begränsning med 1,5 V rälsmarginal; ej verifierad exakt TI makromodell.
- Ingen verifierad SPICE-modell för Coolaudios båda chip hittades i tillgängliga tillverkardokument. VGG = 14/15 VDD såsom V3208-databladets villkor. BBD:s DC-utgång 2,5 V och 1 kΩ utgångsimpedans antas, inte bekräftade. V3102:s DC-noder och last är ersättningar, inte oscillatorns verkliga vågformer. L7805 får idealiserad 5 V, 2,5 V antagen dropoutmarginal, 4,4 mA antagen viloström, ej startförlopp eller temperaturmodell. Dioder/BJT är generiska och två arkivmodeller (BC548C, BC547C) är endast känslighetsfall för den valda transistortypens osäkra omvända förstärkning, inte modeller verifierade för vald tillverkares lot. Den transistorfunktionen är central i Kleins VCA.
- BBD-approximation använder delay = 1024/fCP, balans mellan de två utgångarna, två närliggande samplingstidpunkter samt antagen intern lågpasspol 0,30 fCP (känslighet 0,23–0,45 fCP). En vanlig samplings-/hållmodell, inte exakt modell av verklig BBD:s brus, läckage, klockgenomslag, distortion, clockfas, jitter, temperatur, biasoptimum eller parasiter. ±4 dB fall är en medvetet konservativ gemensam känslighetsvariation, inte sannolikhetsbedömning. Verklig klockfrekvens simuleras inte direkt — se avsnitt 4.
- Analog växelspänning i den samplade modellen är småsignallinjär kring SPICE-arbetspunkten. FIR-fel (<0,02 % relativ band-RMS för väsentliga överföringar i 20 Hz–10 kHz) och 3,73 % bilinjär frekvenswarp vid 10 kHz dokumenteras i FIR_validation.csv. Blockkonvolutionen jämförs med full konvolution (fel nära flyttalsprecision). Transienttesterna har mjuk analog mättnad i separat modell, men **inte** verklig BBD-mättnad. Runaway-fall avbryts när den linjära modellens BBD-insignal överskrider 2 Vpeak; det är en numerisk stoppgräns, ingen fysisk gräns. Ingen ljudfil för dessa fall.
- Ingen fysisk prototyp, verklig audio från BALLISTA eller fysisk mätning. Alla WAV är syntetiska modellresultat, inte fabriksgarantier.

## 3. Analoga resultat
| Storhet | Modellsvar |
|---|---:|
| Reglerad BBD-matning (normalt och fyra rail/load-fall) | 5,0 V |
| Normal intern analog matning | +11,20 / −11,40 V |
| DC BBD-ingång, normalt | 2,425 V |
| Antagen typisk ström från ±12V-källorna | +52,9 / −34,9 mA (magnituder) |
| Antagen tung last +/−12,6 V | +107 / −57 mA (magnituder) |
| AUDIO IN → DRY vid 1 kHz | ≈1,00 V/V |
| AUDIO IN → varje BBD-ingång, GAIN/TONE mitt, 1 kHz | 0,0238 V/V |
| BBD 4:s två utgångars gemensamma AC-injektion → WET, 1 kHz | 9,64 V/V |
| MIX mitt: dry→MIX / injektion BBD 4→MIX | 0,495 / 4,82 V/V |
| MIX i dry-ändläget | 0,990 V/V dry, försumbar våt signal |
| MIX i wet-ändläget | försumbar dry, 9,64 V/V BBD-injektion |
| TONE CCW, 100 Hz / 5 kHz; CW, samma | 0,04095/0,00780; 0,00635/0,04910 V/V |

Det finns en verklig nivå-/tonbalansfunktion före BBD-linjerna. Matrisen är separat från TONE. GAIN avstänger insignalen till BBD nära minläge men direktljudet kvarstår. 10 Vpp sinus (1 kHz, TONE CW) ger med GAIN mitt 0,1275 Vrms AC på BBD-ingången; GAIN max ger 0,510 Vrms, över databladets typiska 0,36 Vrms vid 2,5 % THD. Max GAIN är alltså inte garanterat rent vid 10 Vpp Eurorack-signal, och intern feedback tillkommer. Detta kan vara en användbar överstyrning men är en begränsning, inte en verifierad klangegenskap. 20 Vpp stressprov visar analog klippning i proxyn.

Återkopplingsmatrisens tecken vid summeringsmotstånden, från VCA AC-signalerna, innan respektive inverterande ingångssummerare:

    + + + +
    + − − +
    + − + −
    + + − −

R601–R616 = 143 kΩ, summastegets återkopplingsresistor R103/R203/R303/R403 = 10 kΩ. Analys från de faktiska komplexa AC-överföringarna (inklusive återställning, VCA, inverterare, summation) finns i feedback_1k.csv och AC_summary.csv. Analoga matrissingularvärden (maximal 2-norm, före BBD-fördröjning/insättningsförstärkning): max DECAY i måttlig VCA-modell 0,647 vid 1 kHz; stark trimmad 0,834; stark otrimmad 1,278; måttlig +5 V DECAY CV 0,998. Ett singularvärde i sig är inte ett exakt bevis för stabilitet i denna samplade krets. Arkiv-BC548C-fallet hade ca −5,99 V DC på VCA-råutgång (begränsad marginal); ytterligare anledning att kontrollera verklig VCA-bias/gain.

Direkt ngspice transient: 0,5 V rektangulär puls med 100 µs platå och 10 µs flanker, WET startade ca 41,463 ms efter insignal i alla tre fallen. WET-peak ca 0,112 V, DRY-peak 0,500 V. Vid 400–450 ms återstod max 0,152 mV (måttlig VCA) respektive 1,668 mV (stark trimmad VCA), jämfört med ca 26 nV utan feedback. Testet stöder genomgående signalväg och faktisk återkoppling, inte full långtidstest. Den separata samplade modellen har en rundad, energimässigt mindre 0,5 V puls och annan approximation: dess amplitud ska inte jämföras rakt av med ovanstående rektangelpuls.

## 4. Klockor och reglage
Befintliga tre par klocktrimrar optimerades **numeriskt**, inte löddes om, för att nå 016:s målförhållanden vid två ROOM-punkter. Frekvensproportionen approximeras från emitterström (egen SPICE-arbetspunkt) / timingkapacitans; förankrad i tidigare målet 24,7 kHz för referenskanal 4 vid ROOM CW (det värdet har alltså inte förutsagts oberoende). Fitted trim values sparas, inte godkända fabriksinställningar. Vid 0 V ROOM CV:
| ROOM elektriskt läge | f1/f2/f3/f4 (kHz) | Delay 1/2/3/4 (ms) |
|---|---|---|
| 100 %, kort | 39,97 / 34,13 / 26,77 / 24,70 | 25,62 / 30,00 / 38,25 / 41,46 |
| 40 %, lång | 19,29 / 16,48 / 12,92 / 11,92 | 53,08 / 62,15 / 79,24 / 85,88 |
| 20 % | 13,89 / 11,86 / 9,23 / 8,35 | sista två utanför spec |
| 0 % | 8,82 / 7,52 / 5,77 / 4,99 | alla fyra utanför spec |

Klockkvoter vid 0 % avviker upp till ca 9,25 %; CV och toleranser varierar detta. 40 % är en elektrisk pottfraktion, inte uppmätt klockposition på frontpanelen. Klockans absoluta värden och de lägsta frekvenserna kräver verklig V3102-mätning. Under 10 kHz är inte garanterat att kretsen slutar fungera, men det går utanför tillverkarens validerade område. Vi får inte marknadsföra full ratt-/CV-svep som bekräftad funktion. ROOM SIZE måste verifieras vid de faktiska oscillatorerna med CP1/CP2 som tidigare fabriksinstruktioner anger.

## 5. Reverb i samplad modell
Puls (100 µs rundad, 0,5 Vpeak), WET RMS i 20 ms fönster, tid från starkaste post-input-fönstret tills **alla återstående fönster** ligger under tröskeln. Dessa tider är inte standardiserade RT60-uppmätningar; kommer från den definierade impuls- och modellmetoden.

| Modellfall | −20 dB | −40 dB | −60 dB |
|---|---:|---:|---:|
| Matris öppen (diagnos) | 0,02 s | 0,02 s | 0,10 s |
| Måttlig VCA, DECAY min | 0,10 | 0,18 | 0,28 |
| Måttlig VCA, DECAY mitt | 0,10 | 0,24 | 0,34 |
| Måttlig VCA, DECAY max | 0,14 | 0,30 | 0,48 |
| Stark VCA, trimmad, DECAY max, kort ROOM | 0,28 | 0,66 | 1,12 |
| Samma, lång ROOM | 0,40 | 1,22 | 2,06 |
| 2 BBD, matchad arkitekturjämförelse, kort ROOM | 0,28 | 0,72 | 1,18 |

Vid kort ROOM detekteras första WET ca 41,49 ms; vid lång ca 85,95 ms. Brusburst: −40 dB efter ca 0,68 respektive 1,28 s. Musikfras: −40 dB efter ca 0,84 respektive 1,72 s med stark trimmad VCA; jämfört 0,34 s i måttlig VCA max. WET musikpeak 0,112/0,117 V, DRY 0,500 V; mycket dry i faktisk MIX mitt. Nivåmatchade WET-exempel behövs för att bedöma karaktären snarare än nivåskillnader.

**Riskfall:** måttlig VCA med +5 V DECAY CV ligger vid −13,2 dB efter 2,5 s, når aldrig −20 dB i testet. Arkiv-BC547C-fallet ligger vid −10,5 dB. Stark VCA otrimmad samt stark trimmad +4 dB insättningsförstärkning växer tills linjär modell måste avbrytas kring 1,11 resp. 1,00 s. Det är en signal att verifiera/trimma snarare än att förutsäga en fysisk svängningsamplitud. −4 dB ger i stället korta avklingningar. Inga nya kretsvärden föreslagna.

## 6. Två eller fyra BBD?
Den tvålinjiga jämförelsen är inte en exakt ny simulering av Kleins original: två aktiva linjer (1 och 4), kvarvarande matrisgrenar omskalade med 143/100 för ungefär samma matrisnorm, bibehållen fyrvägslast i analog VCA-överföringen. Det är en isolerad arkitekturjämförelse; inte en alternativ PCB eller ett påstående om Kleins reverb.

Fyra BBD har fyra möjliga vägar fram till sista linjen efter första återkopplingspassagen, två BBD har två. Efter andra är antalet ordnade vägar 16 respektive 4. Därefter 64 respektive 8. Men lika/förväxlade totalfördröjningar och motsatta tecken kan få dem att sammanfalla eller ta ut varandra; inte ett mått på antalet hörbara ekon.
I det beräknade impulssvaret räknades 1 ms fönster vars RMS översteg −40 dB relativt respektive starkaste fönster. Från 100–300 ms: 177 av 200 fönster för fyra, 80 för två (ca 2,21×). Från 100–500 ms: 278 respektive 147 (ca 1,89×). Måttet säger **tidsmässig fyllighet i denna approximation** — inte exakt ekoantal och inte bevis för bättre subjektiv klang. Trots fler signifikanta tidsintervall är avklingningstiden liknande, och tvålinjefallet är faktiskt något långsammare att nå −40 dB i pulstestet. Kamfilter finns fortfarande; ingen verifierad slutsats om metallisk klang i hårdvara.

## 7. Lyssningsguide
audio/ innehåller PCM16 48 kHz mono. Ursprunglig syntetisk musikfras är samma för alla fall.
- 01_DRY_input_music.wav: först originalet.
- 02...05_*_MIX.wav och *_WET.wav: samma digitala skala (0,9 per simulerad volt); jämför faktiska relativa signalnivåer. I mix är direktljud dominerande.
- 06_strong_short_music_WET_RMS_MATCHED.wav, 07_two_matched_music_WET_RMS_MATCHED.wav, 08_strong_long_music_WET_RMS_MATCHED.wav: lyssningsmatchade våta signaler. 06 = fyra kort, 07 = två kort, 08 = fyra lång. Den gemensamma RMS-målnivån ändrar den absoluta utgångsförstärkningen, inte tidsförloppet.
- 09–12: brus- och klicktest, peakmatchade. Ingen kompression, normalisering per tidssegment eller extra effekter.
- Separat lyssningsfil utanför ZIP: samma 4,2 s utdrag i ordningen DRY → 2 BBD kort → 4 BBD kort → 4 BBD lång, med 0,7 s tystnad emellan (WET matchas; DRY behåller originalskala).
- Diagrammen plots/01_decay.png till 05_ngspice_transient.png visar modelldata, inte hårdvarumätning.

## 8. Reproduktion
Python 3, NumPy, SciPy, matplotlib; ngspice shared library (libngspice.so.0) och KiCad för ny export. Kör från denna katalog i Linux-miljö:

    python models/sweep.py
    python models/clock_cal.py
    python models/direct_transients.py
    python models/diagnostics.py
    python models/run_hybrid.py
    python models/analyze_report.py

Genererade .cir-deck i models/generated, fullstora komplexa AC-data i results/transfer*.npz, råa transientdata i direct*.npz / impulse*.npz; CSV-sammanfattningar, loggar, ljud och grafer. Råa text-.dat från SPICE och extra försöksloggar kan återskapas med skripten och ingår inte för att hålla nere storleken. NumPy-filer innehåller kolumnnamn och tid/samplingsfrekvens. Exakt kretsschema och PCB nås i Engineering 014A; den aktuella nätlistan, pinmappningen och register finns här. För ny netlistexport: kicad-cli sch export netlist --format kicadxml -o current_014A.net.xml BALLISTA.kicad_sch. Kod och kretsscheman är skilda — simulatorns diagnostiska kopplingar påverkar aldrig själva KiCad-filerna.

## 9. Open decisions

See [018 review](../../reviews/018.md) for measurements and unresolved risks.
