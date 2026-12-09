"""Gera o relatório a partir de relatorio.md.

Passos: relatorio.md -> relatorio.docx (pandoc, com os estilos de reference.docx)
        -> Relatorio_Triagem_Grupo.pdf (Microsoft Word, através do docx2pdf).

Requisitos (versões usadas): pandoc 3.14; Microsoft Word (conversão para PDF);
pacotes Python python-docx 1.2.0, docx2pdf 0.1.8 e pypdf 7.3.1, instalados num
ambiente separado do do notebook (por exemplo, .venv-relatorio).
O ficheiro reference.docx (estilos: corpo a 11 pt, margens de 2,5 cm) é criado pelo script.
Uso (a partir da raiz do repositório):  python relatorio/gerar_relatorio.py
"""
import shutil
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

PASTA = Path(__file__).resolve().parent
MD = PASTA / "relatorio.md"
REFERENCIA = PASTA / "reference.docx"
DOCX = PASTA / "relatorio.docx"
PDF = PASTA / "Relatorio_Triagem_Grupo.pdf"

FONTE = "Calibri"
TAMANHO_CORPO = Pt(11)
TAMANHO_TABELA = Pt(9.5)


def encontrar_pandoc():
    candidatos = [shutil.which("pandoc"), str(Path.home() / "AppData/Local/Pandoc/pandoc.exe")]
    for c in candidatos:
        if c and Path(c).is_file():
            return c
    sys.exit("pandoc não encontrado. Instale-o (por exemplo: winget install JohnMacFarlane.Pandoc).")


def definir_fonte(estilo, tamanho=None, negrito=None, italico=None, cor=None):
    estilo.font.name = FONTE
    rpr = estilo.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for atributo in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(atributo), FONTE)
    for atributo in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rfonts.get(qn(atributo)) is not None:
            del rfonts.attrib[qn(atributo)]
    if tamanho is not None:
        estilo.font.size = tamanho
    if negrito is not None:
        estilo.font.bold = negrito
    if italico is not None:
        estilo.font.italic = italico
    if cor is not None:
        estilo.font.color.rgb = cor


def criar_reference_docx(pandoc):
    """Parte do reference.docx do pandoc e ajusta fontes, tamanhos, margens e bordas das tabelas."""
    subprocess.run([pandoc, "-o", str(REFERENCIA), "--print-default-data-file", "reference.docx"], check=True)
    doc = Document(REFERENCIA)
    estilos = doc.styles

    for seccao in doc.sections:
        seccao.page_height, seccao.page_width = Cm(29.7), Cm(21.0)
        seccao.top_margin = seccao.bottom_margin = Cm(2.5)
        seccao.left_margin = seccao.right_margin = Cm(2.5)

    for nome in ("Normal", "Body Text", "First Paragraph", "Compact", "Block Text"):
        if nome in [s.name for s in estilos]:
            definir_fonte(estilos[nome], TAMANHO_CORPO)
            pf = estilos[nome].paragraph_format
            pf.space_before, pf.space_after, pf.line_spacing = Pt(0), Pt(6), 1.1
    estilos["Compact"].paragraph_format.space_after = Pt(2)

    cor_titulos = RGBColor(0x1F, 0x3A, 0x5F)
    for nome, tamanho in (("Heading 1", Pt(14)), ("Heading 2", Pt(12)), ("Heading 3", Pt(11))):
        definir_fonte(estilos[nome], tamanho, negrito=True, cor=cor_titulos)
        pf = estilos[nome].paragraph_format
        pf.space_before, pf.space_after = Pt(12), Pt(4)

    for nome, tamanho, antes in (("Title", Pt(26), Pt(140)), ("Subtitle", Pt(15), Pt(6)),
                                 ("Author", Pt(12), Pt(2)), ("Date", Pt(12), Pt(18))):
        definir_fonte(estilos[nome], tamanho, cor=RGBColor(0, 0, 0))
        estilos[nome].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        estilos[nome].paragraph_format.space_before = antes

    if "Capa" not in [s.name for s in estilos]:
        from docx.enum.style import WD_STYLE_TYPE
        capa = estilos.add_style("Capa", WD_STYLE_TYPE.PARAGRAPH)
        capa.base_style = estilos["Normal"]
    definir_fonte(estilos["Capa"], Pt(13))
    estilos["Capa"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    estilos["Capa"].paragraph_format.space_after = Pt(4)

    for nome in ("Table Caption", "Image Caption"):
        definir_fonte(estilos[nome], Pt(9.5), italico=True)
        estilos[nome].paragraph_format.space_after = Pt(8)
    estilos["Table Caption"].paragraph_format.keep_with_next = True
    estilos["Image Caption"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for nome in ("Captioned Figure", "Figure"):
        if nome in [s.name for s in estilos]:
            estilos[nome].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            estilos[nome].paragraph_format.keep_with_next = True

    # Bordas horizontais no estilo de tabela usado pelo pandoc ("Table")
    estilo_tabela = estilos["Table"].element
    tblpr = estilo_tabela.find(qn("w:tblPr"))
    if tblpr is None:
        tblpr = OxmlElement("w:tblPr")
        estilo_tabela.append(tblpr)
    antigas = tblpr.find(qn("w:tblBorders"))
    if antigas is not None:
        tblpr.remove(antigas)
    bordas = OxmlElement("w:tblBorders")
    for lado in ("top", "bottom", "insideH"):
        b = OxmlElement(f"w:{lado}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), "808080")
        bordas.append(b)
    tblpr.append(bordas)
    doc.save(REFERENCIA)


def ajustar_docx():
    """Letra das tabelas a 9,5 pt e cabeçalho a negrito (o corpo de texto fica a 11 pt).

    Nos URLs, só no texto visível (o destino da ligação não muda): o hífen passa a hífen
    não separável (U+2011) e depois de cada "/" entra um espaço de largura zero (U+200B),
    para que o Word quebre a linha numa barra e nunca em "scikit-learn".
    """
    doc = Document(DOCX)
    for tabela in doc.tables:
        for i, linha in enumerate(tabela.rows):
            for celula in linha.cells:
                for paragrafo in celula.paragraphs:
                    paragrafo.paragraph_format.space_after = Pt(0)
                    # a tabela não se parte entre páginas
                    paragrafo.paragraph_format.keep_with_next = i < len(tabela.rows) - 1
                    for run in paragrafo.runs:
                        run.font.size = TAMANHO_TABELA
                        if i == 0:
                            run.font.bold = True
    for ligacao in doc.element.body.iter(qn("w:hyperlink")):
        for t in ligacao.iter(qn("w:t")):
            if t.text and "://" in t.text:
                protocolo, resto = t.text.split("://", 1)
                t.text = protocolo + "://" + resto.replace("-", "‑").replace("/", "/​")
    doc.save(DOCX)


def contar_paginas():
    from pypdf import PdfReader
    paginas = [p.extract_text() or "" for p in PdfReader(PDF).pages]
    def pagina_de(texto):
        return next(i for i, t in enumerate(paginas) if texto in t)
    inicio = pagina_de("Problema e tarefa do agente")
    fim = max(i for i, t in enumerate(paginas) if "Referências" in t and "scikit-learn" in t)
    print(f"PDF: {len(paginas)} páginas no total; corpo (sem capa nem referências): {fim - inicio} páginas")
    return paginas


def main():
    pandoc = encontrar_pandoc()
    criar_reference_docx(pandoc)
    subprocess.run([pandoc, MD.name, "-o", DOCX.name, "--reference-doc", REFERENCIA.name,
                    "--number-sections", "--resource-path", "."], cwd=PASTA, check=True)
    ajustar_docx()
    from docx2pdf import convert
    convert(str(DOCX), str(PDF))
    print("Gerados:", DOCX.name, "e", PDF.name)
    contar_paginas()


if __name__ == "__main__":
    main()
