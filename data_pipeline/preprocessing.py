from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional, Tuple, List


# Artículo en una sola línea (solo heading)
ARTICLE_HEADING_ONLY_RE = re.compile(
    r"""^\s*(\#{1,6}\s+)?(\*\*)?\s*(art[ií]culo)\s+(\d+)\s*((?:o\.|o|°|\.)\s*)?\.\s*(.+?)\s*(\*\*)?\s*$""",
    re.IGNORECASE,
)

# Artículo con cuerpo inline:
# "ARTICULO 5o. DEFINICION .... El trabajo que regula ..."
ARTICLE_INLINE_RE = re.compile(
    r"""^\s*(\#{1,6}\s+)?(\*\*)?\s*(art[ií]culo)\s+(\d+)\s*((?:o\.|o|°|\.)\s*)?\.\s+(.+?)\.\s+(.+?)\s*$""",
    re.IGNORECASE,
)


def _is_blockquote(line: str) -> bool:
    return line.lstrip().startswith(">")


def _is_table_row(line: str) -> bool:
    return line.lstrip().startswith("|")


def _strip_leading_hashes(line: str) -> str:
    return re.sub(r"^\s*\#{1,6}\s+", "", line).strip()


def _extract_bold_wrapped_heading(line_wo_hashes: str) -> Optional[Tuple[str, str]]:
    """
    Si la línea empieza con '**' y luego cierra '**', y tiene texto después:
      '**HEADING** resto' => devuelve (HEADING, resto)
    """
    s = line_wo_hashes.strip()
    if not s.startswith("**"):
        return None
    end = s.find("**", 2)
    if end == -1:
        return None
    heading = s[2:end].strip()
    rest = s[end + 2 :].strip()
    if not rest:
        return None
    return heading, rest


def _remove_all_bold_markers(s: str) -> str:
    # En headings queremos eliminar ** incluso si vienen “rotos”/intercalados
    return s.replace("**", "")


def parse_article_num(line: str) -> Optional[int]:
    """
    Detecta si una línea contiene un encabezado de ARTICULO (fuera de blockquote),
    devolviendo el número de artículo.
    """
    if _is_blockquote(line):
        return None

    s = _strip_leading_hashes(line)

    # Caso: "## **ARTICULO ...** cuerpo"
    bold = _extract_bold_wrapped_heading(s)
    if bold:
        heading_inside, _ = bold
        candidate = _remove_all_bold_markers(heading_inside)
        m = ARTICLE_HEADING_ONLY_RE.match(candidate)
        if m:
            return int(m.group(4))
        m2 = ARTICLE_INLINE_RE.match(candidate)
        if m2:
            return int(m2.group(4))

    candidate = _remove_all_bold_markers(s)
    m = ARTICLE_HEADING_ONLY_RE.match(candidate)
    if m:
        return int(m.group(4))
    m2 = ARTICLE_INLINE_RE.match(candidate)
    if m2:
        return int(m2.group(4))

    return None


def split_heading_body(line: str) -> Tuple[str, Optional[str]]:
    """
    Devuelve (heading, body_si_inline).

    Soporta:
      - "## **HEADING.** body"
      - "ARTICULO n. TITLE. body"
      - "## ARTICULO n. TITLE." (solo heading)
    """
    if _is_blockquote(line):
        return line, None

    s = _strip_leading_hashes(line)

    # Caso "**HEADING** body"
    bold = _extract_bold_wrapped_heading(s)
    if bold:
        heading, body = bold
        heading = _remove_all_bold_markers(heading).strip()
        body = body.strip()
        return heading, body if body else None

    # Quitar ** del heading (tolerante a artifacts)
    s_clean = _remove_all_bold_markers(s).strip()

    # Caso "ARTICULO n. TITLE. body"
    m = ARTICLE_INLINE_RE.match(s_clean)
    if m:
        label = m.group(3)
        num = m.group(4)
        suffix = (m.group(5) or "").strip()
        title = m.group(6).strip()
        body = m.group(7).strip()

        if suffix:
            heading = f"{label} {num}{suffix}. {title}."
        else:
            heading = f"{label} {num}. {title}."
        return heading, body if body else None

    # Caso heading-only
    return s_clean, None


def normalize_h2(heading: str) -> str:
    h = _remove_all_bold_markers(_strip_leading_hashes(heading)).strip()
    return f"## {h}"


def normalize_h3(line: str) -> str:
    s = _remove_all_bold_markers(_strip_leading_hashes(line)).strip()
    return f"### {s}"


def quote_line(line: str) -> str:
    """
    - Línea vacía => ">" (para mantener continuidad del blockquote)
    - Ya citada => se deja igual
    """
    if _is_blockquote(line):
        return line
    if not line.strip():
        return ">"
    return "> " + line


@dataclass
class PreprocessConfig:
    ocultar_tokens: Tuple[str, ...] = ("[Ocultar", "[Mostrar")
    quote_inside_ocultar: bool = True


def preprocess_text(text: str, cfg: PreprocessConfig = PreprocessConfig()) -> str:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: List[str] = []

    in_aux = False
    current_main_article: Optional[int] = None

    for line in lines:
        # No romper tablas markdown
        if _is_table_row(line):
            out.append(line)
            continue

        # Encabezado de bloque auxiliar: [Ocultar]/[Mostrar] => ### ...
        if any(tok in line for tok in cfg.ocultar_tokens):
            in_aux = True
            out.append(normalize_h3(line))
            continue

        if in_aux:
            num = parse_article_num(line)
            if (
                num is not None
                and current_main_article is not None
                and num > current_main_article
            ):
                # Fin del bloque auxiliar; reprocesar esta línea como flujo principal
                in_aux = False
            else:
                # Dentro de auxiliar: citar todo
                if num is not None:
                    h, b = split_heading_body(line)
                    out.append(quote_line(h))
                    if b:
                        out.append(quote_line(b))
                else:
                    out.append(quote_line(line) if cfg.quote_inside_ocultar else line)
                continue

        # Flujo principal: normalizar artículos
        num = parse_article_num(line)
        if num is not None:
            current_main_article = num
            h, b = split_heading_body(line)
            out.append(normalize_h2(h))
            if b:
                out.append(b)
            continue

        out.append(line)

    return "\n".join(out)
