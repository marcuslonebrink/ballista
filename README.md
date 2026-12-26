# Tonitrus Audio · Ballista

20 HP Eurorack reverb with four analog BBD delay lines and a feedback matrix.

**Prototype on hold.** No physical build or measurements have been reported. Engineering 017 is for quotation only. Engineering 018 tracks the review.

Start with the [mission](MISSION.md), [roadmap](ROADMAP.md) and [validation record](VALIDATION.md).

| Directory | Contents |
| --- | --- |
| [docs/](docs/) | Circuit architecture and controls |
| [hardware/](hardware/) | KiCad schematics and board layouts |
| [simulation/](simulation/) | Models and reproducible simulation results |
| [reviews/](reviews/) | Review findings and responses |
| [datasheets/](datasheets/) | Component references and manufacturer links |
| [manufacturing/](manufacturing/) | Parts lists and quotation-only CAM |
| [mechanical/](mechanical/) | Panel and assembly drawings |
| [archive/](archive/) | Technical baseline checksums |

## Engineering 017 baseline and 018 review

The original technical selection is tagged `v0.17.0`. Use `engineering-018` for further work. Each revision should link the relevant [review question](reviews/018.md), evidence and decision. The reference circuit remains unchanged.

- [Read the 016A report](docs/engineering/SIMULATION_016A_REPORT.md) and [run the simulation](simulation/README.md).
- [Rebuild the panel](manufacturing/README.md) and compare the archived CAM.
- [Inspect CAD and numerical checks](VALIDATION.md) before interpreting the results.
