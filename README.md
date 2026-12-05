# 3-wheels-house-robot

A small, home-built wheeled robot that learns to drive around a house by imitation learning. A human drives it with a gamepad, a small neural network learns from the recorded sensor data, and the robot is later meant to follow simple instructions such as "go to the kitchen".

The project is built from scratch (no kit) with a hobby budget of about 3000 PLN, excluding the computer used for training. **Project work and documentation are written in Polish**; this README is the only English file.

## Status

Work in progress. Most parts are ordered; the mechanical and electrical build has not started yet.

- Done: parts list, tools list, a full build and commissioning book, drawings, a 1:1 plate template.
- Not yet bought: 2D lidar, ESP32-S3 board, perfboard and a few small parts (see `hardware/zakupy.csv`).
- Not yet written: firmware, ROS 2 packages and training code. The book contains sketches of all three.

## Design in one paragraph

Differential drive on a ~260 x 200 mm 4 mm acrylic plate. Two Pololu 37D 24 V 150:1 gearmotors with encoders, driven by two Pololu G2 24v13 drivers, plus a ball caster at the rear. Power comes from a 6S LiPo (22.2 V) through a main switch and a fuse, with a 5 V buck converter for the Raspberry Pi 5. An ESP32-S3 handles motor PWM, encoders, ToF sensors, bumpers and the safety layer, and talks to the Pi over micro-ROS. The Pi runs ROS 2, a 2D lidar (LD19/D500), a BNO085 IMU and the learned policy (ONNX). Four VL53L1X ToF sensors and four microswitches behind a foam bumper cover the front.

## Repository layout

| Path | Contents |
|---|---|
| `docs/Robot_domowy_ksiazka.pdf` | The build and commissioning book (PDF, Polish) |
| `docs/book/` | Book sources in Markdown, chapter by chapter, with figures in `docs/book/rys/` |
| `docs/build_book.sh` | Rebuilds the merged Markdown and the PDF (needs pandoc and xelatex) |
| `hardware/zakupy.csv` | Parts list with Botland/Allegro indices and prices |
| `hardware/narzedzia.csv` | Tools and materials list |
| `hardware/Szablon_plyty_A4_1do1.pdf` | 1:1 plate drilling template on one A4 page (print at 100%) |
| `tools/drawings/` | Python scripts that generate the book figures and the template; run `build.sh` |
| `firmware/` | ESP32-S3 firmware (empty for now) |
| `ros2_ws/` | ROS 2 workspace (empty for now) |
| `training/` | Data collection and training scripts (empty for now) |

## Building the book and drawings

```bash
tools/drawings/build.sh   # needs python3 and librsvg (rsvg-convert)
docs/build_book.sh        # needs pandoc, xelatex and the DejaVu fonts
```

## Safety

The robot uses a 6S LiPo battery and 24 V motors. Charge the battery only in a protective bag on a non-flammable surface and never leave it unattended. The book describes the fuse, the main switch and the first power-up procedure; follow it before running anything on the floor.

## License

MIT, see `LICENSE`.
