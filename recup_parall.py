#! /usr/bin/python3
# coding: utf-8

import os
import argparse
from multiprocessing import Pool

from namelist_vortex import get_config, user_list_of_files
from convert_AROMEOM_vortex import get_one_file_OM


def build_filename(desc):
    model, domain, date_str, term, vconf = desc
    return f'{model}.{domain}.{date_str}.{term}'


def get_fa_all(desc):
    try:
        return get_one_file_OM(*desc)
    except Exception as e:
        print(f'  FAIL [{desc}]: {e}')
        return None


def convertFA_all(desc):
    try:
        from convert_arome_V2 import fa2grib
        name_out = build_filename(desc)
        model = desc[0]
        config = get_config()
        if 'arome' in model:
            zoom = config.zoom if config.zoom is not None else 0
            fa2grib(fa_file=f'{name_out}.fa', grib_file=name_out, Lzoom=zoom)
            return f'{name_out} OK'
        elif 'surfex' in model:
            from convert_surface_48t1 import fa2lfi
            fa2lfi(fa_file=f'{name_out}.fa', lfi_file=f'{name_out}.lfi')
            return f'{name_out} OK'
        else:
            return f'{name_out}: unknown model'
    except Exception as e:
        print(f'  FAIL [{desc}]: {e}')
        return None


ACTIONS = {
    'get_fa_all': get_fa_all,
    'convertFA_all': convertFA_all,
}


def main():
    parser = argparse.ArgumentParser(description='AROME OutreMer parallel pipeline')
    parser.add_argument('action', choices=list(ACTIONS.keys()),
                        help='Action to perform')
    parser.add_argument('-n', '--workers', type=int, default=None,
                        help='Number of parallel workers (default: auto)')
    args = parser.parse_args()

    file_list = user_list_of_files()
    if not file_list:
        print('No files to process — check namelist_vortex.py configuration')
        return

    n_workers = args.workers
    if n_workers is None:
        n_workers = int(os.environ.get('SLURM_CPUS_PER_TASK', os.cpu_count() or 4))

    print(f'Processing {len(file_list)} file(s) with {n_workers} worker(s)...')

    func = ACTIONS[args.action]
    with Pool(n_workers) as pool:
        results = pool.map(func, file_list)

    n_ok = sum(1 for r in results if r is not None)
    print(f'Done: {n_ok}/{len(file_list)} succeeded')


if __name__ == '__main__':
    main()
