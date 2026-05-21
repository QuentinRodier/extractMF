#! /usr/bin/python3
# coding: utf-8

import vortex
from vortex import toolbox
import epygram
from datetime import datetime

epygram.init_env()


def get_one_file_OM(model, domain, dateSTR, term, vconf):
    name_out = model + '.' + domain + '.' + dateSTR + '.' + str(term)
    date = datetime(int(dateSTR[0:4]), int(dateSTR[4:6]),
                    int(dateSTR[6:8]), int(dateSTR[8:10]))
    fp = {'experiment': 'oper',
          'kind': 'historic',
          'block': 'forecast',
          'date': date,
          'term': term,
          'geometry': domain,
          'local': name_out + '.fa',
          'cutoff': 'prod',
          'vapp': 'arome',
          'model': model,
          'vconf': vconf,
          }
    print(fp)
    fcref = toolbox.input(**fp)[0]
    fcref.get()
    return name_out


if __name__ == "__main__":
    import argparse
    from convert_arome_V2 import fa2grib

    parser = argparse.ArgumentParser(description='Extract AROME OutreMer procedures')
    parser.add_argument('model', type=str,
                        help="arome or surfex")
    parser.add_argument('domain', type=str,
                        help="AROME domain (guyane, indien, caledonie, caraibes, polynesie)")
    parser.add_argument('dateSTR', type=str,
                        help="Date of the run YYYYMMDDHH")
    parser.add_argument('term', type=str,
                        help="Forecast term (integer)")
    parser.add_argument('term', type=str,
                        help="vconf (2e dossier apres vortex dans le tree sur hendrix ")

    args = parser.parse_args()

    name_out = get_one_file_OM(args.model, args.domain, args.dateSTR, args.term, args.vconf)
    fa2grib(fa_file=name_out + '.fa', grib_file=name_out)
