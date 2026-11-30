"""Append a matching, editable thank-you slide without rebuilding earlier slides."""
import argparse
from pathlib import Path
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.build_presentation import NAVY, BLUE, WHITE, shape, text, connector


def add_ending(prs):
    slide = prs.slides.add_slide(prs.slides[-1].slide_layout)
    for placeholder in list(slide.shapes):
        slide.shapes._spTree.remove(placeholder._element)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string(NAVY)
    width = prs.slide_width / 914400
    text(slide, .75, .65, width-1.5, .3, 'GENIE VINA  /  TEAM G04', 12, '74D6DA', True)
    shape(slide, width/2-.45, 1.88, .9, .055, BLUE, rounded=False)
    text(slide, .75, 2.4, width-1.5, 1.0, 'Thank you', 54, WHITE, True, PP_ALIGN.CENTER)
    text(slide, .75, 3.65, width-1.5, .5, 'Questions & discussion', 25, '74D6DA', False, PP_ALIGN.CENTER)
    text(slide, .75, 4.55, width-1.5, .65,
         'Service Operations Metrics API\nConnext GNOM · Estimator + Studio', 16, 'D2DFEF', False, PP_ALIGN.CENTER)
    connector(slide, 2.55, 6.2, width-2.55, 6.2, '36506E', arrow=False, width=1)
    text(slide, .75, 6.67, width-1.5, .3, 'G04  /  GENIE VINA  /  KITS 2026',
         11, 'D2DFEF', False, PP_ALIGN.CENTER)
    notes = slide.notes_slide.notes_text_frame
    if notes is not None:
        notes.text = (
            'Thank the audience and invite questions. '
            'Suggested Vietnamese closing: Nhóm em cảm ơn thầy/cô và các bạn đã lắng nghe. '
            'Nhóm em xin nhận câu hỏi và góp ý. Pause and let the audience respond.'
        )
    return slide


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', nargs='?', default=str(ROOT/'docs/Service-Operations-Metrics-API.pptx'))
    args=parser.parse_args()
    path=Path(args.path)
    prs=Presentation(path)
    if any(s.has_text_frame and s.text.strip()=='Thank you' for s in prs.slides[-1].shapes):
        print('The final slide already says Thank you; no changes made.')
        return
    originals=[slide._element.xml for slide in prs.slides]
    add_ending(prs)
    prs.save(path)
    reopened=Presentation(path)
    assert len(reopened.slides)==len(originals)+1
    assert [reopened.slides[i]._element.xml for i in range(len(originals))]==originals
    assert any(s.has_text_frame and s.text=='Thank you' for s in reopened.slides[-1].shapes)
    for item in reopened.slides[-1].shapes:
        assert item.left>=0 and item.top>=0
        assert item.left+item.width<=reopened.slide_width
        assert item.top+item.height<=reopened.slide_height
    print(f'Added ending slide: {path.name}; {len(originals)} → {len(reopened.slides)} slides. Earlier slide XML unchanged.')


if __name__=='__main__':
    main()
