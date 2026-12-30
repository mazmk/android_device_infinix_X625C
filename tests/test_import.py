import gzip, shutil, struct, subprocess, sys, tempfile, unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
from import_stock_recovery import HDR

GOOD = "/dev/block/platform/mtk-msdc.0/11230000.msdc0/by-name"


def cpio(files):
    out = b""
    for n, b in list(files.items()) + [("TRAILER!!!", b"")]:
        nb = n.encode() + b"\0"
        f = [0, 0o100644, 0, 0, 1, 0, len(b), 0, 0, 0, 0, len(nb), 0]
        out += b"070701" + b"".join(b"%08X" % v for v in f) + nb
        out += b"\0" * (-len(out) % 4) + b
        out += b"\0" * (-len(out) % 4)
    return gzip.compress(out)


def image(ver=1, dtbo=b"D" * 5000, path=GOOD, arm64=True, size=32 << 20):
    k = bytearray(100000)
    k[0x38:0x3C] = b"ARM\x64" if arm64 else b"\0\0\0\0"
    k[0x100:0x120] = b"Linux version 4.4.146+ (test)\0\0\0"
    k = gzip.compress(bytes(k)) + b"\xd0\x0d\xfe\xedDTB"
    fst = "".join(f"{path}/{n} /{n} ext4 ro wait\n" for n in
                  ("boot", "recovery", "system", "vendor", "cache", "userdata"))
    r = cpio({"etc/recovery.fstab": fst.encode(), "init.recovery.mt6757.rc": b"on init\n"})
    dtbo = dtbo if ver else b""
    h = HDR.pack(b"ANDROID!", len(k), 0x40080000, len(r), 0x55000000, 0, 0x40F00000,
                 0x54000000, 2048, ver, 0, b"brd", b"bootopt=64S3,32N2,64N2", b"", b"")
    if ver:
        h += struct.pack("<IQI", len(dtbo), 0, 1648)
    out = h
    for p in (b"", k, r, dtbo):
        out += p + b"\0" * (-(len(out) + len(p)) % 2048)
    return out.ljust(size, b"\0")


class T(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.d)
        shutil.copytree(REPO / "tools", self.d / "tools")
        shutil.copy(REPO / "recovery.fstab", self.d)

    def run_on(self, img, tool="import_stock_recovery.py"):
        (self.d / "r.bin").write_bytes(img)
        return subprocess.run([sys.executable, self.d / "tools" / tool, self.d / "r.bin"],
                              capture_output=True, text=True)

    def test_v1_roundtrip(self):
        img = image()
        r = self.run_on(img)
        self.assertEqual(r.returncode, 0, r.stderr)
        mk = (self.d / "stock/stock.mk").read_text()
        for s in ("--kernel_offset 0x40080000", "--ramdisk_offset 0x55000000",
                  "--tags_offset 0x54000000", "--header_version 1", "4.4.146+",
                  "PARTITION_SIZE := 33554432", "BOARD_INCLUDE_RECOVERY_DTBO"):
            self.assertIn(s, mk)
        self.assertTrue((self.d / "stock/Image.gz-dtb").read_bytes().endswith(b"DTB"))
        self.assertTrue((self.d / "stock/init.recovery.rc").exists())
        c = self.run_on(img, "check_build.py")
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)

    def test_v0(self):
        self.assertEqual(self.run_on(image(0)).returncode, 0)
        self.assertNotIn("DTBO", (self.d / "stock/stock.mk").read_text())

    def test_rejects(self):
        for img, msg in ((b"x" * 4096, "ANDROID!"), (image()[:9000], ""),
                         (image(path="/dev/block/platform/bootdevice/by-name"), "storage path differs"),
                         (image(arm64=False), "not arm64"), (image(size=0), "partition")):
            r = self.run_on(img)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn(msg, r.stderr)


if __name__ == "__main__":
    unittest.main()
