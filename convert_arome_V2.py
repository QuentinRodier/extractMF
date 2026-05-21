#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#Version 0 : Q.Rodier - Reproduction equivalente de Epygram v143dev (2020)
#Version 1 : Q.Rodier - Avec zoom sur domaine choisi (02/2021)
#Version 2 : Q.Rodier - Portage sur Epygram v148 (02/2021)

import epygram

#  Initialisation environnement epygram
epygram.init_env()

def fa2grib(fa_file, grib_file, Lzoom=0):
    #  Ouverture du fichier FA (INPUT)
    FAfile = epygram.formats.resource(fa_file, 'r')

    #  Nombre de niveaux verticaux
    kmax = len(FAfile.geometry.vcoordinate.levels)
    
    #  Ouverture du GRIB en sortie 
    GRIB = epygram.formats.resource(grib_file, 'w', fmt='GRIB')    
    
    #  Lecture des champs 2D et 3D (sauf le vent qui a un traitement specifique)
    LIST_OF_FIELDS = [u'S' + str(k).zfill(3) + u'TEMPERATURE' for k in range(1, kmax + 1)]
    LIST_OF_FIELDS.extend([u'S' + str(k).zfill(3) + u'WIND.U.PHYS' for k in range(1, kmax + 1)])
    LIST_OF_FIELDS.extend([u'S' + str(k).zfill(3) + u'WIND.V.PHYS' for k in range(1, kmax + 1)])
    LIST_OF_FIELDS.extend([u'S' + str(k).zfill(3) + u'TKE' for k in range(1, kmax + 1)])
    LIST_OF_FIELDS.extend([u'S' + str(k).zfill(3) + u'GRAUPEL' for k in range(1, kmax + 1)])
    LIST_OF_FIELDS.extend([u'S' + str(k).zfill(3) + u'RAIN' for k in range(1, kmax + 1)])
    LIST_OF_FIELDS.extend([u'S' + str(k).zfill(3) + u'SNOW' for k in range(1, kmax + 1)])
    LIST_OF_FIELDS.extend([u'S' + str(k).zfill(3) + u'ICE_CRYSTAL' for k in range(1, kmax + 1)])
    LIST_OF_FIELDS.extend([u'S' + str(k).zfill(3) + u'CLOUD_WATER' for k in range(1, kmax + 1)])
    LIST_OF_FIELDS.extend([u'S' + str(k).zfill(3) + u'HUMI.SPECIFI' for k in range(1, kmax + 1)])
    LIST_OF_FIELDS.extend([u'SPECSURFGEOPOTEN', u'SURFPRESSION', u'SURFIND.TERREMER'])

    #  Options conversion en GRIB
    options = {}
    options['jScansPositively'] = 1
    options['bitsPerValue'] = 30    

    #  Zooming
    if Lzoom != 0:
      lon_min, lat_min, lon_max, lat_max = Lzoom
      imax, jmax = (int(i + 1) for i in FAfile.geometry.select_subzone('CI').ll2ij(lon_max, lat_max))
      imin, jmin = (int(i + 1) for i in FAfile.geometry.select_subzone('CI').ll2ij(lon_min, lat_min))
      print([imin, imax, jmin, jmax])
      print([lon_min, lat_min, lon_max, lat_max])
    for fid in LIST_OF_FIELDS:
        f = FAfile.readfield(fid)
        if f.spectral:
            f.sp2gp()
        f.select_subzone('CI')
        for k in f.geometry.dimensions.keys():
            f.geometry.dimensions[k] = int(f.geometry.dimensions[k])
        if Lzoom != 0:
          f = f.extract_subarray(imin, imax, jmin, jmax)
        GRIB.writefield(f,other_GRIB_options=options)

    #  Fermeture des fichiers
    FAfile.close()
    GRIB.close()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description='FA to GRIB converter for Meso-NH')
    value = argparse.ArgumentParser()
    parser.add_argument('FA_file', metavar='FA_file', type=str, help="Name of the FA file to process")
    parser.add_argument('GRIB_file', metavar='GRIB_file', type=str, help="Name of the GRIB file to create")
    parser.add_argument('--zoom', dest='Zooming', metavar='Zooming', type=float, nargs="+", default=0, help="lon_min, lat_min, lon_max, lat_max, default: no zooming")
    args = parser.parse_args()
    fa2grib(args.FA_file, args.GRIB_file, args.Zooming)

