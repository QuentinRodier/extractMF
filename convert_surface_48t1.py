#!/usr/bin/env python3

import matplotlib as mpl
mpl.use('Agg')
import epygram
import numpy as np
epygram.init_env()


def fa2lfi(fa_file, lfi_file):
	#Pour gerer les string, besoin d'une geometrie (attribut grid) pour la lecture dans MNH
	class empty(): pass
	geom = empty()
	geom.position_on_horizontal_grid = 'center'
	vcoord = empty()
	vcoord.position_on_grid = 'mass'
	geom.vcoordinate = vcoord

	#ouverture du fichier FA AROME surface (INPUT)
	r=epygram.formats.resource(fa_file, 'r')

	#Ouverture du fichier LFI en OUTPUT
	o=epygram.formats.resource(lfi_file, 'w', fmt='LFI')

	#Liste variables ne pas lire
	not_to_read=['_FBUF_SIZE','_FBUF_DIM1','_FBUF_DIM2','_FBUF_NAME','_FBUF_TYPE','_FBUF_MASK',
                     'DTCUR','LONOR','LATOR','DTEXP%TDATE','DTEXP%TIME',
		     'LONORI','LATORI','RPK', 'IMAX','JMAX', 'XX', 'YY', 'DX', 'DY','LON0','LAT0'] #Variables incompatibles avec des variables de base déjà dans le LFI (ex: IMAX)
	print(r.listfields())
	for fid in r.listfields():
		
		#Test si la variable est à lire
		if(not fid[4:] in not_to_read):
			f=r.readfield(fid)
		
			if not hasattr(f, 'geometry'): #  Evite d'ecraser l'attribue geometry (correct dans les champs 3D, 2D...)  
			    f.geometry = geom
		    
			if "H2DField" in str(type(f)):
			    f.select_subzone('CI')
			    data=f.getdata() # data is numpy.ma.MaskedArray
			    npdata = np.ma.masked_array(np.zeros((data.shape[0]+2,data.shape[1]+2)))
			    mask = np.ones((data.shape[0]+2,data.shape[1]+2), dtype=bool)
			    npdata[1:-1,1:-1]=data
			    npdata[0,1:-1]=data[0,:]
			    npdata[-1,1:-1]=data[-1,:]
			    npdata[1:-1,0]=data[:,0]
			    npdata[1:-1,-1]=data[:,-1]
			    npdata[0,0]=data[0,0]
			    npdata[0,-1]=data[0,-1]
			    npdata[-1,0]=data[-1,0]
			    npdata[-1,-1]=data[-1,-1]
			    
			    # Compaction of FA since cycl48 bypass
			    npdata[npdata > 1E+20] = 1E+20
			    
			    f.geometry.grid['LAMzone'] = 'CIE' #The CI zone of AROME is the CIE zone of MNH
			    f.geometry.dimensions.update(dict(X=f.geometry.dimensions['X']+2, Y=f.geometry.dimensions['Y']+2)) #no extension zone in left and bottom
			    f.fid['LFI']=(f.fid['FA'][4:], 0)
			    f.setdata(npdata)
			elif 'MiscField' in str(type(f)):
			   if (fid[4:6] == 'L_' or fid[4:] == 'COVER_LIST') and len(f.data.shape) > 0:
			      if f.data.shape[0] == 160 or f.data.shape[0] == 4584:
			          data = f.getdata()
			          eighth_size = data[::8]
			          f.setdata(eighth_size)
			   f.fid['LFI']=(f.fid['FA'][4:], None)
			else:
			    f.fid['LFI']=(f.fid['FA'][4:], None)	
		
			f.comment=''
			o.writefield(f)
	o.close()

if __name__ == "__main__":
	import argparse
	parser = argparse.ArgumentParser(description='FA to LFI surface converter for Meso-NH')
	value = argparse.ArgumentParser()
	parser.add_argument('FA_file', metavar='FA_file', type=str, help="Name of the FA file to process")
	parser.add_argument('LFI_file', metavar='LFI_file', type=str, help="Name of the LFI file to create")
	args = parser.parse_args()
	fa2lfi(args.FA_file, args.LFI_file)

