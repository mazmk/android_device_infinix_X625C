#!/usr/bin/env python3
"""Import recovery from a firmware package, taking its size from the scatter file."""
import re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_stock_recovery import cpio, parse

d = Path(sys.argv[1])
img = sorted(d.glob("recovery*.img"), key=lambda p: ("sign" in p.name or "verified" in p.name, p.name))[0]
scatter = sorted(d.glob("*scatter*.txt"))[0].read_text(errors="replace")
for k in ("platform", "project"):
    print(k, re.findall(rf"^\s*-?\s*{k}:\s*(\S+)", scatter, re.M)[:1])
sizes = {}
for block in re.split(r"- partition_index:", scatter)[1:]:
    n, s = (re.search(rf"{k}:\s*(\S+)", block) for k in ("partition_name", "partition_size"))
    if n and s:
        sizes.setdefault(n.group(1), int(s.group(1), 16))
print("partitions", {k: f"{v / 2**20:g}M" for k, v in sizes.items()})
for name, body in cpio(parse(img.read_bytes())["ramdisk"]):
    base = name.rsplit("/", 1)[-1]
    if base in ("prop.default", "default.prop") and body:
        for line in body.decode(errors="replace").splitlines():
            if re.match(r"ro\.(build\.(display\.id|fingerprint|version\.security_patch)|product\.(device|board|model)|board\.platform|sf\.lcd_density|zygote|vendor\.build\.fingerprint|mediatek\.platform)", line):
                print("prop", line)
    if "fstab" in base or re.fullmatch(r"init\.recovery\.mt\w+\.rc", base):
        print(f"----- {name}\n{body.decode(errors='replace')}-----")
sys.stdout.flush()
sys.exit(subprocess.run([sys.executable, "-I", Path(__file__).with_name("import_stock_recovery.py"),
                         img, "--partition-size", str(sizes["recovery"])]).returncode)
