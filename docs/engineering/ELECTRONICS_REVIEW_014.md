# TONITRUS AUDIO — BALLISTA
## Engineering 014 · Slutgranskning av elektronikkonstruktionen · 2026-12-21

**Beslut: elektronisk CAD-granskning genomförd. Konstruktionskandidat HOLD, inte tillverkningsklar.**
Inga ändringar i schema, komponentvärden, förstärkare, BBD-topologi, klockprincip, feedbackmatris, potar, jacks, mekanik eller panelcentra. Den enda fysiska designändringen är lokal omdragning av två redan existerande signalförbindelser, med omfyllda jordplan. Inget skickat till PCBWay. Inga inköp.

### 1. Vad har kontrollerats?
Ny export från det redigerbara KiCad-schemat jämfördes med 010/013:s referensnetlista, och därefter med faktiska footprint-pads i båda PCB-filerna.
- Alla 241 fysiska schemareferenser (229 komponentreferenser och 12 lödytor för test; 3 ERC-flaggor ligger utanför den fysiska listan) har exakt samma värden, footprints och nät som tidigare.
- Alla 687 logiska anslutningar stämmer mot PCB. J4/J5:s TN-kontakter är avsiktligt oanslutna, motsvarar schemats NC. Eventuella flera fysiska pads för samma logiska pinne har samma nät. Åtta obestyckade M3-monteringshål är mekanik.
- Fyra V3208D + fyra V3102D: jämförda mot tillverkarnas pinndokumentation. Varje kanal har egen CP1/CP2, VGG och tre tidnät. VDD = +5 V, GND gemensam; rätt biaspolarisering för respektive elektrolyt. Oförändrade filmkondensatorer 330, 390, 510, 560 pF samt tidigare 39k referenskanal / 330k i de övriga. Bara nominalvärden, inte uppmätta klockfrekvenser.
- TL074/TL072 matningspinnar, U30 TO-220 1 IN / 2 GND / 3 OUT och elektrolytpolaritet på VPLUS/VMINUS, VGG och +5 V granskade. Skyddsdioder, rackkontakt 1–2 RAW_MINUS, 3–8 GND, 9–10 RAW_PLUS stämmer. Ingen ny regulatorlösning.
- 16 st 143k feedbackmotstånd och teckenmatris verifierade från anslutningarna. Den tidigare beslutade matrisen är ortogonal (H H^T = 4I):
  ```
  + + + +
  + - - +
  + - + -
  + + - -
  ```
  Detta kontrollerar topologi, inte loopstabilitet, faktisk gain eller ljud.
- 14 trimmare; 32 kort-till-kort-kontakter med exakt samma XY och motsvarande signalnamn. Alla ursprungliga mekaniska placeringar och pads kvar; 013:s nominella STEP och DXF gäller fortfarande som HOLD-underlag, inte produktionsritning.

### 2. Minsta möjliga routingjustering
Måttet är uppskattad längd av ljudspår inom 1mm lateralt kantavstånd till klock-/timing-spår, från täta mätpunkter i PCB. Två omdragningar valdes först efter full DRC och jämförelse. F.Cu skiljs från In2/B av In1 GND; B/In2 ligger intill varandra. Den laterala projektionen tar inte hänsyn till verklig dielektrikumtjocklek, pad-/via-koppling eller brusnivå.

| Nät | Närhet till timing <1 mm före → efter | Längd före → efter | Vior före → efter |
|---|---:|---:|---:|
| BBD 2 OUT1_2 | 3.366 → 0.000 mm | 29.870 → 42.541 mm | 0 → 0 |
| MIX_OUT | 1.634 → 0.000 mm | 55.156 → 63.485 mm | 0 → 2 |

B/In2-projicerad närhet för hela den kontrollerade analoga nätgruppen till timing <1mm: 4.999 → 0.000 mm. CP på närliggande lager förblir 0.000 mm. Samma-lager-närhet <1mm för hela nätgruppen kvarstår dock: CP 1.940 mm, timing 9.306 mm; ingen garanti mot klockläckage. Ca 21mm extra total spårlängd (8305.698 → 8326.698 mm), 197 →199 vior. Första OUT1-förslaget använde fyra extra vior och avvisades. Andra behöll 0; endast två nät ändrade (90 tidigare segment bort, 141 nya segment/vior). Riskmåttet är en geometrisk screening, inte EMI-simulering. Inga ändrade signalvärden.

R9/IN_BUF_P kvar: 99.379 mm, **In2.Cu**, noll vior, närliggande In1 GND-plan. En konservativ rutnätssökning efter en ledig placering inom 38 mm från U1:12 (0.25mm grid, fyra rotationsriktningar, rektangel- och pad/spår-clearance-skärm) gav noll kandidater. Detta bevisar inte att ingen flytt någonsin är möjlig, men en ny global placering är inte motiverad nu. Ingången matas genom 10k-motståndet, ledningen är inte en skärmad kabel och dess impedans/klockkoppling är inte fysiskt karakteriserad. Kontrollera störning, nivå, brus och klockläckage på prototypen. Ingen extra krets införs.

### 3. KiCad 10.0.8, nya tester
| Test | Resultat |
|---|---|
| ERC, hela schemat | 0 rapporterade överträdelser |
| Huvudkort, 4 lager, DRC | 0 överträdelser, 0 oanslutna |
| Panelkort, 2 lager, DRC | 0 överträdelser, 0 oanslutna |
| Båda kort med viacentrumregeln aktiverad som error | 0 / 0, vardera |
| Schema/PCB/BOM-invariantkontroll | PASS, 687 logiska pinnät |
| Fysisk prototyp/ljud/stabilitet | EJ TESTAT |

Projektets ärvda DRC-undantag för bland annat courtyard, footprintfilter, typ och tuning finns i JSON; ERC-undantag inkluderar SPICE-modellvalidering och vissa etikett/junction/footprintfilter-regler. Den strängare viakontrollen aktiverades temporärt och sparades som separat rapport; standardprojekt återställt. Det betyder inte att absolut alla tillverknings- eller elektriska risker har eliminerats.

### 4. Technical follow-up


Beställ inte utifrån denna arkivversion. Mätning/kalibrering måste omfatta matningsström (tidigare analytisk max-scenario ~119 mA positiv rail), termik, klockfrekvenser och -läckage, gain och riktig decay, våt/torr/mix, CV och alla reglage. Inget i CAD verifierar det ljudmässiga utfallet.
