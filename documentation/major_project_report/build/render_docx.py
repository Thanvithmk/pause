"""NHCE-formatted DOCX renderer for the PAUSE Phase-II report."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor, Twips

NAVY = RGBColor(0x1B, 0x3A, 0x4B)
BLACK = RGBColor(0x11, 0x11, 0x11)


def _set_run_font(run, name, size, bold=False, italic=False, color=None):
    run.bold = bold
    run.italic = italic
    run.font.name = name
    run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)


def _set_paragraph_format(paragraph, before=0, after=8, line=1.5, align="justify",
                          left=0, first=0, keep_next=False):
    fmt = paragraph.paragraph_format
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing = line
    fmt.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    align_map = {
        "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
    }
    paragraph.alignment = align_map[align]
    if left:
        fmt.left_indent = Inches(left)
    if first:
        fmt.first_line_indent = Inches(first)
    if keep_next:
        fmt.keep_together = True
        fmt.keep_with_next = True


def _shade_cell(cell, hex_color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def _set_cell_border(cell):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:color"), "1B3A4B")
        tcBorders.append(element)
    tcPr.append(tcBorders)


def _prevent_row_split(row):
    tr = row._tr
    trPr = tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    trPr.append(cant)


def _page_field(paragraph):
    run = paragraph.add_run()
    _set_run_font(run, "Times New Roman", 10)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(separate)
    run._r.append(end)


def _configure_section(section, start=None, fmt=None):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(1.0)
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.header_distance = Cm(0.6)
    section.footer_distance = Cm(0.5)
    section.different_first_page_header_footer = False
    if start is not None and fmt is not None:
        sectPr = section._sectPr
        existing = sectPr.find(qn("w:pgNumType"))
        if existing is not None:
            sectPr.remove(existing)
        pg = OxmlElement("w:pgNumType")
        pg.set(qn("w:start"), str(start))
        pg.set(qn("w:fmt"), fmt)
        sectPr.append(pg)


def _clear_paragraph(paragraph):
    p = paragraph._p
    for child in list(p):
        if child.tag == qn("w:r"):
            p.remove(child)


def _add_header(section, visible):
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    header = section.header.paragraphs[0]
    _clear_paragraph(header)
    _set_paragraph_format(header, before=0, after=0, line=1.0, align="left")
    if not visible:
        return
    usable = Inches(8.27 - 1.25 - 1.0)
    header.paragraph_format.tab_stops.add_tab_stop(usable, WD_TAB_ALIGNMENT.RIGHT)
    left = header.add_run("22AIM74-PAUSE")
    _set_run_font(left, "Times New Roman", 10, italic=True)
    right = header.add_run("\tDepartment of AIML, NHCE")
    _set_run_font(right, "Times New Roman", 10)
    # bottom border
    pPr = header._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "1B3A4B")
    pBdr.append(bottom)
    pPr.append(pBdr)


def _add_footer(section, visible):
    footer = section.footer.paragraphs[0]
    _clear_paragraph(footer)
    _set_paragraph_format(footer, before=0, after=0, line=1.0, align="center")
    if not visible:
        return
    label = footer.add_run("Page ")
    _set_run_font(label, "Times New Roman", 10)
    _page_field(footer)


def _body(doc, text, first=False, after=12, before=2):
    p = doc.add_paragraph()
    _set_paragraph_format(p, before=before, after=after, align="justify", first=0.0)
    run = p.add_run(text)
    _set_run_font(run, "Times New Roman", 12)
    return p


def _heading_chapter(doc, number, title):
    p1 = doc.add_paragraph()
    _set_paragraph_format(p1, before=0, after=2, line=1.15, align="center", keep_next=True)
    r1 = p1.add_run(number)
    _set_run_font(r1, "Times New Roman", 16, bold=True, color=NAVY)
    p2 = doc.add_paragraph()
    _set_paragraph_format(p2, before=0, after=12, line=1.15, align="center", keep_next=True)
    r2 = p2.add_run(title)
    _set_run_font(r2, "Times New Roman", 16, bold=True, color=NAVY)
    return p2


def _heading(doc, text, level):
    size = 14 if level == 2 else 12
    before = 14 if level == 2 else 10
    p = doc.add_paragraph()
    _set_paragraph_format(p, before=before, after=6, line=1.15, align="left", keep_next=True)
    run = p.add_run(text)
    _set_run_font(run, "Times New Roman", size, bold=True, color=NAVY)
    return p


def _caption(doc, text):
    p = doc.add_paragraph()
    _set_paragraph_format(p, before=4, after=10, line=1.15, align="center")
    run = p.add_run(text)
    _set_run_font(run, "Times New Roman", 11, bold=True)
    return p


def _add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.autofit = True
    table.allow_autofit = True
    for j, header in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.text = ""
        para = cell.paragraphs[0]
        _set_paragraph_format(para, before=2, after=2, line=1.0, align="center")
        run = para.add_run(str(header))
        _set_run_font(run, "Times New Roman", 10, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        _shade_cell(cell, "1B3A4B")
        _set_cell_border(cell)
    _prevent_row_split(table.rows[0])
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = table.rows[i + 1].cells[j]
            cell.text = ""
            para = cell.paragraphs[0]
            align = "left" if j == 0 else "center"
            _set_paragraph_format(para, before=1, after=1, line=1.0, align=align)
            run = para.add_run(str(value))
            _set_run_font(run, "Times New Roman", 10)
            if i % 2 == 1:
                _shade_cell(cell, "F4F7F8")
            _set_cell_border(cell)
        _prevent_row_split(table.rows[i + 1])
    doc.add_paragraph().paragraph_format.space_after = Pt(6)


def _add_equation(doc, text, number):
    p = doc.add_paragraph()
    _set_paragraph_format(p, before=6, after=6, line=1.15, align="center")
    usable = Inches(6.02)
    p.paragraph_format.tab_stops.add_tab_stop(usable, WD_TAB_ALIGNMENT.RIGHT)
    run = p.add_run(text)
    _set_run_font(run, "Times New Roman", 12, italic=True)
    num = p.add_run(f"\t({number})")
    _set_run_font(num, "Times New Roman", 12)


def _add_image(doc, path, width=6.0):
    p = doc.add_paragraph()
    _set_paragraph_format(p, before=8, after=2, line=1.0, align="center")
    run = p.add_run()
    run.add_picture(str(path), width=Inches(width))


def _center_line(doc, text, size=12, bold=False, before=0, after=2, font="Times New Roman", italic=False):
    p = doc.add_paragraph()
    _set_paragraph_format(p, before=before, after=after, line=1.15, align="center")
    run = p.add_run(text)
    _set_run_font(run, font, size, bold=bold, italic=italic)
    return p


def _bullet(doc, text):
    p = doc.add_paragraph()
    _set_paragraph_format(p, before=1, after=2, line=1.5, align="justify", left=0.3)
    run = p.add_run("•  " + text)
    _set_run_font(run, "Times New Roman", 12)


def _enable_update_fields(doc):
    settings = doc.settings.element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)


def add_front_matter(doc):
    _center_line(doc, "NEW HORIZON COLLEGE OF ENGINEERING", 14, True, before=18, after=2)
    _center_line(doc, "Bengaluru", 12, False, after=10)
    _center_line(doc, "DEPARTMENT OF ARTIFICIAL INTELLIGENCE & MACHINE LEARNING", 13, True, after=16)
    _center_line(doc, "A PROJECT WORK PHASE-II (22AIM74) REPORT", 14, True, before=8, after=10)
    _center_line(doc, "ON", 12, True, after=8)
    _center_line(doc, "Personalized Predictive Toxicity Intervention System", 16, True, before=4, after=0)
    _center_line(doc, "with Adaptive Behavioral Learning", 16, True, after=8)
    _center_line(doc, "Implemented application: PAUSE", 13, True, after=12)
    _center_line(doc, "Submitted in partial fulfillment for the award of the degree of", 12, False, after=2)
    _center_line(doc, "BACHELOR OF ENGINEERING", 13, True, after=2)
    _center_line(doc, "IN", 12, True, after=2)
    _center_line(doc, "ARTIFICIAL INTELLIGENCE & MACHINE LEARNING", 13, True, after=14)
    _center_line(doc, "BY", 12, True, after=8)
    for _ in range(4):
        _center_line(doc, "[Student Name]    [USN]", 12, True, after=2)
    _center_line(doc, "Under the guidance of", 12, False, before=12, after=4)
    _center_line(doc, "[Guide Name]", 12, True, after=1)
    _center_line(doc, "[Designation]", 12, False, after=1)
    _center_line(doc, "Department of Artificial Intelligence & Machine Learning", 12, False, after=10)
    _center_line(doc, "Academic Year: 2026–27", 12, True, before=8, after=6)
    _center_line(doc, "Outer cover: coffee brown    ·    Hard binding    ·    Copies: 1 + number of students", 10, False, italic=True, before=18)


def add_certificate(doc):
    doc.add_page_break()
    _center_line(doc, "NEW HORIZON COLLEGE OF ENGINEERING", 14, True, before=6, after=2)
    _center_line(doc, "DEPARTMENT OF ARTIFICIAL INTELLIGENCE & MACHINE LEARNING", 12, True, after=12)
    _center_line(doc, "CERTIFICATE", 16, True, before=8, after=12)
    text = (
        "It is hereby certified that the project Phase-II, 22AIM74 entitled “Personalized "
        "Predictive Toxicity Intervention System with Adaptive Behavioral Learning” is a "
        "bonafide work carried out by [Student Name] ([USN]), [Student Name] ([USN]), "
        "[Student Name] ([USN]) and [Student Name] ([USN]) in partial fulfilment for the "
        "award of Bachelor of Engineering in Artificial Intelligence & Machine Learning of "
        "the New Horizon College of Engineering during the year 2026–2027. The implemented "
        "application is named PAUSE. It is certified "
        "that all corrections and suggestions indicated for Internal Assessment have been "
        "incorporated in the report deposited in the departmental library. The project report "
        "has been approved as it satisfies the academic requirements in respect of project "
        "work prescribed for the said degree."
    )
    _body(doc, text, after=16)
    table = doc.add_table(rows=2, cols=2)
    left = table.cell(0, 0).paragraphs[0]
    right = table.cell(0, 1).paragraphs[0]
    _set_paragraph_format(left, align="left", line=1.15, after=0)
    _set_paragraph_format(right, align="right", line=1.15, after=0)
    a = left.add_run("-------------------------------------\nSignature of Guide\n([Guide Name])")
    _set_run_font(a, "Times New Roman", 12)
    b = right.add_run("------------------------------\nSignature of HOD\n(HOD-AIML)")
    _set_run_font(b, "Times New Roman", 12)
    note = table.cell(1, 0).paragraphs[0]
    _set_paragraph_format(note, before=18, align="left", line=1.15)
    c = note.add_run("SEE VIVA\n\nName of Examiner\t\tSignature with date\n1. ............................................\t.........................\n2. ............................................\t.........................")
    _set_run_font(c, "Times New Roman", 12)
    table.cell(1, 1).text = ""


def add_plagiarism(doc):
    doc.add_page_break()
    _center_line(doc, "DEPARTMENT OF ARTIFICIAL INTELLIGENCE & MACHINE LEARNING", 12, True, before=6, after=8)
    _center_line(doc, "CERTIFICATE ON PLAGIARISM CHECK", 16, True, after=12)
    rows = [
        ("1", "Name of the Student", "[Student Name]"),
        ("2", "USN", "[USN]"),
        ("3", "Course", "UG"),
        ("4", "Department", "AI & ML"),
        ("5", "Project Report", "Major Project Phase-II"),
        ("6", "Title of the Document", "Personalized Predictive Toxicity Intervention System with Adaptive Behavioral Learning"),
        ("7", "Similar Content (%) identified", "[To be entered after verification]"),
        ("8", "Acceptable maximum limit (%) of similarity", "25%"),
        ("9", "Date of Verification", "[To be entered]"),
        ("10", "Checked by (Name with signature)", "Dr. Jimsha Mathew / Dr. J Karthiyayini"),
        ("11", "Specific remarks, if any", "Attempt: 1st / 2nd    [To be marked]"),
    ]
    table = doc.add_table(rows=len(rows), cols=3)
    for i, (num, label, value) in enumerate(rows):
        for j, text in enumerate((num, label, value)):
            cell = table.rows[i].cells[j]
            cell.text = ""
            para = cell.paragraphs[0]
            _set_paragraph_format(para, before=2, after=2, line=1.0, align="left")
            run = para.add_run(text)
            _set_run_font(run, "Times New Roman", 11, bold=(j < 2))
            _set_cell_border(cell)
        _prevent_row_split(table.rows[i])
    _body(
        doc,
        "We have verified the contents as summarized above and certified that the statement made "
        "above are true to the best of our knowledge and belief.",
        before=14,
        after=12,
    )
    _body(doc, "Research coordinator: ________________________________", after=4)
    _body(doc, "Signature: ________________________________", after=4)
    _body(
        doc,
        "The similarity percentage, the date of verification, the attempt number and the signatures "
        "are left blank for the authorised persons. This report does not state a similarity result.",
        after=6,
    )


def add_abstract(doc, paragraphs, keywords):
    doc.add_page_break()
    p = doc.add_paragraph()
    _set_paragraph_format(p, before=0, after=10, line=1.15, align="center")
    r = p.add_run("ABSTRACT")
    _set_run_font(r, "Calibri", 16, bold=True)
    for text in paragraphs:
        para = doc.add_paragraph()
        _set_paragraph_format(para, before=0, after=8, line=1.5, align="justify")
        run = para.add_run(text)
        _set_run_font(run, "Calibri", 12)
    k = doc.add_paragraph()
    _set_paragraph_format(k, before=8, after=4, line=1.5, align="justify")
    label = k.add_run("Keywords: ")
    _set_run_font(label, "Calibri", 12, bold=True)
    rest = k.add_run(keywords)
    _set_run_font(rest, "Calibri", 12)


def add_acknowledgement(doc):
    doc.add_page_break()
    _center_line(doc, "ACKNOWLEDGEMENT", 16, True, after=12)
    paragraphs = [
        "The satisfaction and euphoria that accompany the successful completion of any task would be impossible without the mention of the people who made it possible, whose constant guidance and encouragement crowned our efforts with success. This acknowledgement refers to the major project titled “Personalized Predictive Toxicity Intervention System with Adaptive Behavioral Learning.” The application developed as its implementation is named PAUSE.",
        "We have great pleasure in expressing gratitude to Dr. Mohan Manghnani, Chairman, New Horizon Educational Institutions, for providing the necessary infrastructure and creating a good environment.",
        "We take this opportunity to express our profound gratitude to Dr. Manjunatha, Principal, New Horizon College of Engineering, for his constant support and encouragement. We would like to thank Dr. R. J. Anandhi, Vice Principal – Academics, NHCE, for her valuable guidance.",
        "We would also like to thank Dr. Vandana C. P., Associate Professor and Head of the Department of Artificial Intelligence and Machine Learning, for her constant support.",
        "We also express our gratitude to [Guide Name], [Designation], Department of Artificial Intelligence and Machine Learning, our project guide, for constantly monitoring the development of the project. The suggestions of the guide were the motivating factors in completing the work. Thanks are due to all the project panel members for the prompt suggestions on our work.",
        "Finally, a note of thanks to all the teaching and non-teaching staff for the cooperation extended to us, and to our parents and friends, who helped us directly or indirectly in the course of the project work.",
    ]
    for text in paragraphs:
        _body(doc, text)
    for _ in range(4):
        _center_line(doc, "[Student Name] ([USN])", 12, True, before=8, after=0)


def add_contents_heading(doc, title):
    doc.add_page_break()
    _center_line(doc, title, 16, True, after=12)


def add_toc_line(doc, left, right):
    p = doc.add_paragraph()
    _set_paragraph_format(p, before=1, after=1, line=1.5, align="left")
    usable = Inches(6.02)
    p.paragraph_format.tab_stops.add_tab_stop(usable, WD_TAB_ALIGNMENT.RIGHT)
    run = p.add_run(f"{left}\t{right}")
    _set_run_font(run, "Times New Roman", 12, bold=left[:1].isdigit() is False and left.isupper())


def render_blocks(doc, blocks, figure_dir):
    for block in blocks:
        kind = block[0]
        if kind == "chapter":
            _heading_chapter(doc, block[1], block[2])
        elif kind == "h2":
            _heading(doc, block[1], 2)
        elif kind == "h3":
            _heading(doc, block[1], 3)
        elif kind == "p":
            _body(doc, block[1])
        elif kind == "bullet":
            _bullet(doc, block[1])
        elif kind == "eq":
            _add_equation(doc, block[1], block[2])
        elif kind == "caption":
            _caption(doc, block[1])
        elif kind == "image":
            _add_image(doc, figure_dir / block[1], block[2] if len(block) > 2 else 6.0)
        elif kind == "table":
            _add_table(doc, block[1], block[2])
        elif kind == "break":
            doc.add_page_break()
        else:
            raise ValueError(kind)


def build_document(path, abstract, keywords, toc_lines, lof_lines, lot_lines, blocks, figure_dir):
    doc = Document()
    section = doc.sections[0]
    _configure_section(section)
    _add_header(section, visible=False)
    _add_footer(section, visible=False)
    add_front_matter(doc)
    add_certificate(doc)
    add_plagiarism(doc)

    prelim = doc.add_section()
    _configure_section(prelim, start=1, fmt="lowerRoman")
    _add_header(prelim, visible=True)
    _add_footer(prelim, visible=True)

    add_abstract(doc, abstract, keywords)
    add_acknowledgement(doc)
    add_contents_heading(doc, "CONTENTS")
    for left, right in toc_lines:
        add_toc_line(doc, left, right)
    add_contents_heading(doc, "LIST OF FIGURES")
    add_toc_line(doc, "Figure No.", "Page No.")
    for left, right in lof_lines:
        add_toc_line(doc, left, right)
    add_contents_heading(doc, "LIST OF TABLES")
    add_toc_line(doc, "Table No.", "Page No.")
    for left, right in lot_lines:
        add_toc_line(doc, left, right)

    body = doc.add_section()
    _configure_section(body, start=1, fmt="decimal")
    _add_header(body, visible=True)
    _add_footer(body, visible=True)
    render_blocks(doc, blocks, figure_dir)
    _enable_update_fields(doc)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rfonts.set(qn(attr), "Times New Roman")

    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(path)
    return path
