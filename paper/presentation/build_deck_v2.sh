# v2 (14 slides, college brief). Input: the v1 12-slide deck. Set SK to the pptx skill folder before re-running.
set -e; SK=/path/to/pptx/skill; HERE=$(cd "$(dirname "$0")" && pwd); T=/tmp/deck_v2; rm -rf $T && mkdir -p $T && cd $T
python3 -c "import zipfile,sys; zipfile.ZipFile(sys.argv[1]).extractall('un')" "$HERE/TriageIngest_Presentation_v1_12slides.pptx"
python3 $SK/scripts/add_slide.py un/ slide11.xml --after slide7.xml   # -> slide13: "How TriageIngest fills each gap"
python3 $SK/scripts/add_slide.py un/ slide1.xml --after slide10.xml   # -> slide14: Thank You
python3 "$HERE/edit_deck_v2.py" un "$HERE/../facts.json" && python3 $SK/scripts/clean.py un/
(cd un && rm -f ../new.pptx && zip -Xqr ../new.pptx .)
python3 $SK/scripts/office/validate.py new.pptx --original "$HERE/TriageIngest_Presentation_v1_12slides.pptx"
