#!/usr/bin/env python3
"""Generate a one-page consulting resume PDF.

The output is deliberately conservative: readable text, no photo, no columns,
and bullets written for consulting resume screening rather than an academic CV.
"""

from __future__ import annotations

from pathlib import Path
import re
import textwrap


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "public" / "assets" / "Sai_Sudharshan_Ravi_CV.pdf"

PAGE_W = 595.28
PAGE_H = 841.89

BLACK = (0.05, 0.05, 0.05)
DARK = (0.14, 0.14, 0.14)
MUTED = (0.34, 0.34, 0.34)
NAVY = (0.02, 0.20, 0.40)
RULE = (0.55, 0.62, 0.70)


def esc(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace("(", "\\(")
        .replace(")", "\\)")
        .encode("latin-1", "replace")
        .decode("latin-1")
    )


def text_width(value: str, size: float) -> float:
    narrow = set(".,:;!|iIl1' ")
    wide = set("MW@%&")
    units = 0.0
    for char in value:
        if char in narrow:
            units += 0.28
        elif char in wide:
            units += 0.86
        else:
            units += 0.52
    return units * size


def segment_width(value: str, size: float, font: str) -> float:
    scale = 1.12 if font == "F4" else 1.0
    return text_width(value, size) * scale


class Pdf:
    def __init__(self) -> None:
        self.ops: list[str] = []
        self.links: list[tuple[float, float, float, float, str]] = []

    def color(self, rgb: tuple[float, float, float], stroke: bool = False) -> None:
        self.ops.append(f"{rgb[0]:.3f} {rgb[1]:.3f} {rgb[2]:.3f} {'RG' if stroke else 'rg'}")

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        width: float = 0.6,
        color: tuple[float, float, float] = RULE,
    ) -> None:
        self.color(color, stroke=True)
        self.ops.append(f"{width:.2f} w {x1:.2f} {y1:.2f} m {x2:.2f} {y2:.2f} l S")

    def text(
        self,
        x: float,
        y: float,
        value: str,
        size: float = 9.2,
        font: str = "F1",
        fill: tuple[float, float, float] = BLACK,
    ) -> None:
        self.color(fill)
        self.ops.append(f"BT /{font} {size:.2f} Tf 1 0 0 1 {x:.2f} {y:.2f} Tm ({esc(value)}) Tj ET")

    def center_text(
        self,
        x_mid: float,
        y: float,
        value: str,
        size: float,
        font: str = "F1",
        fill: tuple[float, float, float] = BLACK,
    ) -> None:
        self.text(x_mid - text_width(value, size) / 2, y, value, size=size, font=font, fill=fill)

    def right_text(
        self,
        x_right: float,
        y: float,
        value: str,
        size: float = 8.7,
        font: str = "F1",
        fill: tuple[float, float, float] = MUTED,
    ) -> None:
        self.text(x_right - text_width(value, size), y, value, size=size, font=font, fill=fill)

    def link_rect(self, x: float, y: float, w: float, h: float, uri: str) -> None:
        self.links.append((x, y, x + w, y + h, uri))

    def wrapped(
        self,
        x: float,
        y: float,
        width: float,
        value: str,
        size: float = 8.75,
        font: str = "F1",
        fill: tuple[float, float, float] = BLACK,
        leading: float = 10.4,
    ) -> float:
        chars = max(42, int(width / (size * 0.49)))
        lines = textwrap.wrap(value, width=chars, break_long_words=False, break_on_hyphens=False)
        for line in lines:
            self.text(x, y, line, size=size, font=font, fill=fill)
            y -= leading
        return y

    def wrapped_segments(
        self,
        x: float,
        y: float,
        width: float,
        segments: list[tuple[str, str]],
        size: float = 8.75,
        fill: tuple[float, float, float] = BLACK,
        leading: float = 10.4,
    ) -> float:
        lines: list[list[tuple[str, str]]] = [[]]
        line_width = 0.0

        for value, font in segments:
            for token in re.findall(r"\s+|\S+", value):
                token_width = segment_width(token, size, font)
                if line_width and line_width + token_width > width:
                    lines.append([])
                    line_width = 0.0
                    token = token.lstrip()
                    token_width = segment_width(token, size, font)
                if token:
                    lines[-1].append((token, font))
                line_width += token_width

        for line in lines:
            cursor = x
            merged: list[tuple[str, str]] = []
            for token, font in line:
                if merged and merged[-1][1] == font:
                    merged[-1] = (merged[-1][0] + token, font)
                else:
                    merged.append((token, font))
            for value, font in merged:
                self.text(cursor, y, value, size=size, font=font, fill=fill)
                cursor += segment_width(value, size, font)
            y -= leading
        return y


def section(pdf: Pdf, y: float, title: str, x: float, w: float) -> float:
    pdf.text(x, y, title.upper(), size=9.8, font="F2", fill=NAVY)
    pdf.line(x, y - 4.1, x + w, y - 4.1, width=0.65, color=RULE)
    return y - 15.4


def bullet(pdf: Pdf, y: float, text: str, x: float, w: float, compact: bool = False) -> float:
    size = 8.95 if compact else 9.15
    leading = 10.85 if compact else 11.35
    pdf.text(x + 2.0, y, "-", size=size, fill=BLACK)
    return pdf.wrapped(x + 12, y, w - 12, text, size=size, leading=leading)


def rich_bullet(
    pdf: Pdf,
    y: float,
    segments: list[tuple[str, str]],
    x: float,
    w: float,
    compact: bool = False,
) -> float:
    size = 8.95 if compact else 9.15
    leading = 10.85 if compact else 11.35
    pdf.text(x + 2.0, y, "-", size=size, fill=BLACK)
    return pdf.wrapped_segments(x + 12, y, w - 12, segments, size=size, leading=leading)


def heading_row(
    pdf: Pdf,
    y: float,
    left: str,
    right: str,
    x: float,
    w: float,
    size: float = 10.55,
) -> None:
    pdf.text(x, y, left, size=size, font="F2", fill=BLACK)
    if right:
        pdf.right_text(x + w, y, right, size=8.6, font="F3", fill=MUTED)


def subheading_row(pdf: Pdf, y: float, left: str, right: str, x: float, w: float) -> None:
    pdf.text(x, y, left, size=9.15, font="F3", fill=DARK)
    if right:
        pdf.right_text(x + w, y, right, size=8.45, font="F3", fill=DARK)


def education_item(
    pdf: Pdf,
    y: float,
    school: str,
    location: str,
    degree: str,
    dates: str,
    bullets: list[str],
    x: float,
    w: float,
) -> float:
    heading_row(pdf, y, school, location, x, w)
    y -= 12.2
    subheading_row(pdf, y, degree, dates, x, w)
    y -= 11.1
    for item in bullets:
        y = bullet(pdf, y, item, x, w, compact=True)
    return y - 4.1


def experience_item(
    pdf: Pdf,
    y: float,
    org: str,
    location: str,
    title: str,
    dates: str,
    bullets: list[str],
    x: float,
    w: float,
    compact: bool = False,
) -> float:
    heading_row(pdf, y, org, location, x, w)
    y -= 11.9
    subheading_row(pdf, y, title, dates, x, w)
    y -= 10.9
    for item in bullets:
        y = bullet(pdf, y, item, x, w, compact=compact)
    return y - (4.0 if compact else 5.0)


def labeled_line(pdf: Pdf, y: float, label: str, value: str, x: float, w: float) -> float:
    pdf.text(x, y, f"{label}:", size=9.0, font="F2", fill=BLACK)
    return pdf.wrapped(x + 78, y, w - 78, value, size=8.95, leading=10.7) - 2.4


def contact_line(pdf: Pdf, y: float) -> None:
    size = 8.45
    parts = [
        ("sai.ravi@epfl.ch", DARK, "mailto:sai.ravi@epfl.ch"),
        (" | ", DARK, ""),
        ("LinkedIn", NAVY, "https://www.linkedin.com/in/sai-sudharshan-r-98b013145/"),
        (" | ", DARK, ""),
        ("Google Scholar", NAVY, "https://scholar.google.com/citations?user=BV5vAp8AAAAJ&hl=en&oi=ao"),
    ]
    total_w = sum(text_width(text, size) for text, _, _ in parts)
    cursor = PAGE_W / 2 - total_w / 2
    for text, fill, uri in parts:
        width = text_width(text, size)
        pdf.text(cursor, y, text, size=size, fill=fill)
        if uri:
            pdf.link_rect(cursor, y - 2, width, size + 4, uri)
        cursor += width


def build_content() -> tuple[str, list[tuple[float, float, float, float, str]]]:
    pdf = Pdf()
    x = 44
    w = PAGE_W - 2 * x
    y = PAGE_H - 33

    pdf.center_text(PAGE_W / 2, y, "Sai Sudharshan Ravi", size=20.5, font="F2", fill=NAVY)
    y -= 13.5
    contact_line(pdf, y)
    y -= 12
    pdf.center_text(
        PAGE_W / 2,
        y,
        "EPFL PhD Excellence Program | KAUST GPA 4.0/4.0 | MIT-AU GPA 9.63/10 | 4+ publications | Indian patent",
        size=8.6,
        font="F2",
        fill=MUTED,
    )
    y -= 11.5
    pdf.line(x, y, x + w, y, width=0.95, color=NAVY)
    y -= 17.0

    y = section(pdf, y, "Education", x, w)
    y = education_item(
        pdf,
        y,
        "Ecole Polytechnique Federale de Lausanne (EPFL)",
        "Switzerland",
        "PhD in Energy Systems",
        "2023 - Present",
        [
            "Model data centers as energy prosumers across campus, urban and European net-zero systems, linking electricity demand, recoverable heat and workload flexibility.",
            "Develop decision-support models in Python and AMPL using mixed-integer linear programming, techno-economic assessment and life cycle assessment.",
        ],
        x,
        w,
    )
    y = education_item(
        pdf,
        y,
        "King Abdullah University of Science and Technology (KAUST)",
        "Saudi Arabia",
        "MS, Clean Combustion; GPA: 4.0/4.0",
        "2022 - 2023",
        ["Completed graduate training in energy systems, combustion and quantitative analysis with highest GPA."],
        x,
        w,
    )
    y = education_item(
        pdf,
        y,
        "Madras Institute of Technology, Anna University",
        "India",
        "BE, Automobile Engineering; GPA: 9.63/10",
        "2017 - 2021",
        ["Built foundation in vehicle systems, thermodynamics and engineering design; graduated with strong academic performance."],
        x,
        w,
    )

    y -= 3.0
    y = section(pdf, y, "Research and Professional Experience", x, w)
    y = experience_item(
        pdf,
        y,
        "EPFL",
        "Switzerland",
        "PhD Researcher, Energy Systems",
        "",
        [
            "Built multi-objective MILP framework comparing direct heat reuse with exergy-aware ORC + heat-pump recovery for EPFL campus data-center integration.",
            "Showed data centers could supply up to 40% of campus district-heat demand and raise PV self-consumption by up to 28% through flexible workloads.",
            "Modeled EU-27, UK and Swiss net-zero systems; quantified 667 TWh/year of 2050 ICT electricity demand and up to 243 TWh/year of recoverable cooling heat.",
            "Demonstrated workload flexibility can reduce European renewable curtailment from >9% to ~6.5%, translating technical results into energy-planning recommendations.",
        ],
        x,
        w,
    )
    y = experience_item(
        pdf,
        y,
        "University of Bath",
        "United Kingdom",
        "Visiting Research Student",
        "",
        [
            "Analyzed non-combustion particulate emissions from electric vehicles and translated measurement findings into sustainability implications."
        ],
        x,
        w,
        compact=True,
    )
    y = experience_item(
        pdf,
        y,
        "University of Tokyo",
        "Japan",
        "Research Intern",
        "",
        ["Modeled sustainable energy pathways and applied optimization methods to low-carbon transport scenarios."],
        x,
        w,
        compact=True,
    )
    y = experience_item(
        pdf,
        y,
        "IIT Madras",
        "India",
        "Research Intern",
        "",
        ["Simulated clean mobility technologies and supported policy-oriented analysis of energy and transport systems."],
        x,
        w,
        compact=True,
    )
    y = experience_item(
        pdf,
        y,
        "Maruti Suzuki",
        "India",
        "In-Plant Trainee",
        "",
        [
            "Gained exposure to automotive systems maintenance, shop-floor safety and large-scale engineering operations at the largest passenger car manufacturer in India."
        ],
        x,
        w,
        compact=True,
    )

    y -= 3.0
    y = section(pdf, y, "Selected Research Output", x, w)
    for item in [
        [
            ("Lead author, ", "F1"),
            ("Applied Energy", "F4"),
            (" 402 (2026) 127049: modeled data centers as heat-active urban energy prosumers using MILP, ORC, heat pumps and district heating.", "F1"),
        ],
        [
            ("Lead author, ", "F1"),
            ("Cell Reports Sustainability", "F4"),
            (" 3 (2026) 100755: quantified workload-flexible data centers in Europe's net-zero energy system.", "F1"),
        ],
        [
            ("Co-authored two 2023 papers in ", "F1"),
            ("Energy Conversion & Management", "F4"),
            (" and ", "F1"),
            ("Science of the Total Environment", "F4"),
            (" on e-fuels, EV pathways and mobility decarbonization.", "F1"),
        ],
    ]:
        y = rich_bullet(pdf, y, item, x, w, compact=True)
    y -= 3.0

    y = section(pdf, y, "Leadership and Achievements", x, w)
    for item in [
        "EPFL PhD Excellence Program student; completing leadership coaching, effective communication training and network-building with industry and institutions.",
        "Vice-President and Secretary, PolyValais / EPFL Valais Staff Association; organize campus events and initiatives reaching ~200 students, researchers and employees.",
        "Participated in BCG-mentored HackTheGlobe 2022 sustainability challenge, organized by BCG-affiliated professionals; developed a team app concept to reduce household food waste.",
        "Granted Indian patent for a smart remote-controlled fire-fighting hose, demonstrating initiative in engineering design and applied problem solving.",
    ]:
        y = bullet(pdf, y, item, x, w, compact=True)
    y -= 3.0

    y = section(pdf, y, "Additional Skills", x, w)
    y = labeled_line(
        pdf,
        y,
        "Technical",
        "Python, R, C/C++, AMPL, MILP optimization, energy-hub modeling, simulation, data wrangling, life cycle assessment, techno-economic assessment",
        x,
        w,
    )
    y = labeled_line(pdf, y, "Languages", "English - full professional; French - professional working proficiency; Tamil - native", x, w)
    labeled_line(
        pdf,
        y,
        "Certifications",
        "Certified yoga instructor; Python 3 Programming, University of Michigan; Data Science for Engineers, NPTEL Elite; Autonomous Driving Vehicles, University of Toronto",
        x,
        w,
    )

    return "\n".join(pdf.ops), pdf.links


def write_pdf(path: Path, content: str, links: list[tuple[float, float, float, float, str]]) -> None:
    stream = content.encode("latin-1")
    objects: list[bytes] = []

    def add(obj: str | bytes) -> int:
        data = obj.encode("latin-1") if isinstance(obj, str) else obj
        objects.append(data)
        return len(objects)

    catalog_id = add("<< /Type /Catalog /Pages 2 0 R >>")
    pages_id = add("<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    annot_refs = " ".join(f"{8 + idx} 0 R" for idx in range(len(links)))
    annots = f" /Annots [{annot_refs}]" if annot_refs else ""
    content_ref = 8 + len(links)
    page_id = add(
        f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {PAGE_W:.2f} {PAGE_H:.2f}] "
        f"/Resources << /Font << /F1 4 0 R /F2 5 0 R /F3 6 0 R /F4 7 0 R >> >> /Contents {content_ref} 0 R{annots} >>"
    )
    font_regular_id = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    font_bold_id = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
    font_italic_id = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique >>")
    font_bold_italic_id = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-BoldOblique >>")
    for x1, y1, x2, y2, uri in links:
        add(
            f"<< /Type /Annot /Subtype /Link /Rect [{x1:.2f} {y1:.2f} {x2:.2f} {y2:.2f}] "
            f"/Border [0 0 0] /A << /S /URI /URI ({esc(uri)}) >> >>"
        )
    content_id = add(f"<< /Length {len(stream)} >>\nstream\n".encode("latin-1") + stream + b"\nendstream")

    assert (catalog_id, page_id, font_regular_id, font_bold_id, font_italic_id, font_bold_italic_id, content_id) == (
        1,
        3,
        4,
        5,
        6,
        7,
        content_ref,
    )

    output = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for idx, obj in enumerate(objects, start=1):
        offsets.append(len(output))
        output.extend(f"{idx} 0 obj\n".encode("latin-1"))
        output.extend(obj)
        output.extend(b"\nendobj\n")
    xref = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("latin-1"))
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode("latin-1"))
    output.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode(
            "latin-1"
        )
    )
    path.write_bytes(output)


def main() -> None:
    content, links = build_content()
    write_pdf(OUTPUT, content, links)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
