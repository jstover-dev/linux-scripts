#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# Dependencies:
# python-rarfile

import os
import re
import zlib

import rarfile

from errno import EACCES, EPERM, ENOENT
from mimetypes import MimeTypes

config = {
    'incoming_dir': '/data/download/TV/',
    'check_sfv': True
}

RE_PART1 = re.compile('\.part0*1$')
RE_PARTX = re.compile('\.part\d+$')
RE_MIMETYPE = re.compile('.*(x-)?rar$')

UNRAR_ARGS = []

def find_rars(path, verify=True):
    mime = MimeTypes()
    for path, dirs, files in os.walk(path):
        for f in files:
            fname, ext = os.path.splitext(f)
            if ext.lower() != ".rar":
                continue            
            
            # Only yield the first of a multipart set    
            if RE_PARTX.search(fname):
                if RE_PART1.search(fname):
                    fname = RE_PART1.sub('', fname)
                else:
                    continue

            # Check Mimetype
            mtype, _ = mime.guess_type(f)
            if not RE_MIMETYPE.search(mtype):
                continue

            # Make paths to the rar/sfv files
            rarfile = os.path.join(path, f)
            sfvfile = os.path.join(path, fname+'.sfv')
            sfvfile = None if not os.path.exists(sfvfile) else sfvfile
       
           
            print(("\n"+"="*79+"\n{0}\n"+"="*79).format(f))
                 
            # Check sfv file
            if sfvfile and verify and not sfv_check(sfvfile):
                continue
                
            yield (rarfile, fname, path)

        

#https://github.com/Bilge/SFV-Check/blob/master/python/sfvcheck.py
def sfv_check(sfv_file):

    failed = []

    sfv_dir = os.path.dirname(sfv_file)
    
    try:
        sfv = open(sfv_file)
    except (IOError,OSError) as e:
        if e.errno == ENOENT:
            print("SFV file not found: {0}".format(os.path.basename(sfv_file)))
            return True
        else:
            raise
   
    print("SFV file found: {0}".format(os.path.basename(sfv_file)))
    
    for line in sfv:

        # ignore comments
        if line.startswith(";"):
            continue

        # read file name and crc line, construct full path
        fn, _, crc = line.strip().rpartition(' ')
        fp = os.path.join(sfv_dir, fn)

        # fail if file doesn't exist
        if not os.path.exists(fp):
            failed += [fp] 
            continue

        # fail if crc32 doesn't match
        if not crc32_verify(fp, crc, verbose=True):
            failed += [fp]
            continue

    # success if there is nothing in the failed list    
    success = len(failed)==0

    if success:
        print("SFV OK.")
    else:
        print("SFV Failed.")
    
    return success



def crc32_verify(file, crc32, verbose=False):

    with open(file, 'rb') as f:
        file_crc = zlib.crc32(f.read()) & 0xFFFFFFFF

    try:
        # Assume the CRC32 values are 8-character strings
        crc_ok = crc32.lower() == format(file_crc, '08x').lower()
    except AttributeError:
        # Fall back to an int comparison
        crc_ok = crc32 == file_crc

    if verbose:
        if crc_ok:
            print("CRC32 | OK | {0} | {1}".format(crc32, file)) 
        else:
            print("CRC32 | Failed | {0} | {1} ({2})".format(crc32, file, file_crc))

    return crc_ok




def extract(file, outpath):

    try:
        rar = rarfile.RarFile(file)
    except IOError as e:
        print("UNRAR | Error opening file | {0}".format(file))
        print(e)
        return

    for f in rar.infolist():
        fpath = os.path.join(outpath, f.filename)

        print("UNRAR | Extracting...")
        # if the compressed file already exists, has matching size and crc values, then skip unpacking
        if os.path.exists(fpath):
            if os.path.getsize(fpath) == f.file_size:
                if crc32_verify(fpath, f.CRC, verbose=True):
                    print("UNRAR | Skipping (Exists) | {0}".format(fpath))
                    continue
        
        print("UNRAR | EXTRACT | {0} to {1}".format(f.filename, outpath))

    #rar.extractall(path)
    


if __name__ == '__main__':

    rarfile.PATH_SEP = os.sep

    for rar, name, path in find_rars(config['incoming_dir'], config['check_sfv']):
        print("<%s>"%name)
        extract(rar, path)
        
        #rf = RarFile(rar)
        #for f in rf.infolist():
        #    print f.filename, f.file_size

        print("==============================================================================================")
        print("\n")
    
