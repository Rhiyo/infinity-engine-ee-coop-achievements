#!/usr/bin/env python3
"""Generate the co-op achievement fix for the Baldur's Gate Enhanced Editions.

Why: the game unlocks an achievement on a machine when a "set variable" message
for an ACHIEVEM.2DA variable runs there and that machine already has the
variable. A joined player's game only gets the variable from the host's
first SetGlobal, so it creates it silently and never unlocks. Setting the
variable a second time makes every connected game unlock it.

For each achievement variable this adds, at the top of ACHIEVEM.BCS:

    IF  Global("ACH_X","GLOBAL",1)  !Global("CAF_X","GLOBAL",1)
    THEN SetGlobal("CAF_X","GLOBAL",1)
         SetGlobal("ACH_X","GLOBAL",1)
         SetGlobal("ACH_X","GLOBAL",1)

Usage:
    gen.py baf <achievements.txt> <out.baf>
    gen.py bcs <achievements.txt> <original ACHIEVEM.BCS> <out ACHIEVEM.BCS>
"""
import sys

OBJ = b'OB\n0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n'


def marker(name):
    assert name.startswith('ACH_') and len(name) <= 32, name
    return 'CAF_' + name[4:]


def names(path):
    out = [l.strip() for l in open(path) if l.strip() and not l.startswith('#')]
    assert len(out) == len(set(out))
    return out


def baf(ns):
    parts = []
    for n in ns:
        m = marker(n)
        parts.append(
            'IF\n'
            f'  Global("{n}","GLOBAL",1)\n'
            f'  !Global("{m}","GLOBAL",1)\n'
            'THEN\n'
            '  RESPONSE #100\n'
            f'    SetGlobal("{m}","GLOBAL",1)\n'
            f'    SetGlobal("{n}","GLOBAL",1)\n'
            f'    SetGlobal("{n}","GLOBAL",1)\n'
            'END\n')
    return '\n'.join(parts)


def trigger(var, value, negate):
    # 16399 = Global(S:Name, S:Area, I:Value)
    return (b'TR\n16399 %d %d 0 0 "GLOBAL%s" "" ' % (value, negate, var.encode())
            + OBJ + b'TR\n')


def set_global(var, value):
    # 30 = SetGlobal(S:Name, S:Area, I:Value)
    return (b'AC\n30' + OBJ + OBJ + OBJ
            + b'%d 0 0 0 0"GLOBAL%s" "" AC\n' % (value, var.encode()))


def bcs_blocks(ns):
    out = b''
    for n in ns:
        m = marker(n)
        out += (b'CR\nCO\n' + trigger(n, 1, 0) + trigger(m, 1, 1) + b'CO\n'
                + b'RS\nRE\n100' + set_global(m, 1) + set_global(n, 1) + set_global(n, 1)
                + b'RE\nRS\nCR\n')
    return out


def main():
    mode = sys.argv[1]
    ns = names(sys.argv[2])
    if mode == 'baf':
        open(sys.argv[3], 'w', newline='\r\n').write(baf(ns))
    elif mode == 'bcs':
        orig = open(sys.argv[3], 'rb').read()
        assert orig.startswith(b'SC\n'), 'not a compiled script'
        open(sys.argv[4], 'wb').write(b'SC\n' + bcs_blocks(ns) + orig[3:])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
