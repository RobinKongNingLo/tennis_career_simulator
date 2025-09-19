import msvcrt

def read_key():
    ch = msvcrt.getch()
    if ch in (b'\x00', b'\xe0'):
        code = msvcrt.getch()
        return {b'H':'UP', b'P':'DOWN', b'K':'LEFT', b'M':'RIGHT'}.get(code, None)
    try:
        c = ch.decode('utf-8').lower()
    except:
        return None
    return c if c in ('p','q') else None
