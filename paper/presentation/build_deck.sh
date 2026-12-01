set -e; SK=/sessions/happy-vigilant-pasteur/mnt/.claude/skills/pptx; cd /tmp/ppt_in
rm -rf un && python3 -c "import zipfile; zipfile.ZipFile('orig.pptx').extractall('un')" && find un -type l -delete
python3 $SK/scripts/add_slide.py un/ slide7.xml --after slide5.xml >/dev/null && python3 $SK/scripts/add_slide.py un/ slide9.xml --after slide9.xml >/dev/null
python3 edit.py && python3 $SK/scripts/clean.py un/ >/dev/null && (cd un && rm -f ../new.pptx && zip -Xqr ../new.pptx .)
python3 $SK/scripts/office/validate.py new.pptx --original orig.pptx 2>&1 | tail -1
rm -f n-*.jpg new.pdf; timeout 160 python3 $SK/scripts/office/soffice.py --headless --convert-to pdf new.pptx >/dev/null 2>&1; pdfinfo new.pdf | grep Pages; pdftoppm -jpeg -r 80 new.pdf n
