#!/usr/bin/env python
# SPDX-FileCopyrightText: Copyright 2026 Nathan Willis
#
# SPDX-License-Identifier: BSD-2-Clause
"""SVG illustration-building script for the opentype-shaping-documents set.

   This build script expects all of the necessary information to be in the
   YAML configuration file passed as an argument. In addition, the path to
   the font file must exist, because no processing can proceed if the font file
   cannot be found.

   *** not true anymore ***
   It expects an environment variable named DOCROOT to point to the top-level
   directory of the document set.

   I think there are three options:
       - the overall build defines a DOCROOT for the project
       - the Makefile defines a DOCROOT
       - some special run of the script calls its own docroot

   In the common case, I would expect that the Makefile ALLOWS a custom docroot,
   but that by DEFAULT, it is configured to say "use the build-configuration's DOCROOT".

   :. DOCROOT should be defined in the project conf.py, not in illustrations/__init__.py
       ... UNLESS there is already a SPhinx project "docroot" variable of some kind
           - There is a "source directory" (named? source_directory?)
             -- No. It's the SOURCEDIR variable used inside the Makefile sphinx-build target.

           So maybe we don't need fontdir but do need outputdir?

   - Docroot becomes `dirbase` in the Illustration class, and is used to build Paths
     to search for / load font files and file-reference keys (e.g., `right-arrow.svg`)

   - currently, Illustration.write() does not let you choose where output goes. That's probably
     bad.
     - In a Makefile run, we can grab the CWD from the yaml_descriptor file path.
       - good because we generally EXPECT the output to be saved into the same directory
         as the YAML
     - if we made it an argument, it could be useful for testing
   ***                  ***

   The rest of the build system expects the path to the YAML configuration file
   to be beneath `docroot`, because the complete illustrations get incorporated
   inline into the generated output files.

   However, it is possible to pass a different YAML configuration-file location
   to the script (for example, for testing purposed).

   This build script is called by the project Makefile for each YAML configuration
   file in the document set.

   Arguments:
       --docroot (default = ".") - the root directory of the documentation set

       --yaml-descriptor - the YAML describing the image. This is expected to be a file-like object

       --custom-name (default = None) - optional; a custom name to apply to the output file. By default,
                                        the name will be derived from the yaml-descriptor

       --override-font (default = None) - optional; specify a binary font file to be used to generate
                                          the glyph components in the illustration, overriding whatever
                                          font file is referenced in the YAML descriptor. This can be
                                          useful for comparing alternative fonts.

       --apply-css-classes (default) - boolean indicating whether or not CSS classes should be assigned
       --no-apply-css-classes          to the glyph-level elements in the SVG output

       --prepend-element-ids (default) - boolean indicating whether or not the SVG output saved to files
       --no-prepend-element-ids          should have unique prefixes added to every `id` attribute.

       --write-intermediate-files              - boolean indicating whether or not the intermediate
       --no-write-intermediate-files (default)   glyph-component images should be saved as output. If
                                                 true, these intermediate files will be saved under
                                                 filenames corresponding to the component names as listed
                                                 in the YAML descriptor, with the filename extension `.svg.in`

       --write-final-files (default) - boolean indicating whether or not the final, composited output
       --no-write-final-files          files should be saved.
"""
import sys

from pathlib import Path

import _ext.illustrations as ill


def main(docroot, yaml_descriptor, output_dir=None, custom_name=None, override_font=None, apply_css_classes=True, prepend_element_ids=True, write_intermediate_files=False, write_final_files=True):

    # Test if docroot exists / is a valid path
    if not Path(docroot).exists():
        raise OSError(f'The docroot argument "{docroot}" could not be located.')
    else:
        docrootpath = Path(docroot)
        docrootpath = docrootpath.resolve()
    
    # Test if yaml_descriptor exists
    if not Path(yaml_descriptor).exists():
        raise OSError(f'The YAML descriptor argument "{yaml_descriptor}" could not be located.')
    else:
        yamlpath = Path(yaml_descriptor)
        yamlpath = yamlpath.resolve()

    # If an output_dir was provided, test if it exists
    if output_dir:
        if not Path(output_dir).exists():
            raise OSError(f'The output directory argument "{output_dir}" could not be located.')
        else:
            print(f'Custom output directory requested; will write output files to {output_dir}.', file=sys.stderr)
    else:
        output_dir = Path(yaml_descriptor).parent
        print(f'No custom output directory requested; will write output files to {output_dir} alongside {yaml_descriptor}.', file=sys.stderr)

    outputpath = Path(output_dir)
    outputpath = outputpath.resolve()
            
            
    # Instantiate the illustration from its YAML definition
    print(f'Working from document root {docrootpath}, loading illustration definition {yamlpath} ...', file=sys.stderr)
    illustration = ill.Illustration(docrootpath, yamlpath)

    
    # If an override font was requested, test if it exists
    if override_font:
        print(f'Override font requested...')
        if not Path(override_font).exists():
            raise OSError(f'The override-font argument "{override_font}" could not be located.')
        else:
            print(f'Will build glyphs with override font "{override_font}".')
            illustration.set_font(override_font)

    # Handle any custom-name request
    if custom_name:
        print(f'Setting custom illustration name: {custom_name}...', file=sys.stderr, end="")
        illustration.set_name(custom_name)
        print(f' done.', file=sys.stderr)

    # Build the illustration object. Any problems in the YAML definition will be raised as errors
    # by the Illustration.build() method here.
    print(f'Building illustration {illustration.name} from definition...', file=sys.stderr, end="")
    illustration.build()
    print(f' done.', file=sys.stderr)

    # Assign CSS classes to the SVG glyph elements, unless that was deactivated by CLI argument
    if apply_css_classes:
        print(f'Applying CSS classes to illustration elements...', file=sys.stderr, end="")
        illustration.apply_css_classes()
        print(f' done.', file=sys.stderr)

    # Write out the *.svg.in intermediate files, if that was requested by CLI argument, and
    # write out the final *.svg file, unless that was deactivated by CLI argument
    if write_intermediate_files:
        print(f'Will save intermediate files to disk.', file=sys.stderr)
        illustration.build_intermediates = True
        if write_final_files:
            print(f'Writing illustration file...', file=sys.stderr, end="")
            print(f'Value of prepend_element_ids = {prepend_element_ids} ...', file=sys.stderr)
            illustration.write(output_dir=outputpath, prepend_elementIDs=prepend_element_ids) # add output_dir 
            print(f' done.', file=sys.stderr)
    else:
        if write_final_files:
            print(f'Writing illustration file...', file=sys.stderr, end="")
            print(f'Value of prepend_element_ids = {type(prepend_element_ids)}:{prepend_element_ids} ...', file=sys.stderr)
            illustration.write(output_dir=outputpath, prepend_elementIDs=prepend_element_ids)
            print(f' done.', file=sys.stderr)

    # Success
    return 0


if __name__ == '__main__':
    import argparse

    ap = argparse.ArgumentParser(prog="build_svg.py")
    ap.add_argument("--docroot", default=".") #replace default "." with Pathlib's cwd() function?
    ap.add_argument("--yaml-descriptor", required=True)
    ap.add_argument("--output-dir", default=None)
    ap.add_argument("--custom-name", default=None)
    ap.add_argument("--override-font", default=None)
    ap.add_argument("--apply-css-classes", default=True, action=argparse.BooleanOptionalAction)
    ap.add_argument("--prepend-element-ids", default=True, action=argparse.BooleanOptionalAction)
    ap.add_argument("--write-intermediate-files", default=False, action=argparse.BooleanOptionalAction)
    ap.add_argument("--write-final-files", default=True, action=argparse.BooleanOptionalAction)
    
    args = ap.parse_args()

    main(args.docroot,
         args.yaml_descriptor,
         args.output_dir,
         args.custom_name,
         args.override_font,
         args.apply_css_classes,
         args.prepend_element_ids,
         args.write_intermediate_files,
         args.write_final_files)
