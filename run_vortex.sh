#!/bin/sh
#SBATCH -J extraction_AROMEOM
#SBATCH -N 1
#SBATCH -n 10
#SBATCH -o vortex_%j.out
#SBATCH -e vortex_%j.out
#SBATCH -t 00:45:00

# Usage:
#   sbatch -p transfert run_vortex.sh get_fa_all      # Fetch files via VORTEX
#   sbatch run_vortex.sh convertFA_all        # Convert FA to GRIB2
#
# Partition override: sbatch -p <partition> run_vortex.sh <action>

source ~/virtualenvs/extractMF/bin/activate
#. /home/cnrm_other/ge/mrmh/rodierq/SAVE/mesonh/DIREXTRACT/epygram_profile

ACTION=${1:-convertFA_all}
python3 recup_parall.py "$ACTION"
