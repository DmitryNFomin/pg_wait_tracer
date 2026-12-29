#!/usr/bin/env python3
"""L_TEXT_IDENTITY: byte-level proof that a candidate pure_life.c, with every
guarded macro-1 branch removed (its #else arm kept) and the seven approved
common pins removed, is byte-identical to the oracle S.

usage: strip.py CANDIDATE S_FILE [--controls]
success: last line is  L_TEXT_IDENTITY PASS guards=<n> pins=7   (exit 0)
failure: one line      L_TEXT_IDENTITY FAIL assertion=<NAME> detail=<...>  (exit 1; input errors exit 2)
Python 3.11, standard library only. Operates on bytes; never executes or compiles C.
"""
import hashlib
import os
import re
import subprocess
import sys
import tempfile

GUARD = b'#if defined(PGWT_P6_EXTERNAL_BUILD) && PGWT_P6_EXTERNAL_BUILD'
PINS = [
    b'_Static_assert(LIFE_TAGS == 10u, "old LIFE_TAGS");',
    b'_Static_assert(COW_TREES == 13u, "old COW_TREES");',
    b'_Static_assert(COW_SUPPORT == 10u, "old COW_SUPPORT");',
    b'_Static_assert(COW_MASK == 11u, "old COW_MASK");',
    b'_Static_assert(COW_COUNT == 12u, "old COW_COUNT");',
    b'_Static_assert(COW_BASE == UINT64_C(0x8000000000000000), "old COW_BASE");',
    b'_Static_assert(COW_RAW_KEY == UINT32_C(0x80000000), "old private raw flag");',
]
PIN_NAMES = [re.match(rb'_Static_assert\((\w+) ==', p).group(1) for p in PINS]
S_SHA256 = '1efccb59a422f190a35aac8a982b13b707309adbec9af7863290fbb1e7030d3a'
MACRO_STEM = b'p6_external'   # compared case-insensitively against spliced text
DIRECTIVE = re.compile(rb'[ \t]*#[ \t]*([A-Za-z_]+)')
IF_KINDS = (b'if', b'ifdef', b'ifndef')
ELIF_KINDS = (b'elif', b'elifdef', b'elifndef')


class Fail(Exception):
    def __init__(self, assertion, detail):
        super().__init__(assertion)
        self.assertion = assertion
        self.detail = detail


def lex_check(text):
    """Check that block comments, string and char literals in TEXT (bytes, a macro-1 branch)
    are all terminated. Raises Fail('GUARD_COMMENT'|'GUARD_LITERAL')."""
    i, n = 0, len(text)
    while i < n:
        c = text[i:i + 1]
        two = text[i:i + 2]
        if two == b'/*':
            j = text.find(b'*/', i + 2)
            if j < 0:
                raise Fail('GUARD_COMMENT', 'unterminated /* comment inside a macro-1 branch')
            i = j + 2
        elif two == b'//':
            j = i
            while True:
                j = text.find(b'\n', j)
                if j < 0:
                    j = n
                    break
                if text[j - 1:j] == b'\\':
                    j += 1
                    continue
                break
            i = j
        elif c in (b'"', b"'"):
            j = i + 1
            while True:
                if j >= n or text[j:j + 1] == b'\n':
                    raise Fail('GUARD_LITERAL', 'unterminated %s literal inside a macro-1 branch' % ('string' if c == b'"' else 'char'))
                if text[j:j + 1] == b'\\':
                    j += 2
                    continue
                if text[j:j + 1] == c:
                    break
                j += 1
            i = j + 1
        else:
            i += 1


def directive(line):
    m = DIRECTIVE.match(line)
    return m.group(1) if m else None


def guard_directive_check(lines, i, exact):
    if lines[i] != exact:
        raise Fail('GUARD_DIRECTIVE_FORM', 'line %d: guard-level directive must be exactly %r, found %r'
                   % (i + 1, exact.decode(), lines[i][:60].decode('latin-1')))
    if lines[i - 1].rstrip(b' \t\f\v').endswith(b'\\'):
        raise Fail('GUARD_CONTINUATION', 'line %d: the line before %s ends with a backslash' % (i, exact.decode()))


def analyze(cand, s_bytes=None):
    """Parse CAND (bytes). Returns dict; raises Fail. Checks in this order:
    S hash, byte sanity, directive structure, macro spelling, pin counts,
    pin placement, guard presence, text identity."""
    if s_bytes is not None and hashlib.sha256(s_bytes).hexdigest() != S_SHA256:
        raise Fail('S_HASH', 'S file sha256 %s != pinned %s' % (hashlib.sha256(s_bytes).hexdigest(), S_SHA256))
    if b'\r' in cand or b'\0' in cand:
        raise Fail('BYTE_SANITY', 'candidate contains CR or NUL')
    lines = cand.split(b'\n')
    out, stack, guards, placement_errors = [], [], [], []
    pin_idx = {}          # pin number -> line index
    pin_order = []        # (position in the stripped line stream, pin number) in file order
    last = None           # ('guard_end', guard dict) or ('line', bytes) ignoring pins
    plain, else_arm, one_arm = [], [], []
    for i, line in enumerate(lines):
        if line == GUARD:
            if stack:
                raise Fail('GUARD_NESTED', 'line %d: guard opened while another conditional is open' % (i + 1))
            if i and lines[i - 1].rstrip(b' \t\f\v').endswith(b'\\'):
                raise Fail('GUARD_CONTINUATION', 'line %d: the line before the guard ends with a backslash' % i)
            g = {'open': i, 'else': None, 'close': None, 'one': []}
            guards.append(g)
            stack.append(('g1', g))
            continue
        if MACRO_STEM in line.lower():
            raise Fail('MACRO_SPELLING', 'line %d names the macro other than as the exact guard line' % (i + 1))
        arm = stack[0][0] if stack and stack[0][0] in ('g1', 'g2') else None
        d = directive(line)
        if d in IF_KINDS:
            stack.append(('o', None))
        elif d in ELIF_KINDS:
            if stack and stack[-1][0] in ('g1', 'g2'):
                raise Fail('ELIF_IN_GUARD', 'line %d: #%s directly inside the guard' % (i + 1, d.decode()))
            raise Fail('ELIF_NESTED', 'line %d: #%s (S has none; no #elif is accepted anywhere)' % (i + 1, d.decode()))
        elif d == b'else':
            if not stack:
                raise Fail('UNBALANCED', 'line %d: #else without #if' % (i + 1))
            kind, g = stack[-1]
            if kind in ('g1', 'g2'):
                guard_directive_check(lines, i, b'#else')
            if kind == 'g2':
                raise Fail('DOUBLE_ELSE', 'line %d: second #else of the guard' % (i + 1))
            if kind == 'g1':
                g['else'] = i
                stack[-1] = ('g2', g)
                continue
        elif d == b'endif':
            if not stack:
                raise Fail('UNBALANCED', 'line %d: #endif without #if' % (i + 1))
            kind, g = stack.pop()
            if kind in ('g1', 'g2'):
                guard_directive_check(lines, i, b'#endif')
                lex_check(b'\n'.join(g['one']))
                g['close'] = i
                last = ('guard_end', g)
                continue
        # content (including nested directives) of the current region
        if arm == 'g1':
            stack[0][1]['one'].append(line)
            one_arm.append(i)
            continue
        if line in PINS:
            n = PINS.index(line)
            if arm == 'g2':
                raise Fail('PIN_IN_GUARD', 'line %d: pin %d inside a guarded #else arm' % (i + 1, n + 1))
            if stack:
                raise Fail('PIN_NESTED', 'line %d: pin %d inside another conditional' % (i + 1, n + 1))
            pin_idx.setdefault(n, []).append(i)
            pin_order.append((len(out), n))
            ok = False
            if last is not None:
                if n < 6:
                    ok = last[0] == 'guard_end' and re.search(
                        rb'^[ \t]*#[ \t]*define[ \t]+' + PIN_NAMES[n] + rb'\b',
                        b'\n'.join(last[1]['one']), re.M) is not None
                else:
                    ok = last[0] == 'line' and re.match(
                        rb'[ \t]*#[ \t]*define[ \t]+COW_RAW_KEY\b', last[1]) is not None
            if not ok:
                placement_errors.append('line %d: pin %d (%s) is not directly after its defining branch'
                                        % (i + 1, n + 1, PIN_NAMES[n].decode()))
            continue
        out.append(line)
        last = ('line', line)
        (else_arm if arm == 'g2' else plain).append(i)
    if stack:
        raise Fail('UNBALANCED', 'end of file with %d conditional(s) still open' % len(stack))
    # spliced-text macro spelling (a backslash-newline can hide the name)
    spliced = cand.replace(b'\\\n', b'').lower()
    if spliced.count(MACRO_STEM) != 2 * len(guards):
        raise Fail('MACRO_SPELLING', 'macro name occurrences after line splicing: %d, exact guards: %d'
                   % (spliced.count(MACRO_STEM), len(guards)))
    # pin counts over every line of the file, guarded or not
    for n, p in enumerate(PINS):
        c = sum(1 for line in lines if line == p)
        if c == 0:
            raise Fail('MISSING_PIN', 'pin %d (%s) occurs 0 times' % (n + 1, PIN_NAMES[n].decode()))
        if c > 1:
            raise Fail('DUPLICATE_PIN', 'pin %d (%s) occurs %d times' % (n + 1, PIN_NAMES[n].decode(), c))
    if placement_errors:
        raise Fail('PIN_PLACEMENT', placement_errors[0])
    for n in range(len(PINS)):
        if n not in pin_idx:
            raise Fail('PIN_PLACEMENT', 'pin %d (%s) occurs only inside a macro-1 branch' % (n + 1, PIN_NAMES[n].decode()))
    if not guards:
        raise Fail('NO_GUARD', 'candidate contains no guarded branch')
    stripped = b'\n'.join(out)
    info = {'guards': guards, 'pins': len(pin_idx), 'stripped': stripped, 'lines': lines,
            'pin_idx': {n: v[0] for n, v in pin_idx.items()}, 'plain': plain, 'else_arm': else_arm,
            'one_arm': one_arm, 'out_len': len(out), 'pin_order': pin_order}
    if s_bytes is not None and stripped != s_bytes:
        a, b = stripped.split(b'\n'), s_bytes.split(b'\n')
        k = next((j for j in range(min(len(a), len(b))) if a[j] != b[j]), min(len(a), len(b)))
        raise Fail('TEXT_DIFFERS', 'stripped candidate != S at stripped line %d (candidate %d lines, S %d lines)'
                   % (k + 1, len(a), len(b)))
    return info


def record_fail(f):
    return 'L_TEXT_IDENTITY FAIL assertion=%s detail=%s' % (f.assertion, f.detail.replace('\n', ' '))


def run_check(cand_path, s_path):
    try:
        with open(cand_path, 'rb') as fh:
            cand = fh.read()
        with open(s_path, 'rb') as fh:
            s_bytes = fh.read()
    except OSError as e:
        return None, Fail('INPUT', 'cannot read input: %s' % e)
    try:
        return analyze(cand, s_bytes), None
    except Fail as f:
        return None, f


# ----------------------------------------------------------------- controls
def mutations(info):
    """Yield (name, expected_assertion, mutated_lines or ('S', altered_s))."""
    L = info['lines']
    G = info['guards']

    def cp():
        return list(L)

    def first(idxs, pred):
        return next(i for i in idxs if pred(L[i]))

    ident = re.compile(rb'\b[A-Za-z_][A-Za-z_0-9]{3,}\b')
    plain_i = first(info['plain'], lambda l: l.lstrip().startswith(b'static ') and b'(' in l)
    m = cp(); m[plain_i] = m[plain_i].replace(b'static', b'statik', 1)
    yield 'ORDINARY_TOKEN_UNGUARDED', 'TEXT_DIFFERS', m
    else_i = first(info['else_arm'], lambda l: ident.search(l) and not l.lstrip().startswith((b'#', b'/', b'*')))
    mm = ident.search(L[else_i])
    m = cp(); m[else_i] = L[else_i][:mm.start()] + b'X' + L[else_i][mm.start() + 1:]
    yield 'ORDINARY_TOKEN_ELSE_ARM', 'TEXT_DIFFERS', m
    m = cp(); m.insert(plain_i, b'static int pgwt_extra_unguarded;')
    yield 'UNGUARDED_ADDITION', 'TEXT_DIFFERS', m
    m = cp(); del m[else_i]
    yield 'ELSE_ARM_LINE_DELETED', 'TEXT_DIFFERS', m
    for n in range(7):
        m = cp(); del m[info['pin_idx'][n]]
        yield 'OMIT_PIN[%d]' % (n + 1), 'MISSING_PIN', m
    for n in range(7):
        m = cp(); m.insert(info['pin_idx'][n] + 1, PINS[n])
        yield 'DUPLICATE_PIN[%d]' % (n + 1), 'DUPLICATE_PIN', m
    m = cp(); i = info['pin_idx'][0]; p = m.pop(i); m.append(p)
    yield 'PIN_MOVED_TO_END', 'PIN_PLACEMENT', m
    m = cp(); m[info['pin_idx'][1]] = PINS[1].replace(b'13u', b'14u')
    yield 'PIN_VALUE_ALTERED', 'MISSING_PIN', m
    g = G[0]
    m = cp(); m.insert(g['open'] + 1, PINS[0]); del m[info['pin_idx'][0] + 1]
    yield 'PIN_ONLY_INSIDE_GUARD', 'PIN_PLACEMENT', m
    m = cp(); del m[G[-1]['close']]
    yield 'GUARD_ENDIF_DELETED_LAST', 'UNBALANCED', m
    m = cp(); del m[G[0]['close']]
    yield 'GUARD_ENDIF_DELETED_FIRST', 'GUARD_NESTED', m
    gi = next(g for g in G if g['else'] is not None)
    m = cp(); del m[gi['else']]
    yield 'GUARD_ELSE_DELETED', 'TEXT_DIFFERS', m
    m = cp(); m.insert(gi['else'] + 1, b'#else')
    yield 'GUARD_DOUBLE_ELSE', 'DOUBLE_ELSE', m
    m = cp(); m[gi['else']] = b'#elif 1'
    yield 'GUARD_ELIF_REPLACES_ELSE', 'ELIF_IN_GUARD', m
    m = cp(); m.insert(gi['open'] + 1, b'#elif 1')
    yield 'GUARD_ELIF_INSERTED', 'ELIF_IN_GUARD', m
    m = cp(); m[g['open']] = b'#ifdef PGWT_P6_EXTERNAL_BUILD'
    yield 'GUARD_SPELLED_IFDEF', 'MACRO_SPELLING', m
    m = cp(); m[g['open']] = b'#if defined(PGWT_P6_EXTERNAL_BUILD)'
    yield 'GUARD_SPELLED_DEFINED_ONLY', 'MACRO_SPELLING', m
    m = cp(); m[g['open']] = GUARD + b' '
    yield 'GUARD_TRAILING_SPACE', 'MACRO_SPELLING', m
    m = cp(); m[g['open']] = b'#if PGWT_P6_EXTERNAL_BUILD == 1'
    yield 'GUARD_SPELLED_COMPARE', 'MACRO_SPELLING', m
    m = cp(); m.insert(plain_i, b'/* PGWT_P6_EXTERNAL_BUILD */')
    yield 'MACRO_IN_COMMENT_UNGUARDED', 'MACRO_SPELLING', m
    m = cp(); m.insert(plain_i, b'/* PGWT_P6_EXT\\\nERNAL_BUILD */')
    yield 'MACRO_SPLICED_IN_COMMENT', 'MACRO_SPELLING', m
    m = cp(); m.insert(gi['open'] + 1, GUARD)
    yield 'GUARD_NESTED_IN_GUARD', 'GUARD_NESTED', m
    m = cp(); m.insert(plain_i, b'#if 1'); m.insert(plain_i + 1, GUARD); m.insert(plain_i + 2, b'#endif'); m.insert(plain_i + 3, b'#endif')
    yield 'GUARD_INSIDE_OTHER_CONDITIONAL', 'GUARD_NESTED', m
    m = cp(); m.insert(len(m) - 1, b'#endif')
    yield 'EXTRA_ENDIF', 'UNBALANCED', m
    m = cp(); m.insert(plain_i, b'#else')
    yield 'STRAY_ELSE', 'UNBALANCED', m
    gb = next(g for g in G if g['else'] is not None and g['else'] - g['open'] > 1)
    m = cp(); m[gb['else'] - 1] = m[gb['else'] - 1] + b' \\'
    yield 'BS_BEFORE_ELSE', 'GUARD_CONTINUATION', m
    m = cp(); m[g['close'] - 1] = m[g['close'] - 1] + b' \\'
    yield 'BS_BEFORE_ENDIF', 'GUARD_CONTINUATION', m
    m = cp(); m[g['open'] - 1] = m[g['open'] - 1] + b' \\'
    yield 'BS_BEFORE_GUARD_OPEN', 'GUARD_CONTINUATION', m
    m = cp(); m[g['open']] = GUARD + b' \\'
    yield 'BS_ON_GUARD_LINE', 'MACRO_SPELLING', m
    m = cp(); m[g['close']] = b'#endif /* open'
    yield 'ENDIF_OPEN_COMMENT', 'GUARD_DIRECTIVE_FORM', m
    m = cp(); m[gi['else']] = b'#else /* open'
    yield 'ELSE_OPEN_COMMENT', 'GUARD_DIRECTIVE_FORM', m
    m = cp(); m[g['close']] = b'#endif int x;'
    yield 'ENDIF_JUNK', 'GUARD_DIRECTIVE_FORM', m
    m = cp(); m[gi['else']] = b'#else '
    yield 'ELSE_TRAILING_SPACE', 'GUARD_DIRECTIVE_FORM', m
    m = cp(); m.insert(g['open'] + 1, b'/* unclosed')
    yield 'COMMENT_OPEN_IN_BLOCK', 'GUARD_COMMENT', m
    m = cp(); m.insert(g['open'] + 1, b'static const char *pgwt_x = "unterminated;')
    yield 'STRING_OPEN_IN_BLOCK', 'GUARD_LITERAL', m
    m = cp(); m.insert(g['open'] + 1, b"static char pgwt_y = 'x;")
    yield 'CHAR_OPEN_IN_BLOCK', 'GUARD_LITERAL', m
    m = cp(); m.insert(g['open'] + 1, b'#if 0'); m.insert(g['open'] + 2, b'#elif 1'); m.insert(g['open'] + 3, b'#endif')
    yield 'ELIF_NESTED_IN_BRANCH', 'ELIF_NESTED', m
    m = cp(); m.insert(plain_i, b'#if 0'); m.insert(plain_i + 1, b'#elif 1'); m.insert(plain_i + 2, b'#endif')
    yield 'ELIF_UNGUARDED', 'ELIF_NESTED', m
    m = cp(); m.insert(plain_i, b'\r'); 
    yield 'CR_BYTE', 'BYTE_SANITY', m


def controls(cand_path, s_path, info):
    results = []
    tmp = tempfile.mkdtemp(prefix='strip-controls-')
    try:
        with open(s_path, 'rb') as fh:
            s_bytes = fh.read()
        trials = []
        for name, expected, lines in mutations(info):
            p = os.path.join(tmp, 'cand%02d.c' % len(trials))
            with open(p, 'wb') as fh:
                fh.write(b'\n'.join(lines))
            trials.append((name, expected, p, s_path))
        altered = os.path.join(tmp, 'S_altered.c')
        with open(altered, 'wb') as fh:
            fh.write(s_bytes[:-1] + (b'x' if s_bytes[-1:] != b'x' else b'y'))
        trials.append(('S_FILE_ALTERED', 'S_HASH', cand_path, altered))
        trials.append(('CANDIDATE_IS_S', 'MISSING_PIN', s_path, s_path))
        for name, expected, cpath, spath in trials:
            r = subprocess.run([sys.executable, '-B', os.path.abspath(__file__), cpath, spath],
                               capture_output=True, text=True)
            last = (r.stdout.strip().split('\n') or [''])[-1]
            got = re.search(r'FAIL assertion=(\w+)', last)
            if r.returncode != 0 and last.startswith('L_TEXT_IDENTITY FAIL ') and got and got.group(1) == expected \
                    and 'PASS' not in last:
                print('L_CONTROL strip %s RED reason=%s' % (name, expected))
                results.append(True)
            else:
                print('L_CONTROL strip %s NOT_RED expected=%s exit=%d last=%s' % (name, expected, r.returncode, last))
                results.append(False)
        # positive control: balanced comments and comment-like text in strings inside a branch must still PASS
        L = list(info['lines'])
        L.insert(info['guards'][0]['open'] + 1,
                 b'static const char *pgwt_p = "/* not a comment \\" // still a string"; /* real */ // it\'s fine')
        pp = os.path.join(tmp, 'benign.c')
        with open(pp, 'wb') as fh:
            fh.write(b'\n'.join(L))
        r = subprocess.run([sys.executable, '-B', os.path.abspath(__file__), pp, s_path], capture_output=True, text=True)
        last = (r.stdout.strip().split('\n') or [''])[-1]
        if r.returncode == 0 and last.startswith('L_TEXT_IDENTITY PASS '):
            print('L_CONTROL strip BENIGN_COMMENT_STRING_IN_BRANCH GREEN reason=balanced comments and strings still PASS')
            results.append(True)
        else:
            print('L_CONTROL strip BENIGN_COMMENT_STRING_IN_BRANCH NOT_GREEN exit=%d last=%s' % (r.returncode, last))
            results.append(False)
    finally:
        for fn in os.listdir(tmp):
            os.unlink(os.path.join(tmp, fn))
        os.rmdir(tmp)
    return results


def main(argv):
    args = [a for a in argv if a != '--controls']
    do_controls = len(args) != len(argv)
    if len(args) != 2 or any(a.startswith('--') for a in args):
        print('L_TEXT_IDENTITY FAIL assertion=USAGE detail=usage: strip.py CANDIDATE S_FILE [--controls]')
        return 2
    info, f = run_check(args[0], args[1])
    if f:
        print(record_fail(f))
        return 2 if f.assertion == 'INPUT' else 1
    if do_controls:
        res = controls(args[0], args[1], info)
        if not res or not all(res):
            print('L_TEXT_IDENTITY FAIL assertion=CONTROLS detail=%d of %d controls were not RED for their intended reason'
                  % (len(res) - sum(res), len(res)))
            return 1
        print('L_CONTROLS strip red=%d total=%d' % (sum(res), len(res)))
    print('L_TEXT_IDENTITY PASS guards=%d pins=%d' % (len(info['guards']), info['pins']))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
