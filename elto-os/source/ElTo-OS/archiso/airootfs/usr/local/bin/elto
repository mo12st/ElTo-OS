#!/usr/bin/env python3
"""Read-only ElTo diagnostics. No installation, tuning or recovery writes."""
import argparse
import json
from pathlib import Path
import platform
import shutil
import subprocess


def read(path):
    try:
        return Path(path).read_text(errors='replace')
    except OSError:
        return ''


def command(argv):
    if not shutil.which(argv[0]):
        return {'available': False, 'reason': 'not installed'}
    try:
        result = subprocess.run(argv, capture_output=True, text=True, timeout=8)
        return {'available': result.returncode == 0, 'output': result.stdout.strip(),
                'error': result.stderr.strip() if result.returncode else ''}
    except (OSError, subprocess.TimeoutExpired) as error:
        return {'available': False, 'reason': str(error)}


def memory(text):
    data = {}
    for line in text.splitlines():
        key, sep, rest = line.partition(':')
        if sep:
            values = rest.split()
            if values and values[0].isdigit():
                data[key] = int(values[0]) * (1024 if len(values)>1 and values[1]=='kB' else 1)
    return {key: data.get(key) for key in ('MemTotal','MemAvailable','SwapTotal','SwapFree')}


def status():
    release = {}
    for line in read('/etc/os-release').splitlines():
        key, sep, value = line.partition('=')
        if sep: release[key] = value.strip('"')
    return {'os': release.get('PRETTY_NAME','unavailable'), 'kernel': platform.release(),
            'architecture': platform.machine(), 'memory_bytes': memory(read('/proc/meminfo')),
            'live_session': 'archisobasedir=' in read('/proc/cmdline'),
            'tuning': 'No activation performed. Inspect zram with elto diagnostics.',
            'boundary': 'Read-only report. Package presence is not runtime verification.'}


def diagnostics():
    return {'status': status(),
            'root_mount': command(['findmnt','--json','--target','/','--output','TARGET,SOURCE,FSTYPE,OPTIONS']),
            'swap': command(['swapon','--show','--bytes','--output','NAME,TYPE,SIZE,USED,PRIO']),
            'zram': command(['zramctl','--output','NAME,ALGORITHM,DISKSIZE,DATA,COMPR,TOTAL']),
            'failed_services': command(['systemctl','--failed','--no-pager','--plain']),
            'network': command(['nmcli','-t','-f','STATE,CONNECTIVITY','general']),
            'audio': command(['wpctl','status']),
            'kernel_packages': {name: command(['pacman','-Q',name]) for name in ('linux','linux-lts','linux-firmware','mkinitcpio-archiso')}}


def hardware():
    return {'pci': command(['lspci','-k']), 'usb': command(['lsusb']),
            'boundary': 'Detection only. No driver install, removal, firmware update or tuning.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('section',choices=['status','diagnostics','hardware'])
    parser.add_argument('--json',action='store_true',help='Machine-readable JSON (also the default format)')
    args = parser.parse_args()
    data = {'status':status,'diagnostics':diagnostics,'hardware':hardware}[args.section]()
    print(json.dumps(data,indent=2,ensure_ascii=False))


if __name__=='__main__':
    main()
