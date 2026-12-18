def is_valid_ipv4(s):
    parts = s.split(".")
    if len(parts) != 4:
        return False
    for p in parts:
        if not p.isdigit():          # BUG: accepts unicode digits
            return False
        if int(p) > 255:             # BUG: no leading-zero check
            return False
    return True
