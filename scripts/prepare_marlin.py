from pathlib import Path
import re
import shutil
import sys

repo = Path("MarlinSource")
cfg_repo = Path("MarlinConfigurations")
marlin_dir = repo / "Marlin"

def candidates():
    base = cfg_repo / "config" / "examples" / "Creality"
    patterns = [
        "**/Ender-3*/**/BigTreeTech*SKR*Mini*E3*3.0*/Configuration.h",
        "**/Ender-3*/**/BTT*SKR*Mini*E3*3.0*/Configuration.h",
        "**/Ender-3*/**/Configuration.h",
    ]
    seen = []
    for pattern in patterns:
        for p in sorted(base.glob(pattern)):
            s = str(p)
            if s not in seen:
                seen.append(s)
                yield p

selected = None
for p in candidates():
    low = str(p).lower()
    if "ender-3" in low and ("3.0" in low or "v3" in low) and ("skr" in low or "bigtreetech" in low):
        selected = p
        break

if selected is None:
    # The Ender-3 and Ender-3 Pro share the same motion geometry. Use the
    # first official Ender-3 Pro example, then replace the board settings.
    pro = sorted((cfg_repo / "config" / "examples" / "Creality").glob("**/Ender-3 Pro/**/Configuration.h"))
    if pro:
        selected = pro[0]

if selected is None:
    raise SystemExit("No official Ender-3 / Ender-3 Pro example configuration was found.")

adv = selected.with_name("Configuration_adv.h")
print(f"Using base configuration: {selected}")
shutil.copy2(selected, marlin_dir / "Configuration.h")
shutil.copy2(adv, marlin_dir / "Configuration_adv.h")

ch = marlin_dir / "Configuration.h"
ca = marlin_dir / "Configuration_adv.h"
pio = repo / "platformio.ini"

def set_define(text, name, value=None):
    replacement = f"#define {name}" + (f" {value}" if value is not None else "")
    pattern = rf"^[ \t]*//?[ \t]*#define[ \t]+{re.escape(name)}(?:[ \t]+.*)?$"
    if re.search(pattern, text, flags=re.M):
        return re.sub(pattern, replacement, text, count=1, flags=re.M)
    return text + "\n" + replacement + "\n"

def disable_define(text, name):
    pattern = rf"^[ \t]*#define[ \t]+{re.escape(name)}(?:[ \t]+.*)?$"
    return re.sub(pattern, lambda m: "//" + m.group(0), text, flags=re.M)

text = ch.read_text(errors="ignore")

# Identity and board
text = set_define(text, "MOTHERBOARD", "BOARD_BTT_SKR_MINI_E3_V3_0")
text = set_define(text, "CUSTOM_MACHINE_NAME", '"Ender 3 Pro SKR V3"')
text = set_define(text, "SERIAL_PORT", "2")
text = set_define(text, "BAUDRATE", "115200")
text = set_define(text, "SERIAL_PORT_2", "-1")

# Drivers
for axis in ("X", "Y", "Z"):
    text = set_define(text, f"{axis}_DRIVER_TYPE", "TMC2209")
text = set_define(text, "E0_DRIVER_TYPE", "TMC2209")

# Geometry
for name, value in {
    "X_BED_SIZE": "235",
    "Y_BED_SIZE": "235",
    "X_MIN_POS": "0",
    "Y_MIN_POS": "0",
    "Z_MIN_POS": "0",
    "X_MAX_POS": "235",
    "Y_MAX_POS": "235",
    "Z_MAX_POS": "250",
}.items():
    text = set_define(text, name, value)

# Probe on dedicated five-pin header / PC14
text = set_define(text, "BLTOUCH")
text = set_define(text, "USE_PROBE_FOR_Z_HOMING")
text = disable_define(text, "Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN")
text = set_define(text, "Z_MIN_PROBE_PIN", "PC14")
text = set_define(text, "Z_MIN_PROBE_ENDSTOP_INVERTING", "false")
text = set_define(text, "NOZZLE_TO_PROBE_OFFSET", "{ -40, -10, 0 }")
text = set_define(text, "Z_SAFE_HOMING")

# Bilinear leveling only
for other in ("AUTO_BED_LEVELING_3POINT", "AUTO_BED_LEVELING_LINEAR",
              "AUTO_BED_LEVELING_UBL", "MESH_BED_LEVELING"):
    text = disable_define(text, other)
text = set_define(text, "AUTO_BED_LEVELING_BILINEAR")
text = set_define(text, "GRID_MAX_POINTS_X", "5")
text = set_define(text, "RESTORE_LEVELING_AFTER_G28")

# EEPROM and display
text = set_define(text, "EEPROM_SETTINGS")
text = set_define(text, "EEPROM_AUTO_INIT")
text = set_define(text, "CR10_STOCKDISPLAY")

# Preserve the known working calibration values from the printer
text = set_define(text, "DEFAULT_AXIS_STEPS_PER_UNIT", "{ 80, 80, 400, 92.40 }")
text = set_define(text, "DEFAULT_MAX_FEEDRATE", "{ 500, 500, 10, 60 }")
text = set_define(text, "DEFAULT_MAX_ACCELERATION", "{ 500, 500, 100, 5000 }")
text = set_define(text, "DEFAULT_ACCELERATION", "500")
text = set_define(text, "DEFAULT_RETRACT_ACCELERATION", "1000")
text = set_define(text, "DEFAULT_TRAVEL_ACCELERATION", "500")

ch.write_text(text)

adv_text = ca.read_text(errors="ignore")
adv_text = set_define(adv_text, "BLTOUCH_DELAY", "500")
adv_text = set_define(adv_text, "BABYSTEPPING")
adv_text = set_define(adv_text, "BABYSTEP_ZPROBE_OFFSET")
adv_text = set_define(adv_text, "DOUBLECLICK_FOR_Z_BABYSTEPPING")

for name, val in {"X_CURRENT":"580", "Y_CURRENT":"580", "Z_CURRENT":"580", "E0_CURRENT":"650"}.items():
    adv_text = set_define(adv_text, name, val)
ca.write_text(adv_text)

pio_text = pio.read_text(errors="ignore")
pio_text = re.sub(r"(?m)^default_envs\s*=.*$", "default_envs = STM32G0B1RE_btt", pio_text, count=1)
pio.write_text(pio_text)

print("Custom configuration applied.")
