def term_to_academic_year(term):
    """Term code -> academic year, e.g. 120248 -> "2024-25". Fall terms (ending in 8) start the academic year."""
    code = str(term)
    year = int(code[1:5])
    start = year if code.endswith("8") else year - 1
    return f"{start}-{str(start + 1)[2:]}"
