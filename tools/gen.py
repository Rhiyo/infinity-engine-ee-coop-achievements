#!/usr/bin/env python3
"""Generate the co-op achievement fix for the Infinity Engine Enhanced Editions.

Why: the game unlocks an achievement on a machine when a "set variable" message
for an ACHIEVEM.2DA variable runs there and that machine already has the
variable. A joined player's game only gets the variable from the host's
first SetGlobal, so it creates it silently and never unlocks. Setting the
variable a second time makes every connected game unlock it.

Achievement variables are ACH_... in the Baldur's Gate games and BD_ACH_... in Icewind Dale.
This adds three groups of blocks to the top of ACHIEVEM.BCS:

1. Re-announce on request. While CAF_REANNOUNCE is 1 (the host types
   C:SetGlobal("CAF_REANNOUNCE","GLOBAL",1) in the console), every earned
   achievement is set twice more, then CAF_REANNOUNCE goes back to 0.
2. First load. The first time a save runs with the mod (CAF_INIT is 0), the
   achievements it has already earned are marked done (CAF_X = 1) without being
   re-announced, then CAF_INIT is set to 1.
3. New achievements. After that, each achievement is re-announced once, a
   moment after it is earned:

    IF  Global("CAF_INIT","GLOBAL",1)  Global("ACH_X","GLOBAL",1)  !Global("CAF_X","GLOBAL",1)
    THEN SetGlobal("CAF_X","GLOBAL",1)
         SetGlobal("ACH_X","GLOBAL",1)
         SetGlobal("ACH_X","GLOBAL",1)

Groups 1 and 2 use Continue() so the whole group runs in one script pass.

Icewind Dale sets its game-completion achievements in AR1105.BCS in the same script pass that starts the ending
cutscene. The "repeat" mode makes every SetGlobal of an achievement variable there happen three times in a row, so
joined games unlock straight away: the first message creates the variable, the next one unlocks it.

Usage:
    gen.py baf <achievements.txt> <out.baf>
    gen.py bcs <achievements.txt> <original ACHIEVEM.BCS> <out ACHIEVEM.BCS>
    gen.py repeat <achievements.txt> <original script.BCS> <out script.BCS>
"""
import sys

OBJ = b'OB\n0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n'


def marker(name):
    # ACH_X -> CAF_X (Baldur's Gate), BD_ACH_NNN -> CAF_BD_NNN (Icewind Dale)
    assert len(name) <= 32, name
    if name.startswith('BD_ACH_'):
        return 'CAF_BD_' + name[7:]
    assert name.startswith('ACH_'), name
    return 'CAF_' + name[4:]


def names(path):
    out = [l.strip() for l in open(path) if l.strip() and not l.startswith('#')]
    assert len(out) == len(set(out))
    return out


INIT = 'CAF_INIT'
REANNOUNCE = 'CAF_REANNOUNCE'


def blocks(ns):
    """The blocks as (triggers, actions); a trigger is (var, value, negated), an action is (var, value) or None
    for Continue()."""
    out = []
    for n in ns:
        out.append(([(REANNOUNCE, 1, False), (n, 1, False)], [(n, 1), (n, 1), None]))
    out.append(([(REANNOUNCE, 1, False)], [(REANNOUNCE, 0)]))
    for n in ns:
        out.append(([(INIT, 0, False), (n, 1, False)], [(marker(n), 1), None]))
    out.append(([(INIT, 0, False)], [(INIT, 1)]))
    for n in ns:
        m = marker(n)
        out.append(([(INIT, 1, False), (n, 1, False), (m, 1, True)], [(m, 1), (n, 1), (n, 1)]))
    return out


def baf(ns):
    parts = []
    for triggers, actions in blocks(ns):
        text = 'IF\n'
        for var, value, negated in triggers:
            text += f'  {"!" if negated else ""}Global("{var}","GLOBAL",{value})\n'
        text += 'THEN\n  RESPONSE #100\n'
        for action in actions:
            text += '    Continue()\n' if action is None else f'    SetGlobal("{action[0]}","GLOBAL",{action[1]})\n'
        parts.append(text + 'END\n')
    return '\n'.join(parts)


def trigger(var, value, negate):
    # 16399 = Global(S:Name, S:Area, I:Value)
    return (b'TR\n16399 %d %d 0 0 "GLOBAL%s" "" ' % (value, negate, var.encode())
            + OBJ + b'TR\n')


def set_global(var, value):
    # 30 = SetGlobal(S:Name, S:Area, I:Value)
    return (b'AC\n30' + OBJ + OBJ + OBJ
            + b'%d 0 0 0 0"GLOBAL%s" "" AC\n' % (value, var.encode()))


def continue_action():
    # 36 = Continue()
    return b'AC\n36' + OBJ + OBJ + OBJ + b'0 0 0 0 0"" "" AC\n'


def bcs_blocks(ns):
    out = b''
    for triggers, actions in blocks(ns):
        out += b'CR\nCO\n'
        for var, value, negated in triggers:
            out += trigger(var, value, 1 if negated else 0)
        out += b'CO\nRS\nRE\n100'
        for action in actions:
            out += continue_action() if action is None else set_global(*action)
        out += b'RE\nRS\nCR\n'
    return out


def main():
    mode = sys.argv[1]
    ns = names(sys.argv[2])
    if mode == 'baf':
        open(sys.argv[3], 'w', newline='\r\n').write(baf(ns))
    elif mode == 'repeat':
        orig = open(sys.argv[3], 'rb').read()
        assert orig.startswith(b'SC\n'), 'not a compiled script'
        out, count = orig, 0
        for n in ns:
            action = set_global(n, 1)
            found = orig.count(action)
            out = out.replace(action, action * 3)
            count += found
        assert count > 0, 'no achievement SetGlobal found'
        print('repeated %d SetGlobal actions' % count)
        open(sys.argv[4], 'wb').write(out)
    elif mode == 'bcs':
        orig = open(sys.argv[3], 'rb').read()
        assert orig.startswith(b'SC\n'), 'not a compiled script'
        open(sys.argv[4], 'wb').write(b'SC\n' + bcs_blocks(ns) + orig[3:])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
