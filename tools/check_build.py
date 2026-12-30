#!/usr/bin/env python3
"""Compare a freshly built recovery.img with the values in stock/stock.mk."""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_stock_recovery import ROOT, parse

mk = (ROOT / "stock/stock.mk").read_text()
get = lambda k: re.search(rf"^{k} := (.*)$", mk, re.M).group(1)
off = {k: int(v, 16) for k, v in re.findall(r"--(\w+)_offset (0x\w+)", get("BOARD_MKBOOTIMG_ARGS"))}
data = Path(sys.argv[1]).read_bytes()
b = parse(data)
checks = {
    "kernel is the stock kernel": b["kernel"] == (ROOT / "stock" / get("BOARD_KERNEL_IMAGE_NAME")).read_bytes(),
    "kernel address": b["kaddr"] == off["kernel"],
    "ramdisk address": b["raddr"] == off["ramdisk"],
    "tags address": b["tags"] == off["tags"],
    "page size": b["page"] == int(get("BOARD_KERNEL_PAGESIZE")),
    "header version": f"--header_version {b['ver']}" in mk,
    "cmdline starts with stock": b["cmdline"].startswith(get("BOARD_KERNEL_CMDLINE")),
    "fits the recovery partition": len(data) <= int(get("BOARD_RECOVERYIMAGE_PARTITION_SIZE")),
}
for k, ok in checks.items():
    print("ok  " if ok else "FAIL", k)
sys.exit(not all(checks.values()))
