#!/usr/bin/env python3
"""Fail-closed VM test preflight. Read-only. Does not launch Calamares."""
import json
from pathlib import Path
import subprocess
import sys

EXPECTED_SERIAL = 'ELTO-DISPOSABLE'
MIN_BYTES = 24 * 1024 ** 3
MAX_BYTES = 40 * 1024 ** 3
SOURCE = Path('/run/archiso/bootmnt/elto/x86_64/airootfs.sfs')


def validate(cmdline, vendor, product, uefi, devices, source_exists):
    errors = []
    if 'archisobasedir=elto' not in cmdline.split():
        errors.append('Not the expected ElTo live boot.')
    if vendor.strip() not in ('QEMU', 'KVM') or not any(x in product for x in ('QEMU', 'Q35 + ICH9')):
        errors.append('Not the expected QEMU test guest.')
    if not uefi:
        errors.append('UEFI test guest required.')
    disks = [d for d in devices if d.get('type') == 'disk']
    if len(disks) != 1:
        errors.append('Exactly one disposable disk required.')
    else:
        disk = disks[0]
        if disk.get('name') != 'vda' or str(disk.get('serial', '')).strip() != EXPECTED_SERIAL:
            errors.append('Disposable virtio disk identity mismatch.')
        if not MIN_BYTES <= int(disk.get('size', 0)) <= MAX_BYTES:
            errors.append('Disposable disk size mismatch.')
        if disk.get('ro') not in (False, 0):
            errors.append('Unexpected disk read-only state.')
        nodes = [disk]
        while nodes:
            node = nodes.pop()
            if any(node.get('mountpoints') or []):
                errors.append('Target or child is already mounted.')
            nodes.extend(node.get('children') or [])
        if disk.get('children'):
            errors.append('Fresh blank disk required, existing partitions refused.')
    if not source_exists:
        errors.append('Immutable ISO filesystem source is missing.')
    return errors


def main():
    try:
        result = subprocess.run(['lsblk', '--json', '--bytes', '--output',
                                 'NAME,TYPE,SERIAL,SIZE,RO,MOUNTPOINTS'],
                                capture_output=True, text=True, check=True)
        devices = json.loads(result.stdout)['blockdevices']
        errors = validate(Path('/proc/cmdline').read_text(),
                          Path('/sys/class/dmi/id/sys_vendor').read_text(),
                          Path('/sys/class/dmi/id/product_name').read_text(),
                          Path('/sys/firmware/efi').is_dir(), devices, SOURCE.is_file())
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        errors = ['VM identity could not be verified.']
    if errors:
        print('REFUSED: ' + ' '.join(errors), file=sys.stderr)
        return 1
    print('VM-only preflight passed for blank /dev/vda, serial ELTO-DISPOSABLE.')
    print('No disk changes made. Native summary/confirmation still required.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
