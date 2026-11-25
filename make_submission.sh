#!/bin/sh
# Build the elearn submission archive: report.pdf + ca2/ at the root of the zip.
# Takes only files tracked by git under ca2/ (so out/, Makefile, libca2.*, .vci and long
# .elog files are left out by .gitignore), minus per-user IDE state.
set -e
cd "$(dirname "$0")"
ZIP=CA2_810103468_810103561.zip
rm -f "$ZIP"
(cd report && zip -q "../$ZIP" report.pdf)
git ls-files ca2 | grep -v '\.qtenvrc$' | zip -q "$ZIP" -@
unzip -l "$ZIP" | tail -1
