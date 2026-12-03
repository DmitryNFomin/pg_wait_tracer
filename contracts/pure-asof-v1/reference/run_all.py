#!/usr/bin/env python3
"""Require exact answers, all property lines and independent witness assertions."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT/'reference'
UPSTREAM = {'pure-accounting-v1/reference/accounting.py': 'c372f336920617f04c572d9babe99c631c43fd69673b9cef56538ef9364eb0fb',
 'pure-checkpoint-v1/reference/reader.py': 'a711f3a4272c6143622574783bd1800dce3369bf0381634fd7c108b2b0e2f06e',
 'pure-stream-v1/reference/validate.py': '02229107c22a310ac04591457aa507c8038ec9882bc93ed1595a527b1c04470e',
 'pure-waits-v1/reference/waits.py': 'dfb6cc89da3b625f26a2bf96a3245e5dd786e08885d558c032a16de9d635772d'}


def child(script,*args,cwd):
    result = subprocess.run([sys.executable,'-E','-B',str(script),*map(str,args)],
                            cwd=cwd,capture_output=True,text=True)
    if result.returncode:
        raise ValueError(f'{Path(script).name}: evaluator exit={result.returncode}: '+result.stdout.strip()+' '+result.stderr.strip())
    if 'AMBIGUOUS' in result.stdout or 'HARNESS_ERROR' in result.stdout:
        raise ValueError(Path(script).name+': evaluator error or ambiguity: '+result.stdout.strip())
    return result.stdout


def qualification():
    # This mode is a child running in an external temporary directory.
    sys.path.insert(0,str(REFERENCE))
    import asof
    import witness_check
    fixtures = {p.stem:json.loads(p.read_text()) for p in (ROOT/'scenarios').glob('*.json')}
    rebatch_checks=0
    for name in sorted(fixtures):
        if int(name[:2])<84:
            continue
        original = fixtures[name]
        changed = copy.deepcopy(original)
        blocks=[]
        cuts={0:0}
        for i,block in enumerate(original['container']['blocks'],1):
            if block['type']=='DATA' and block['records']:
                blocks.extend(dict(type='DATA',records=[copy.deepcopy(r)]) for r in block['records'])
            else:
                blocks.append(copy.deepcopy(block))
            cuts[i]=len(blocks)
        changed['container']['blocks']=blocks
        changed['snapshots']=[cuts[n] for n in original['snapshots']]
        before,_=asof.evaluate_fixture(original)
        after,_=asof.evaluate_fixture(changed)
        if asof.encoded(before)!=asof.encoded(after):
            raise ValueError('REBATCH: '+name+': changed objects')
        rebatch_checks += len(before)
    if rebatch_checks != 92:
        raise ValueError('REBATCH: incomplete coverage '+str(rebatch_checks))
    print(f'REBATCH checks={rebatch_checks} violations=0')
    source=(REFERENCE/'asof.py').read_text()
    target="return dict(reason='RETROACTIVE_EVIDENCE', witness_record=min(failures, default=None))"
    if source.count(target)!=1:
        raise ValueError('mutation source: witness selector not unique')
    variants={
      'M88': "return dict(reason='RETROACTIVE_EVIDENCE', witness_record=min(failures + ([min(added)] if preservation_failed and added else []), default=None))",
      'M99': "return dict(reason='RETROACTIVE_EVIDENCE', witness_record=min(failures, default=min(added, default=None)))",
      'M100': "return dict(reason='RETROACTIVE_EVIDENCE', witness_record=None if preservation_failed else min(failures, default=None))",
      'M101': "return dict(reason='RETROACTIVE_EVIDENCE', witness_record=min(failures, default=None)) if failures else None",
      'M102_HIGH': "return dict(reason='RETROACTIVE_EVIDENCE', witness_record=max(failures, default=None))",
      'M102_FIRST_LIFETIME': "return dict(reason='RETROACTIVE_EVIDENCE', witness_record=next((min(i for i in failures if new_ids[i] == key) for key in previous['prepared'] if any(new_ids[i] == key for i in failures)), None))",
    }
    original_retrospective=asof.retrospective
    for name,replacement in variants.items():
        namespace=dict(asof.__dict__)
        # Compile and execute an isolated evaluator version, preserving imports.
        exec(compile(source.replace(target,replacement),f'<{name}>','exec'),namespace)
        asof.retrospective=namespace['retrospective']
        # Snapshot methods resolve globals in the original module. Only the
        # retrospective implementation changes; no expected value is generated.
        runs=[]
        for fixture in fixtures.values():
            answer,_=asof.evaluate_fixture(fixture)
            runs.append((fixture,answer))
        try:
            witness_check.check_runs(runs,emit=False)
        except ValueError as error:
            print(f'{name} caught=1 {error}')
        else:
            raise ValueError(name+': survived N_WITNESS')
        finally:
            asof.retrospective=original_retrospective


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--qualification-worker',action='store_true')
    args=parser.parse_args()
    if args.qualification_worker:
        qualification()
        return
    for rel,pin in UPSTREAM.items():
        if hashlib.sha256((ROOT.parent/rel).read_bytes()).hexdigest()!=pin:
            raise ValueError(rel+': upstream reference pin mismatch')
    extraction=runpy.run_path(str(ROOT/'oracle-v1/extract_expected.py'))
    parse,canonical,validate=map(extraction.__getitem__,('parse','canonical','validate'))
    expected=parse((ROOT/'expected.json').read_text())
    paths=sorted((ROOT/'scenarios').glob('*.json'))
    if len(paths)!=88 or type(expected) is not dict or len(expected)!=747:
        raise ValueError('expected.json/scenarios: require 88 scenarios and 747 objects')
    actual={}
    with tempfile.TemporaryDirectory(prefix='pure-asof-r4-') as temporary:
        temp=Path(temporary)
        for path in paths:
            answer=parse(child(REFERENCE/'asof.py','--scenario',path,cwd=temp))
            if type(answer) is not dict:
                raise ValueError(path.name+': evaluator did not return an identity map')
            for key,obj in answer.items():
                full=path.stem+'/'+key
                validate(obj,'Q' if 'window_index' in obj else 'O',full)
                if obj['key']!=key or obj['scenario']!=path.stem:
                    raise ValueError(full+': evaluator identity mismatch')
                actual[full]=obj
            (temp/(path.stem+'.json')).write_text(json.dumps(answer))
        witness=child(REFERENCE/'witness_check.py',temp,cwd=temp)
        names=[]
        for line in witness.splitlines():
            print(line)
            match=re.fullmatch(r'N_WITNESS checks=([0-9]+) violations=0',line)
            if match:
                names.append(int(match[1]))
        if len(names)!=1 or names[0]==0:
            raise ValueError('N_WITNESS: missing, duplicate or empty denominator')
        if set(actual)!=set(expected):
            raise ValueError('expected.json: identity sets differ; missing '+str(sorted(set(expected)-set(actual)))+' extra '+str(sorted(set(actual)-set(expected))))
        for key,obj in actual.items():
            if canonical(obj)!=canonical(expected[key]):
                raise ValueError('expected.json/'+key+': reference result differs')
        properties=child(REFERENCE/'asof.py','--properties',ROOT/'scenarios',cwd=temp)
        wanted={f'P{i:02}' for i in range(1,21)}|{'P12_WARNING'}
        seen=set()
        for line in properties.splitlines():
            print(line)
            match=re.fullmatch(r'(P[0-9]{2}(?:_WARNING)?) checks=([0-9]+) violations=([0-9]+)',line)
            if not match or match[1] not in wanted or match[1] in seen or int(match[3]):
                raise ValueError('property violation, duplicate or malformed line: '+line)
            seen.add(match[1])
        if seen!=wanted:
            raise ValueError('properties: missing lines '+str(sorted(wanted-seen)))
        print(child(Path(__file__),'--qualification-worker',cwd=temp).strip())
    print(f'PASS: scenarios={len(paths)} objects={len(actual)} matched={len(actual)} properties={len(seen)} violations=0')


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,KeyError,TypeError) as error:
        print('FAIL: '+str(error),file=sys.stderr)
        sys.exit(1)
