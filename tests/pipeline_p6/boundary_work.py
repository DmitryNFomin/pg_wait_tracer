"""Run the original P2 scale controls with their original work predicates."""
from contextlib import redirect_stdout
import io
import os
from pathlib import Path
import re
import shutil

import ordinary_accounting as OA
from ordinary_product import extract


def measure(work, candidate, rows, translations=None):
    translations = translations or {}
    tree = work / 'tree'
    extract(candidate, tree, prefixes=('src/core/',))
    shutil.copytree(OA.ROOT / 'tests/pipeline_p2', tree / 'tests/pipeline_p2')
    p2 = OA.module(OA.ROOT / 'tests/test_pipeline_p2.py', 'g1_original_work')
    stream, waits = p2.oracle_modules()
    p2.ROOT = tree
    clean = work / 'clean';clean.mkdir()
    # This is the complete original positive scale run, including numerical
    # object checks. A baseline work failure can never qualify a mutant.
    p2.scale_test(clean, stream, waits)
    result = {}
    for row in rows:
        if row['source'] != 'runner-local' or row['name'] not in (
                'quadratic', 'interval-pruning', 'failure-lower-bound'):
            continue
        key = 'W:' + row['id']
        original = row['edits']
        proposed = translations.get(key, {}).get('edits', original)
        OA.require(len(original) == len(proposed), 'PATCH_RECEIPT_COMPLETE ' + key)
        edits = [(old, new) for old, new in zip(original, proposed) if old['target'] == 'pure_waits.c']
        source = (tree / 'src/core/pure_waits.c').read_text()
        for _, edit in edits:
            OA.require(source.count(edit['anchor']) == 1, 'WORK_TRANSLATED_ANCHOR ' + key)
            source = source.replace(edit['anchor'], edit['replacement'],
                                    edit.get('replacement_limit', edit.get('limit', 1)))
        used = set()
        class Source(str):
            def count(self, before, *args):
                matching = [new['anchor'] for old, new in edits if old['anchor'] == before]
                OA.require(len(set(matching)) <= 1, 'WORK_TRANSLATION_AMBIGUOUS ' + key)
                return str(self).count(matching[0] if matching else before, *args)
            def replace(self, before, after, count=-1):
                matching = [(index, new) for index, (old, new) in enumerate(edits)
                            if old['anchor'] == before and old['replacement'] == after]
                OA.require(len(matching) <= 1, 'WORK_TRANSLATION_AMBIGUOUS ' + key)
                if matching:
                    index, edit = matching[0]
                    OA.require(index not in used, 'WORK_DUPLICATE_EDIT ' + key)
                    used.add(index);before, after = edit['anchor'], edit['replacement']
                return str(self).replace(before, after, count)
        directory = work / row['name'];directory.mkdir()
        original_read = Path.read_text
        def read(path, *args, **kwargs):
            text = original_read(path, *args, **kwargs)
            return Source(text) if path.is_relative_to(directory) and path.name == 'pure_waits.c' else text
        output = io.StringIO()
        assertion = None
        failure = None
        try:
            Path.read_text = read
            with redirect_stdout(output):
                p2.scale_test(directory, stream, waits, quadratic=row['name'] == 'quadratic',
                              regression=None if row['name'] == 'quadratic' else row['name'])
        except AssertionError as error:
            expected = 'WORK growth' if row['name'] == 'quadratic' else 'WORK constant'
            OA.require(str(error).startswith(expected), 'WORK_CONTROL_UNRELATED ' + str(error))
            assertion = expected
            failure = str(error)
        finally:
            Path.read_text = original_read
        OA.require(assertion is not None, 'WORK_CONTROL_SURVIVED ' + key)
        OA.require(used == set(range(len(edits))), 'WORK_ORDERED_RECEIPT_COMPLETE ' + key)
        samples = []
        for line in output.getvalue().splitlines():
            match = re.match(r'SCALE shape=(\w+) records=(\d+) .* work=(\d+) ', line)
            if match:
                samples.append(dict(shape=match[1], records=int(match[2]), work=int(match[3])))
        # A WORK_LIMIT failure is the original constant predicate and may
        # stop before a SCALE sample is printed. Preserve that distinction.
        result[key] = dict(built=True, reached=True, killed=True,
                           original_named_assertion=assertion, failure=failure, samples=samples)
        print('BOUNDARY_WORK RED key=' + key + ' built=1 reached=1 assertion=' + assertion, flush=True)
    OA.require(len(result) == 3, 'WORK_CONTROL_POPULATION')
    return result
