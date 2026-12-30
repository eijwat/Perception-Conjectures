#!/bin/sh
# manuscript.md から docx と pdf を作る(pandoc と LibreOffice が要る)
cd "$(dirname "$0")" && pandoc manuscript.md -o manuscript.docx && soffice --headless --convert-to pdf manuscript.docx >/dev/null
