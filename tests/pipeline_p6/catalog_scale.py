"""Growing real row cardinality, with complete streaming JSON comparison."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

from pipeline_p0.protocol import equal, InfrastructureError
from pipeline_p6 import cases, mutants


class JSONStream:
    def __init__(self, stream):
        self.stream, self.buffer, self.at, self.eof = stream, '', 0, False
        self.decoder = json.JSONDecoder(object_pairs_hook=self.pairs)

    @staticmethod
    def pairs(items):
        answer = {}
        for key,value in items:
            if key in answer:
                raise InfrastructureError('catalog duplicate JSON key '+key)
            answer[key] = value
        return answer

    def fill(self):
        self.buffer = self.buffer[self.at:]
        self.at = 0
        part = self.stream.read(4096)
        self.eof = not part
        self.buffer += part

    def whitespace(self):
        while True:
            while self.at<len(self.buffer) and self.buffer[self.at].isspace():
                self.at += 1
            if self.at<len(self.buffer) or self.eof:
                return
            self.fill()

    def punctuation(self, wanted):
        self.whitespace()
        equal(wanted,self.buffer[self.at:self.at+1],'catalog JSON punctuation')
        self.at += 1

    def value(self):
        self.whitespace()
        while True:
            try:
                value,end = self.decoder.raw_decode(self.buffer,self.at)
                self.at = end
                return value
            except json.JSONDecodeError as error:
                if self.eof:
                    raise InfrastructureError('catalog incomplete JSON: '+str(error)) from error
                self.fill()

    def summary(self, head, rows, digest):
        self.punctuation('{')
        seen = set()
        while True:
            key = self.value()
            if key in seen:
                raise InfrastructureError('catalog duplicate top-level key')
            seen.add(key)
            self.punctuation(':')
            if key=='rows':
                self.punctuation('[')
                count = 0
                for wanted in rows:
                    if count:
                        self.punctuation(',')
                    actual = self.value()
                    equal(wanted,actual,'catalog complete independent row '+str(count))
                    digest.update(json.dumps(actual,sort_keys=True,separators=(',',':')).encode())
                    count += 1
                self.punctuation(']')
            else:
                if key not in head:
                    raise InfrastructureError('catalog unexpected summary key '+str(key))
                actual = self.value()
                equal(head[key],actual,'catalog complete independent '+key)
                digest.update(json.dumps([key,actual],sort_keys=True,separators=(',',':')).encode())
            self.whitespace()
            if self.buffer[self.at:self.at+1]=='}':
                self.at += 1
                break
            self.punctuation(',')
        equal(set(head)|{'rows'},seen,'catalog complete summary keys')

    def finish(self):
        self.whitespace()
        equal('',self.buffer[self.at:],'catalog no extra output')


def run(binary, n, directory):
    started, load = time.monotonic(),os.getloadavg()
    path = directory/('catalog-'+str(n)+'.jsonl')
    with path.open('w') as stream:
        process = subprocess.run([str(binary),'--p6-catalog-scale',str(n)],cwd=directory,
            stdout=stream,stderr=subprocess.PIPE,text=True,timeout=600)
    if process.returncode:
        raise InfrastructureError('catalog execution (not a kill): '+process.stderr)
    digest = hashlib.sha256()
    with path.open() as stream:
        reader = JSONStream(stream)
        sample = reader.value()
        equal(n,sample['N'],'catalog request identity')
        if sample['status']=='OK':
            equal(n+1,sample['W_observations'],'catalog complete typed W observations')
            for trailing in (False,True):
                head,rows = cases.catalog_scale_parts(n,trailing)
                reader.summary(head,rows,digest)
            sample.update(reader.value())
            sample['numerical_hash'] = digest.hexdigest()
            equal(0,sample['used'],'catalog cleanup')
            for work in sample['queries']:
                if not 0<sum(work)<=128*(n+7)*cases.logarithm(n+3):
                    raise AssertionError('CATALOG_QUERY row-bound exceeded')
            if not n<sample['before']<=sample['retained']<=sample['peak']<=1073741824:
                raise AssertionError('CATALOG_CHARGE real row cardinality must be charged within cap')
        else:
            equal('LIMIT',sample['status'],'catalog clean execution refusal')
            equal(1073741824,sample['cap'],'catalog cap is the production round-1 cap')
            equal(True,sample['candidate_null'],'catalog failed operation cannot publish candidate')
            equal(0,sample['used'],'catalog refusal cleanup')
            if sample['phase'] not in ('initial_B','resume') or not 0<sample['requested'] or sample['peak']>sample['cap']:
                raise AssertionError('CATALOG_LIMIT requires an actual capped allocation refusal')
            if sample['phase']=='resume':
                equal(True,sample['trusted_survived'],'catalog trusted replay after refused resume')
        reader.finish()
    path.unlink()
    print('CATALOG_SAMPLE '+json.dumps(sample,sort_keys=True)+
          ' elapsed_seconds='+str(round(time.monotonic()-started,3))+
          ' load_start='+str(load)+' load_end='+str(os.getloadavg()),flush=True)
    return sample


def measurement(sample):
    n = sample['N']
    return dict(route='READY',label='catalog:'+str(n),n=n,d=1,t=4,work=sample['work'],
        bound=128*(1+4+1)*cases.logarithm(n+3)+8*sample['work'][2])


def suite(work, binary, compiler, build, controls):
    samples = [run(binary,n,work) for n in (100000,1000000)]
    equal('OK',samples[0]['status'],'catalog semantic/append depth must reach 100k')
    cases.append_work_assertion([measurement(s) for s in samples if s['status']=='OK'])
    if controls:
        root = Path(__file__).resolve().parents[2]
        source = (root/'src/core/pure_accounting.c').read_text()
        anchor = '    live_row *rows=s->rows.p;uint64_t wanted=live_key(key);size_t lo=0,hi=s->rows.n;'
        equal(1,source.count(anchor),'catalog lookup control unique anchor')
        replacement = anchor+'''
    if (s->base) {
        pgwt_a_mutant_reached();
        for (size_t i=0;i<s->rows.n;++i) {
            PGWT_LIFE_WORK(0,1);
            if (live_key(rows[i].key)==wanted) return &rows[i];
        }
        return NULL;
    }'''
        directory = work/'catalog-linear-lookup';directory.mkdir()
        path = directory/'pure_accounting.c';path.write_text(source.replace(anchor,replacement))
        changed_binary = build(directory,compiler,accounting_source=path)
        changed = run(changed_binary,100000,directory)
        equal('OK',changed['status'],'catalog control must return complete numerical objects')
        print(mutants.counter_decision('CONTROL-catalog-linear-lookup',[measurement(changed)],
            cases.append_work_assertion,'APPEND_WORK',executed=True,reached=changed['reached'],
            numerical_equal=changed['numerical_hash']==samples[0]['numerical_hash'],
            expected_witness=100000,actual_witness=changed['N'])+
            ' complete_independent_rows_and_typed_W=equal',flush=True)
    print('CATALOG_SCALE PASS records=100000,1000000 complete_rows=streamed real_cardinality=charged '
          'clean_LIMIT_separate_from_semantic_depth results='+','.join(s['status'] for s in samples),flush=True)
