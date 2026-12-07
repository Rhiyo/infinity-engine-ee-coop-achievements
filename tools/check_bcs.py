#!/usr/bin/env python3
"""Parse a compiled BCS strictly and print block / trigger / action counts."""
import re, sys
OBJ = rb'OB\n(?:-?\d+ ){12}"[^"]*"OB\n'
TRIG = rb'TR\n-?\d+ -?\d+ -?\d+ -?\d+ -?\d+ "[^"]*" "[^"]*" ' + OBJ + rb'TR\n'
ACT = rb'AC\n-?\d+' + OBJ + OBJ + OBJ + rb'-?\d+ -?\d+ -?\d+ -?\d+ -?\d+"[^"]*" "[^"]*" AC\n'
RESP = rb'RE\n\d+(?:' + ACT + rb')*RE\n'
BLOCK = rb'CR\nCO\n(?:' + TRIG + rb')*CO\nRS\n(?:' + RESP + rb')+RS\nCR\n'
SCRIPT = rb'SC\n(?:' + BLOCK + rb')*SC\n?'
for p in sys.argv[1:]:
    d = open(p, 'rb').read().replace(b'\r\n', b'\n')
    ok = re.fullmatch(SCRIPT, d) is not None
    print(p, 'OK' if ok else 'PARSE FAILED', 'blocks', len(re.findall(BLOCK, d)),
          'triggers', len(re.findall(TRIG, d)), 'actions', len(re.findall(ACT, d)))
