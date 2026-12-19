from utils.sanitize import sanitize_banner, sanitize_csv_cell, sanitize_text


def test_sanitize_text_strips_ansi_and_control_characters():
    raw = "\x1b[31mSSH-2.0-Evil\x1b[0m\x07\x08\x00"
    assert sanitize_text(raw) == "SSH-2.0-Evil"


def test_sanitize_text_strips_osc_title_sequences_and_bidi_controls():
    raw = "\x1b]0;pwned title\x07SSH-2.0-OpenSSH\u202e\r\n"
    cleaned = sanitize_text(raw)
    assert "pwned title" not in cleaned
    assert "SSH-2.0-OpenSSH" in cleaned
    assert "\u202e" not in cleaned


def test_sanitize_text_keeps_newlines_and_tabs():
    assert sanitize_text("line1\r\nline2\tend") == "line1\nline2\tend"


def test_sanitize_banner_normalizes_line_endings_and_truncates():
    raw = "\x1b[32mHTTP/1.1 200 OK\r\nServer: test\x1b[0m\r\n\r\n"
    banner = sanitize_banner(raw, max_length=200)
    assert banner == "HTTP/1.1 200 OK\nServer: test"
    assert len(sanitize_banner("A" * 500)) == 200


def test_sanitize_csv_cell_neutralizes_formula_prefixes():
    assert sanitize_csv_cell("=cmd|' /C calc'!A0") == "'=cmd|' /C calc'!A0"
    assert sanitize_csv_cell("+SUM(A1:A2)") == "'+SUM(A1:A2)"
    assert sanitize_csv_cell("-2+3") == "'-2+3"
    assert sanitize_csv_cell("@evil") == "'@evil"
    assert sanitize_csv_cell("\tleading tab") == "'leading tab"


def test_sanitize_csv_cell_leaves_normal_values_unchanged():
    assert sanitize_csv_cell("HTTP-Alt-8000") == "HTTP-Alt-8000"
    assert sanitize_csv_cell("") == ""
    assert sanitize_csv_cell(22) == "22"
    assert sanitize_csv_cell("safe\x1b[31m\x07") == "safe"
