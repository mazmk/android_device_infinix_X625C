# TWRP for Infinix Hot 7 Pro X625C (MT6757)

**Status: not built or tested on a phone yet.** It needs the stock recovery from
an X625C first. Only for the X625C: the X625B and X625D can use a different chip.

## Build

1. Dump the stock recovery: `python mtk.py r recovery recovery.bin` (mtkclient)
2. Import it: `python3 -I tools/import_stock_recovery.py /path/to/recovery.bin`
3. Commit `stock/`, push, then run **Actions > Build TWRP**.

The importer copies the kernel, load addresses and partition size from your
image, and stops if the storage paths in `recovery.fstab` don't match.

## Known limits

- No `/data` decryption yet, so encrypted internal storage won't be readable.
- Touch, brightness, USB and colours are unverified.
- IMEI, modem and bootloader partitions are deliberately hidden from TWRP.

## Before flashing

Have full mtkclient backups (including `nvram`, `nvdata`, `protect1`,
`protect2`, `recovery` and `vbmeta`) and an unlocked bootloader.
Unlocking erases the phone.
