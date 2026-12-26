> Engineering 017: read TEST_ADDENDUM_017_EN.md first. It supersedes any conflicting scope/acceptance statements. RFQ only; no authorization to build.

# TONITRUS AUDIO — BALLISTA
## First-article assembly, calibration & functional test — draft 016

**HOLD — RFQ scope draft only. Do not build, substitute, energize or ship from this document alone.** Released fabrication/assembly files, approved exact BOM, fixture and acceptance requirements must be agreed before work. No sample has yet been built. All SCREEN limits are proposed engineering review triggers, not released production specifications. Review after 016A. Use trained technicians and the facility's safety procedures.

Baseline: MAIN 4-layer SPQR 014A and PANEL 2-layer MECH 013 (each 96 × 112 mm); unchanged 014A schematic; 20 HP Lapis/Impetus faceplate candidate 015C.

### A. Equipment
- ESD-protected bench and analog test technician; dual tracking/current-limited +/-12 V SELV bench supply, independent current reading and verified 10-pin Eurorack breakout with common GND.
- DMM; two-channel (preferably four-channel) oscilloscope >=10 MHz with frequency measurement, 10x high-impedance probes, short grounds, insulated micrograbbers/fixture and waveform export; sine/burst generator, adjustable DC CV source, 100 kΩ output load.
- Use scope or appropriately attenuated/protected audio interface. No direct headphones or unprotected line input on Eurorack outputs. Attenuated monitoring only. Insulated trim driver; calipers, thermometer/thermocouple, camera and rack-fit jig if available.

### B. Mechanical/electronic assembly, POWER OFF
1. Compare received MPN/lot with approved BOM. U11–U14 V3208D and U21–U24 V3102D DIP-8, no alternates; U1–U4 TL074, U5/U6 TL072; U30 L7805ABV (1 IN, 2 GND, 3 OUT, tab GND). Check all BJT pinouts, especially selected BC548C/BC558C, according to exactly approved manufacturers. Verify C104/204/304/404=330/390/510/560 pF film, C26=330 nF, R19/R20=10 Ω specified fusible type. C5 positive terminal to GND, negative to VMINUS; C4 positive to VPLUS, C32 positive to V5, all VGG electrolytics positive to VGG. D3/D4 correct cathode vs schematic. Verify values, geometry, polarities and IC notch; no unapproved substitutions.
2. Before inserting each RVx04, preset effective resistance between pin 1 and pin 2 as low as the trim permits (record actual; pin 2 tied to pin 3 on board). Low feedback is defined by this effective resistance, NOT presumed screw direction. Preset RVx01 wiper near center and RVx02/RVx03 near midtravel. Never force trim end stops. Verify actual trimmer pinout. No unapproved resistor modifications.
3. Populate rear MAIN and front PANEL, 14 DIP sockets (10 DIP-8, 4 DIP-14) installed with ICs initially absent. Verify THT seating, formed leads, solder wetting, no bridges or unintended shorts, correct value, notch and polarity. M3 mount holes are NPTH and electrically isolated: NEVER use spacers as probe ground.
4. Mechanical trial fit. Candidate faceplate 101.30 × 128.50 × 2 mm black FR4, white print, 15 nominal holes; supplier to confirm exact 015C fabrication process, approved dimensions, shaft/threads/washer and print geometry first. Check thread engagement of RV1 and jacks; five Song Huei potentiometers' seating, rear supports, shafts, and knob compatibility. Align using actual approved faceplate jig before soldering controls, without bending shafts/jacks. Follow actual hardware torque guidance. No drilling, cutting, substitute hardware or forced fit without approval.
5. Check J7↔J8/J9↔J10 16-pin headers aligned, no force: MAIN sockets facing PANEL headers. Four candidate 12 mm female-female M3 spacers, eight M3×5 screws, metal OD ≤6.4 mm within keepouts. Verify actual seating, parallelism and mating; previous nominal 4.89 mm insertion, not measured. Opposing leads/solder within 2 mm each side target, no lead-to-lead contact in 12 mm gap. No metal hardware contacting exposed copper. Check tool access to all 14 trims and 12 test pads. Verify true depth with cable/bend (013 estimated 50.05 mm; 55 mm rack clearance provisional). Confirm knob freedom, standard 3.5 mm plugs, panel and jack label accuracy using front_art_reference.png (visual only).
6. Unpowered: verify cable end-to-end pin mapping—not just key. J6 pins 1/2 −12 V red stripe, 3–8 GND, 9/10 +12 V; 16-pin bus end same rails, unused bus pins not connected. Verify connector pin 1 and red stripe at both ends against markings. Check resistance/diode behavior between rails/GND and each other; capacitor charge can affect DMM reading, no arbitrary universal resistance. Sustained low-ohmic paths, bridges, reversed parts, unverified continuity: HOLD. No hot plug.

### C. Staged power checks on qualified bench
Use power_locator.png and additional_probe_register.csv. Ground ONLY to verified GND on approved breakout (preferred) or accessible C32:2 etc. Check fixture ground/Earth scheme and shared signal ground. Never connect scope ground to negative rail, live rail or mounting spacer. Attach/remove clips with power off; do not probe adjacent crowded pins live; if safe access cannot be verified HOLD. Use no CV/audio initially; panel attached; Decay CCW, Decay CV Level CCW, Input Gain CCW, Room Size CW, Tone/Dry-Wet center. Apply both rails together with preset current limits. Shut down on incorrect polarities, sustained limiting, current runaway, abnormal heat/smoke or loss of regulation; never raise limits to force through a fault.

1. With 14 sockets empty, install approved 820 Ω / 0.25 W external fixture load from V5 to GND (~6.1 mA at 5.0 V), attach power OFF. Test initially with provisional 30 mA limits on each rail and controlled start/ramp. Capacitor surge may trip supply; inspect and characterize, do not bypass limiting. Check raw ±12 V, VPLUS at C4:1/U30:1, VMINUS at C5:2, V5 at C32:1/U30:3; record both currents. ST L7805A 4.8–5.2 V spec under Vin 7.5–18 V, 5 mA–1 A load. Check positive/negative rail signs and diode + 10 Ω measured current-derived drops. VPLUS must meet regulator input condition. No regulator guarantee unloaded. Confirm fixture resistor tolerance ensures at least 5 mA over the specified output range.
2. Power OFF, confirm discharge, remove fixture dummy load; fit six opamps U1–U6. Verify TL074 pin 4 VPLUS/11 VMINUS and TL072 pin 8 VPLUS/4 VMINUS. Agreed populated fixture ceilings proposed **150 mA +12 V, 100 mA −12 V** (not product ratings; do not increase through a fault). Recheck rail regulation and draw. If regulator load is below or cannot be verified against its specification, use verified 820 Ω (~6.1 mA) external fixture load only with power off. Check BBD input (U11–U14 pin 3) DC bias; earlier proxy ~2.4 V, not calibrated acceptance. Bias stuck near rail or outside 0–V5 range HOLD.
3. Power OFF/discharge; fit only U21–U24 clock ICs. Check TP12/22/32/42 CP1; confirm CP2 via U21–24 pin 4 or corresponding BBD socket pin 6 using safe fixture attached off. Look for alternating complementary phases, near 0/V5 logic levels and recurring ~50% duty, no missing phase or shorts. Measure VGG at each BBD socket pin 4 (~14/15 V5, 4.67 V nominal), VDD pin 5, GND pin 1, CP1 pin 2/CP2 pin 6. Clock rates without BBD loading diagnostic only. Check correct supply and clock waveforms before installing BBDs.
4. Power OFF/discharge; fit U11–U14. Power both rails, current limited. Repeat rail, BBD supply/bias, CP1/CP2 and VGG tests under load. Previous analytic estimates nominal +53/−35 mA, conservative scenarios up to ~119 mA positive and ~58 mA negative. SCREEN: steady current >130 mA positive or >80 mA negative = switch off and review. Not measured current ratings. Allow ~10 min supervised stabilization; stop for abnormal continuing temperature rise or measured component case ≥70°C (proposed conservative bench trigger, not junction rating). Record environment, actual currents, component surface temperatures and rails.
5. V3208D specified frequency 10–100 kHz. Earlier proxies predict values outside this range during some normal control positions. Start at ROOM SIZE CW; verify all four clocks in range. Sweep towards other positions carefully and record limiting boundary. **Stop extending a test when crossing rated range; HOLD and characterize beyond it only with explicit engineering approval.** Do not silently clamp or modify controller/capacitors, accept merely audible outside-spec performance, or imply proven full sweep. Missing phase, dangerous overshoot or supply faults = power off. Full operational envelope remains open.

### D. Balance the four BBD outputs
Loaded unit, no patched CV/audio, Input Gain CCW, Decay CCW, feedback trims low, clocks in rated range. Confirm jack normal contacts ground unpatched inputs. DC coupling to establish operating point, then AC coupling with identical scope band/probe settings for ripple. Adjust each 20 kΩ balance trim at its own BBD sum/wiper for minimum residual clock ripple, not for zero DC. Record before/after peak-to-peak and FFT clock component; same measurement conditions. No arbitrary noise limit yet. If no signal, no improvement (unless already at minimum with documented evidence) or abnormal ripple, HOLD. Repeat after final clock/feedback tuning.
| Channel | BBD | Balance trim | Probe |
|---|---|---|---|
| 1 | U11 | RV101 | TP11 |
| 2 | U12 | RV201 | TP21 |
| 3 | U13 | RV301 | TP31 |
| 4 | U14 | RV401 | TP41 |

### E. Clock ratios (six trims, fourth clock fixed)
Use frequency of single CP1 phase period of each loaded BBD, not twice the pulse frequency or sum of both edges. No CV. Reference f4 is measured at TP42 and has fixed offset/gain network (no trimmer); 24.7 kHz is a historical example ONLY, not an absolute factory target. Targets inherited verbatim from 006/007:
| Ch | Capacitor | CP1 | Offset, ROOM SIZE CW | Gain, ROOM SIZE 11 o'clock | Target f_i / f4 |
|---|---|---|---|---|---:|
| 1 | C104 330pF | TP12 | RV102 | RV103 | 1.6180235734915307 |
| 2 | C204 390pF | TP22 | RV202 | RV203 | 1.3819000000000001 |
| 3 | C304 510pF | TP32 | RV302 | RV303 | 1.083843137254902 |
| 4 | C404 560pF | TP42 | fixed | fixed | 1.0 |

1. Dial ROOM SIZE fully CW; reread f4. Calculate each f_target=f4×ratio; adjust each respective offset trim. All clocks must stay in approved range.
2. Dial ROOM SIZE to physical 11 o'clock, mark fixture knob position. Measure f4 again; adjust each gain trim to new target. 11 o'clock is not assumed to be exactly 40% electrically. Iterate CW/11 o'clock and reread reference each time. Do not use absolute frequency or proxy trim fractions. SCREEN: ≤2% relative ratio error at both anchors (proposed, unvalidated; record actual). If no convergence, trim end stop or reference outside spec, HOLD. No component change without approval.
3. Sweep CW, 3 o'clock, noon, 11 o'clock, 9 o'clock, CCW where in-range; measure all four f_i and ratios. Log out-of-range boundary and unperformed points; no beyond-rated operation without approval. Delay estimate ms=1024/f_i(kHz), not physical measurement. At minimal feedback, inject short burst to verify actual first arrival at all TPx1, compare to estimate and record waveform. Prior model example ~25.6/30.0/38.3/41.5 ms at CW; absolute times not factory targets. Capture clock leakage/noise including in-range settings.
4. With known in-range room setting, test ROOM SIZE CV at 0 then +1 V and towards +5 V ONLY if approved range and all clocks stay allowed. Log actual CV/f_i and direction. Negative CV and broader extremes deferred to 016A/approved characterization. No arbitrary published CV range. Repeat two-anchor check after warm-up; repeat balance if necessary.

### F. Feedback alignment (four trims)
Connect J4 and J5 to high-Z scope, 100 kΩ test load where appropriate. No direct headphones. No CV. ROOM SIZE CW (or safe calibrated point), TONE and DRY/WET center, initially DECAY CCW, INPUT GAIN low to mid. Inject repeatable short 2 ms 1 kHz burst, initial 1 Vpp zero DC, quiet gap ~4 s or more to avoid overlapping tails. Increase Input Gain only to obtain a clean clear wet burst; keep amplitude below obvious clipping. Verify each BBD responds at TPx1 and each VCA at TPx3; raw VCA includes DC, use DC-coupled trace plus AC amplitude. Dry signal alone proves nothing about BBD or feedback.
| Ch | Trim (2 MΩ) | VCA output |
|---|---|---|
| 1 | RV104 | TP13 |
| 2 | RV204 | TP23 |
| 3 | RV304 | TP33 |
| 4 | RV404 | TP43 |

Slowly take DECAY to CW. Increase each feedback trim in small increments, one at a time, starting at its preset low resistance. Repeat across RV104→204→304→404, monitoring all four VCA channels plus WET/MIX; not independent isolated delays. If output grows/sustains without input, back off the last adjustment and turn Decay down; never deliberately sustain loud oscillation. Seek blended long tail but still declining near max Decay without CV, following Klein's original method adapted to four. Severe DC offset/saturation, no long stable tail, dominant single line, missing response or rail clipping: HOLD. Earlier BC548C model variants disagree on obtainable gain; no guaranteed RT60. No changes to resistor values or topology.
Capture identical-input short burst responses at low/mid/high Decay, CW and another in-rated room point. Record WET and MIX traces, ≥3 s after burst (longer if needed), baseline noise from quiet segment, 100 ms non-overlapping RMS envelope relative to strongest wet post-arrival window. Estimate time to −20/−40 dB only if above noise floor and in recorded interval; not RT60 or certified sound quality. High Decay should produce longer tail than low in same conditions, observable wet signal after input stops, no persistent output at high no-CV setting. Distinguish an explicitly approved CV-induced self-oscillation case from accidental runaway. Do not ship if no reproducible combined decay.

### G. Final functional check
Measure small-signal first, retain all fixture/load/source settings. At 1 kHz, 1 Vpp input nominal, full dry J5 with 100 kΩ load: previous proxy ~0.99 gain; proposed SCREEN 0.9–1.1 V/V (not guaranteed). No-input J4/J5 DC offset SCREEN >100 mV stable requires review (BBD and raw VCA internal DC is not output DC). No signal should not be mistaken for dry/wet blend.
- AUDIO IN J3: sine + burst, dry and wet signals, all four BBD responses; not open/missing channels.
- DRY/WET RV5: J5 CCW dry follows J3, CW wet follows J4, mid blends. J4 WET OUT independent of blend; repeat at both ends. J4/J5 are outputs, do not drive them. Measure amplitude, DC, wet delay and clock spectrum.
- INPUT GAIN RV2: sweep CCW→CW, wet responds, dry path intended nearly unchanged. Avoid clipping in small-signal test.
- TONE RV3: sweep ends/mid using burst and 200 Hz/1 kHz/2 kHz at low decay, in-range clocks; note wet spectral changes, dry path unaffected. No invented conventional filter cutoff.
- ROOM SIZE RV1 and J2 CV: four varying clock rates/delay, E. Note actual allowed range.
- DECAY RV4, CV J1 and CV LEVEL RV6: burst at fixed in-rated room, demonstrate longer tail with Decay increase. At Decay mid, apply 0 then +1 V toward +5 V only if approved and monitored; CV Level CCW minimizes response, CW changes response; reduce CV/Decay if runaway. Record any unexplained response. No negative/great CV until approved.
- No-input/no-CV J4/J5 DC, baseline noise/clock residue (quantitative limit not established), no uncommanded oscillation. Confirm all shafts, normal contacts, jack fit, no intermittent input or binding.
- After total ~30 min supervised warm operation: recheck voltages, both currents, temperatures, ratio anchors, noise and high Decay response. Log ambient and actual operating depth/cable fit. Recheck unpowered power cable continuity/red stripe. If trims changed after warm check, repeat affected tests. Measured rail current reported to user; no published current draw before testing.
- Deliver complete fitted calibrated module, ribbon cable installed correct module-side polarity, verified packing & photos front/rear (SPQR and −12 marking), measurement logs, scope images/CSV traces, unit serial and actual BOM/lot details. No substitutions without approval.

### H. Records and gate
Use test_record_template.csv, clock_record_template.csv, balance_record_template.csv, decay_record_template.csv and feedback_trim_record.csv. All rows NOT_RUN; record measured values and evidence. PASS only for agreed verified criteria; FAIL confirmed failure; HOLD ambiguous, outside-spec or pending approval; NOT_RUN omitted. SCREEN limits pending review and do not establish production pass. Missing scope, data, out-of-range clock region, failed fit/decay, or unresolved deviation blocks accepted first-article shipment. Escalate with evidence; no redesign without approval. 016A simulation and engineering decision precede quote/fabrication release. 

### References
- Coolaudio V3208D, operating range and pinout: https://www.coolaudio.com/docs/COOLAUDIO_V3208_DATASHEETS.pdf
- Coolaudio V3102 clock phases/pinout: https://www.coolaudio.com/docs/COOLAUDIO_V3102_DATASHEET.pdf
- ST L78, Table 3 L7805A: https://www.st.com/resource/en/datasheet/l78.pdf
- Doepfer bus polarity: https://doepfer.de/faq/a100_faq.htm
- Erica Synths EDU DIY Reverb manual pp. 49–51 (adapted method, not copied): https://www.ericasynths.lv/edu-diy-reverb-3946/
- BALLISTA Engineering 006/007 conditional assumptions, 013 geometry, 014A netlist, 015C candidate. This is not a supplier-confirmed procedure.
