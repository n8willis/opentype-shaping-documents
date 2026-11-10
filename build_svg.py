#!/usr/bin/python3
# SPDX-FileCopyrightText: Copyright 2026 Nathan Willis
#
# SPDX-License-Identifier: BSD-2-Clause
"""SVG illustration-building script for the opentype-shaping-documents set.

   This build script expects all of the necessary information to be in the
   YAML configuration file passed as an argument. In addition, the path to
   the font file must exist, because no processing can proceed if the font file
   cannot be found.


   The rest of the build system expects the path to the YAML configuration file
   to be beneath `docroot`, because the complete illustrations get incorporated
   inline into the generated output files.

   However, it is possible to pass a different YAML configuration-file location
   to the script (for example, for testing purposed).

   This build script is called by the project Makefile for each YAML configuration
   file in the document set.

   Arguments:
       docroot (default = ".") - the root directory of the documentation set
       fontdir (default="images/example-fonts/")  - the directory where fonts are located, relative to `docroot`
       yaml_descriptor - the YAML describing the image. This is expected to be a file-like object
       custom_name (default=None) - optional; a custom name to apply to the output file. By default, the name will
                                    be derived from the yaml-descriptor
       apply_css_classes (default=True) - boolean indicating whether or not CSS classes should be assigned to the
                                    glyph-level elements in the SVG output
       write_intermediate_files (default=False) - boolean indicating whether or not the intermediate glyph-component
                                    images should be saved as output. If `True`, these intermediate files will be
                                    saved under filenames corresponding to the component names as listed in the YAML
                                    descriptor, with the filename extension `.svg.in`
       write_final_files (default=True) - boolean indicating whether or not the final, composited output files should
                                    be saved
"""
import sys

from pathlib import Path

import _ext.illustrations as ill


def main(docroot, fontdir, yaml_descriptor, custom_name=None, apply_css_classes=True, write_intermediate_files=False, write_final_files=True):

    # test if docroot exists / is a valid path
    p = Path(docroot)
    if not p.exists():
        raise OSError(f'The docroot argument `{docroot}` could not be located.')

    # test if yaml_descriptor is a full path?
    # if yes, test if yaml_descriptor exists
    
    # if no, test if `docroot / yaml_descriptor` exists

    print(f'Working from document root {docroot}, loading illustration definition {yaml_descriptor} ...', file=sys.stderr)
    illustration = ill.Illustration(docroot, docroot + yaml_descriptor)

    if custom_name:
        print(f'Setting custom illustration name: {custom_name}', file=sys.stderr)
        illustration.set_name(custom_name)
        
    print(f'Building illustration {illustration.name}', file=sys.stderr)
    illustration.build()
    
    if apply_css_classes:
        print(f'Applying CSS classes to illustration elements...', file=sys.stderr)
        illustration.apply_css_classes()

    if write_intermediate_files:
        print(f'Will save intermediate files to disk...', file=sys.stderr)
        illustration.build_intermediates = True
        if write_final_files:
            print(f'Writing illustration file...', file=sys.stderr)
            illustration.write()
    else:
        if write_final_files:
            print(f'Writing illustration file...', file=sys.stderr)
            illustration.write()
                                    
#DOCROOT = "/home/nate/code/opentype-shaping-documents/" #make argument
#FONTDIR = illustrations.FONTDIR                         #make argument
#print(f'Test: DOCROOT = {DOCROOT}', file=sys.stderr)    #put behind debug flag?
#print(f'Test: FONTDIR = {FONTDIR}', file=sys.stderr)    #put behind debug flag? ## Do we actually NEED this??
#ill = illustrations.Illustration(DOCROOT, DOCROOT + '/images/bengali/bengali-ccmp.yaml') #make filename an argument
#ill.set_name("bengali-test")                            #not needed in production, make a debugging option?
#ill.build()                                             #do always?
#ill.apply_css_classes()                                 #make option?
#ill.write()                                             #do always?
                                                        #add write-intermediate-files option?
                                                        

if __name__ == '__main__':
    import argparse

    ap = argparse.ArgumentParser(prog="build_svg.py")
    ap.add_argument("--docroot", default=".") #replace with Pathlib get-cwd function
    ap.add_argument("--fontdir", default="images/example-fonts/")  # is this still needed?
    ap.add_argument("--yaml_descriptor")
    ap.add_argument("--custom_name", default=None)
    ap.add_argument("--apply_css_classes", default=True)
    ap.add_argument("--write_intermediate_files", default=False)
    ap.add_argument("--write_final_files", default=True)
    args = ap.parse_args()

    main(args.docroot,
         args.fontdir,
         args.yaml_descriptor,
         args.custom_name,
         args.apply_css_classes,
         args.write_intermediate_files,
         args.write_final_files)
