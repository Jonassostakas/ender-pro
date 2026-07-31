# Ender 3 Pro GitHub Firmware Builder

This project builds a `firmware.bin` in GitHub Actions without installing VS Code,
PlatformIO, or Marlin on your computer.

Configured hardware:

- Creality Ender 3 Pro
- BTT SKR Mini E3 V3.0
- Stock Ender-style knob LCD
- Stock-style thermistors
- TMC2209 drivers
- BIQU Smart BLTouch-compatible probe
- All five probe wires in the dedicated PROBE header
- Probe input PC14
- Mechanical Z endstop disconnected
- X/Y probe offset approximately -40/-10 mm
- 235 x 235 x 250 mm build volume
- Marlin 2.1.2.8

## Build entirely in the browser

1. Sign in to GitHub.
2. Create a new **private** repository. Do not initialize it with a README.
3. Open the new repository and choose **uploading an existing file**.
4. Extract this ZIP on your computer.
5. Drag every extracted item into GitHub, including the `.github` folder.
   On Windows, enable **View > Show > Hidden items** if `.github` is not visible.
6. Commit the uploaded files.
7. Open the repository's **Actions** tab.
8. Select **Build Ender 3 Pro Firmware**.
9. Choose **Run workflow**, then **Run workflow** again.
10. Wait for the run to show a green check mark.
11. Open the completed workflow run.
12. Under **Artifacts**, download:
    `Ender3Pro-SKR-Mini-E3-V3-Smart-BLTouch`
13. Extract that artifact. It contains `firmware.bin`.

## Flashing

Read `SAFE_FIRST_BOOT.txt` before flashing. Do not Auto Home until the M119 probe
test changes correctly from OPEN to TRIGGERED.
