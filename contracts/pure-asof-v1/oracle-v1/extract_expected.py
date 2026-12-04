#!/usr/bin/env python3
"""Compose the frozen r3 deliveries and limited r4 answers without rewriting either."""
import argparse
import copy
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
ORACLE = ROOT / 'oracle-v1'
MANIFESTS = {
    'sol': '628353ec395587dc26810770a9d8a8156e474cc0c0e38eca892ea84fc477cd85',
    'sonnet': 'cd17542fcae86142ed1542aaf219fe97417badcee3d5912bdaa6addab77d2999',
}
BASE_PIN = '12e21b26a5e65e2165569f4816b40969bfb36e044798c2210938bd50e924265c'
# Closed exceptions, keyed by supplied name and the frozen answered-against hash.
ANSWER_NEUTRAL_UPSTREAM = {
    ('CHECKPOINT-CONTRACT.md',
     '293a145191797733cd4c8115b898c5ae3ccaf93bbfdc5d0d4ef9cbc3f3105865'): {
        '89eb5b6e37037012b4255309a9149e982aee461774afd65a38a815dd19771d10': (
            'pure-checkpoint-v1 r5',
            'one declared limitation; no rule, scenario or answer change; REVISION-r5.md',
        ),
    },
}
PERMITTED = {
    '08-earlier-checkpoint-200': ('1/1', '1/2'),
    '10-d2-call-over-store': ('1/1', '1/2'),
    '14-d2-first-store-anchor': ('1/1', '1/2'),
    '16-d2-equal-stamp-snapshot': ('1/1', '1/2'),
    '65-unanchored-late-kind61': ('1/1', '1/2'),
    '69-anchored-extent-over-final-wait': ('1/1', '1/2'),
    '78-finished-after-retrospective-evidence': ('1/1', '1/2', '2/1', '2/2', '2/finished'),
    '82-finished-after-tail-only-retrospective': ('2/1', '2/finished'),
}
NEW = ('84-store-then-extent', '85-extent-then-call', '86-one-checkpoint-tail',
       '87-three-cleans-finish', '88-call-then-extent')
# Pinned directly from the delivered input bytes, independently of overlay inventories.
INPUT_PINS = {'scenarios/01-stop-bound-call.json': '55d121045a167966cc842b4ca0f5176dad95d8ba344179ec8e8599a353f36f40',
 'scenarios/02-finalization-record.json': 'd71e1b811d278737c30d5e37c5b848d0dfb94e6e5f9a684c2146dd89a88722b1',
 'scenarios/03-wake-sample-one.json': '8afe9736b05acb0239f53f3ff5f7ac7bf88ddf22bb9de2106cd75ecf618d3ca9',
 'scenarios/04-wake-sample-two.json': '8a9b636f24f6e296195d9a040b02e03dae602a26a74cd7ddd3ba3446ef4c8f74',
 'scenarios/05-finished-tail-word-a.json': '31133edca0d7e101b13569fe63dd66243fd1089c25feafa9b60e5ee782282f38',
 'scenarios/06-finished-tail-word-b.json': '9a295c9ef364f8fd28e271509030a6bd2f1c6dc34a81e9f850c81d97bee79d8c',
 'scenarios/07-earlier-checkpoint-140.json': 'e3998081c03b6975bf70b6d848f3939f2378fb3d254745d0b6d940296483c572',
 'scenarios/08-earlier-checkpoint-200.json': '8ee378c770a4a250e6fcfd8621a7879df6111b400ac784a18d482ee6e915fc7e',
 'scenarios/09-d2-call-across-w.json': 'e96243cebc7831d615d60a29fb7533cdd526ed7f92eb247cfabfb0152bd0e276',
 'scenarios/10-d2-call-over-store.json': '005fac1d237394a418dc08174a93bb1b8e44f23aa41b896014f12684bd9d6a9b',
 'scenarios/11-d2-late-kind66.json': '9aa746fba87f4ec8dcb783eb6a6c1c97181192a8d0ae762d9fd6f1be30baa184',
 'scenarios/12-d2-late-kind61.json': 'd1b93124ffa7fff3860093b8b7ddabcae368f7da1666f529c8819c1914c3f57d',
 'scenarios/13-d2-late-kind68.json': 'd3616024f1e1b399ffbcf8767338dbe9be1de44487b4a63e8f47d9043f210532',
 'scenarios/14-d2-first-store-anchor.json': 'b22381768f5c033897bd8fb59c3530b5c138d143b369afb520e7023397e691ec',
 'scenarios/15-d2-new-lifetime.json': '783a6b2c462656a263ee06cc8e00f0563c66e585aa06b6d80acc99da0cd7cf38',
 'scenarios/16-d2-equal-stamp-snapshot.json': '98554316065b7bb74a0b0b1db33c22ddcb5b3c3b23dbffe8b7cdf9da58928eab',
 'scenarios/17-d2-store-across-w.json': '67cdf12b6132423e5c43e964eaee47fb4822e3f3aa8077e650439e0a9d307764',
 'scenarios/18-header-only.json': '687815a388f00e33678f7803ca6701837102d05884d94e819e7b6026746703c7',
 'scenarios/19-data-without-checkpoint.json': '37d81077d2d0689a3ae266aec7fc8d270d1e799ed29555bb03c35d433b0ae382',
 'scenarios/20-empty-checkpoints.json': '41ed138b32ba9a7ea25d9f0daa8a2c5ce6bacff2b9ec3575ce9f48b53c70edb1',
 'scenarios/21-equality-before-frame.json': '1fc4100890c96eced3a624a3697c0649cbb63ac8b6254ae3d4095ca753732666',
 'scenarios/22-equality-after-frame.json': '6dda5a68ab97ecec83692a5674d37dbc22d95e60d56b1e94687b998d7c1dd961',
 'scenarios/23-late-record.json': '869e2e1ab96c0a631a90b19b9629b079449cbcdf844675439aaa20cf7c7c5a68',
 'scenarios/24-sequence-gap.json': '1d5f8b511196c74075b45b31646f278a703db9c6d72128e1abd96b27186c8b56',
 'scenarios/25-physical-reordering.json': '1d9ba561042eaef5d21ef99eee20aebe4f6023c69b2296567f5cf07b23b4db04',
 'scenarios/26-unsequenced-tail.json': 'f5a33aa52ff4d2ff73c2357b405f228fada261fd59c824adb543b0d260f32453',
 'scenarios/27-diagnostic-lifetime.json': 'cd27dd8778c5776ec047c8a31283a335a8ee7dbe5029f090b9e8955530cad853',
 'scenarios/28-first-store-open.json': '9e5a4501e53c1bf1bed53a7a6faa2d1bf37f348c7649086bf1320762ee1207ec',
 'scenarios/29-store-closed.json': 'b2c3ee000b4a6a078bfeed3668cfca88fca71f8d212c33d3b1af029d143d8a97',
 'scenarios/30-redundant-open-store.json': 'cdaa45568dee66d2ad0299ef13462b10808e4076e016ecf78a1b881aa6ecc95e',
 'scenarios/31-later-markers.json': '3e493d11b05b626339d4b9eb5f98504a213e06128c99c99e9e66b61428764bb5',
 'scenarios/32-zero-duration-call.json': '35b6a46e831c041e9fc143551d1e7f08aa038042323e732cffe2c6d8b515335c',
 'scenarios/33-exit-boundary.json': '0c503eda47d1d201987fe8827aa08193fa556555847d6538242bedbbf27754f1',
 'scenarios/34-pid-reuse.json': '2b667385dbe73f0cd0e456922a528937c96ab917b0f2bf9018c885e2dd4c01c1',
 'scenarios/35-zero-snapshots.json': '128feaf1ddb1201998d098214d3fc3efa69d722bb8edd2434b6847957a6794f5',
 'scenarios/36-snapshot-conflict.json': 'e8aa3f68944cb0f1ec546ce86f9794d37f90428640c4597b3a1c3c2b693457b5',
 'scenarios/37-total-regression.json': 'd25fe050f52f43166967ca27be21782adf65a06ac00001fc3ae7865793807c71',
 'scenarios/38-offcpu-over-segment.json': '821b141d61fcdc3f062202ccc30375663f21fe0c9e32734540399520fe909fd9',
 'scenarios/39-window-cuts.json': '988d7241fe7623782af70f97433b4e0cfe9aad0aa3963639d97822c30e3fe155',
 'scenarios/40-nonzero-wake-baseline.json': '95ecb8fd02f2bf6c408a9f3f94324ea735c6e4b27001fb6719bf89c95f852374',
 'scenarios/41-unavailable-wake-sample.json': 'a04262af2db9963e30005110be078e8a9491d686b97ee3c8fbe78bc9a11263bb',
 'scenarios/42-unavailable-wake-baseline.json': 'e6c88684bdd96be905585758e4de6d1d7ffa1d11d6dce36ad54a532dd4675bbb',
 'scenarios/43-restored-wake-sample.json': 'e6a3846a8b0486324e4f3cc3869f8fd6d6fa84cea59845fe194aba4dff098772',
 'scenarios/44-positive-run-counter.json': 'e93e59bbe22c27548f26f66524413a11d42bd098405a074191d4ecbd493da42f',
 'scenarios/45-persistent-record-loss.json': '050f3f154c2f794af85d5c9117acfd99cbf3898f03be4a08bbeb98c92500c2c4',
 'scenarios/46-incomplete-then-clean.json': 'abd4c619b81f33deafa2d3aadbdcca4873befd3a956f5a237fe583a93d06c798',
 'scenarios/47-failed-barrier-audit.json': '5019c73b2e8b993a29fa92a1935bddf4c4ff1358c33c471cff42b6075502bec9',
 'scenarios/48-final-close-error.json': '085cf936685297fd9122f95626d5caa3cf2dbd78f87ed374af792f76c2101723',
 'scenarios/49-terminal-without-final.json': '97282d645702279bb41fbcc26ea8b460a109e4790a9fda9c8e9ea3b3170c9f85',
 'scenarios/50-unknown-final-writer.json': 'fd2969b2540bdeb2da1b7988c87f0898ed1491237a1a91249e9c49c20dd9278d',
 'scenarios/51-unqualified-finished.json': '3865d324f4cfce4c791b0e211065777977193802898a0b635c784ea4592b661c',
 'scenarios/52-open-call-at-actual-stop.json': '40baf4a4e223bae1b749cb594714a623af75a9dd035153b25297d0d2c144ca1f',
 'scenarios/53-open-store-at-actual-stop.json': 'd9ec68d16ea82f6564b9b5f4038a2835036554316a46c4d8341c1d3fe5618ccc',
 'scenarios/54-source-closed.json': '6a2b693c6acfeaa78afb6b2cdaf92eb477486ce5100103592a6e3630c182e6ea',
 'scenarios/55-source-live.json': 'b02bb0ff155a2ca08a2ea133c289d7e214f0269c53ccb1498120bbf874281f87',
 'scenarios/56-source-unspecified.json': '6ce306d873d961a2893c4ed18dbe48837ad64d40154de8d579ab38434d6bbebc',
 'scenarios/57-torn-tail.json': 'f67290aef58ed2304d7d1b4b471e11666e76513353d1049a3f21cb1abc040228',
 'scenarios/58-corrupt-tail.json': 'ce6d2d3f9acc6dc7abac34b0187bfe9ea6542cba8b0a89d7179a8707c7ba308f',
 'scenarios/59-hook4-pending-mask.json': '78864d42294fb1a7d29ce2dbf9e11753393ac15113fdc47d2205b5e1eeefeab1',
 'scenarios/60-unknown-and-bounded-calls.json': '6b504b6a1f6269d2a95e0f503caf0c643b9880a043bd926b91461a658c2b1429',
 'scenarios/61-invalid-windows.json': '82c0247499be9e61559b9eb402f28692912040ca114724b7941d2169ba55fede',
 'scenarios/62-large-integers.json': '92ae424bab9cd7f4d2bcfe41a8bba574b27e7c890c3b2e8fdc5f6ed36bfd4b8e',
 'scenarios/63-three-silent-lifetimes.json': '4b0746af35ec496ece4ec0ce809505b021673470888089054f45e47f3eeb3c04',
 'scenarios/64-positive-counter-at-finish.json': 'b506d85b2686477a0199c153017f0a141e2d8df05e206951a97887640a28a061',
 'scenarios/65-unanchored-late-kind61.json': 'e9d92ffb09f4aaaffe468fdd3d802a4d756db7f63b2ef6b82bda193ae9c3f3f9',
 'scenarios/66-pointer-loss-counter.json': '2565490e67ff20a8890326ce385178130495f6a60fa66536d1ae2c95891272b0',
 'scenarios/67-clean-after-persistent-failure.json': '3509716d0a65a3487a1b6c3ca9d01b6bdb17cec9f52a3c5489d16486ea7769bc',
 'scenarios/68-final-without-terminal-live.json': 'a15bd7358f20cdf5ee86d758dd97ea51bf84decdf9d4b37c347094c4a89a68b5',
 'scenarios/69-anchored-extent-over-final-wait.json': '8cf786952f424769b9337c973d4ad85e490585076ed9de46d96982c1e02c6425',
 'scenarios/70-identical-pair-at-horizon.json': '57069fe3633f14f5039b5fdb0be5fc1b839ffb333c2d7da0778749ae6344776d',
 'scenarios/71-pid-reuse-across-checkpoint.json': '52836739be0857abbe2f667cc91d26338b6a44752580b7beaac17d8b22fec893',
 'scenarios/72-open-store-closed-by-other-word.json': 'cc7fc835471a1c0f8e96814f0f615fde0127f4d4cbd5e4e298bf5acdf88afa57',
 'scenarios/73-horizon-inside-segment.json': 'a6fb20d4c7a4e8066a30351dccb87b1e8fc5429613476de84f2940061e5cb74c',
 'scenarios/74-exited-lifetime-two-checkpoints.json': 'ad1f7b7eb9dca7e7c9b3ccd38a5937f078211a52b9c817e26626aec1a77368ec',
 'scenarios/75-stopped-latch-zero-counter-at-finish.json': '53880939346e7f47c24874626af5598d9da13aa78951e5f4b39419100951c2ff',
 'scenarios/76-invalid-window-on-ineligible.json': 'afe3e3afc16b525c262388d5dbc7ca99d0a60e0a70be9642854f667fbeb8042f',
 'scenarios/77-new-pair-at-conflicting-horizon.json': '89a12ac42763adc72013144048edea8e7b2a03c5e7ac249385cff5fda852cdbe',
 'scenarios/78-finished-after-retrospective-evidence.json': 'eebbc7e90d640e764bf916ad196d6b122792708b2663749a361c3b58597807ae',
 'scenarios/79-malformed-container.json': '8f10595e71b29d17456623100164eb55e231ae1c385b0b254915657fd74683af',
 'scenarios/80-terminal-before-checkpoint.json': 'eacd526499d812d64ce712b51ea39966c11d323db76bd46b53a5d6a05a4bf106',
 'scenarios/81-finished-after-late-record.json': '733b0b33e603bea378070daff2d1a11253d6bca73ddd45af61d43e71c9568c5c',
 'scenarios/82-finished-after-tail-only-retrospective.json': '9e38173a6fc1893d5871411ca64ebdf55c91e24c1dd09dd457ce4d7bb604bd6c',
 'scenarios/83-finished-after-checkpoint-schema-fault.json': 'b9b814aab03f252aedb3097799bd5328a3c7a8565b2cce6a18d3cdb656800d82',
 'scenarios/84-store-then-extent.json': 'e7ef01b4c2128d1c1513ee2e19d2bcfb6a8e8ff36fa3684ed6221b04906bcb82',
 'scenarios/85-extent-then-call.json': 'b1a4206ea18290399acfe4d16df76e471bd59fce64a7286350ecf5ea6792c788',
 'scenarios/86-one-checkpoint-tail.json': 'ed87fde4feab094a08069aca35f39ae4b74a23f93a4a534e4a7dc194faa8a22d',
 'scenarios/87-three-cleans-finish.json': '3f327a941a26d8ffc06a498a448eb34882cf4c762c1e66b3ddb651e15fcf6424',
 'scenarios/88-call-then-extent.json': 'a76ca81224b1deb5435ac8bdea789fe667ba35eb46d1500288c7f81353470a51'}
DOCUMENT_PINS = {'CONTRACT.md': 'fac3f8fb5b2e370bba727ae58b29e24c5d0ad25975ddc404d2da4b12f1cb979f',
 'oracle-v1/TASK-r3.md': '9d4e45fe0f1ac96abeadccee08115f122e41a960a7c0740abe015b8c5776ceb4',
 'oracle-v1/TASK-r4.md': '2bf29069cb0a625a3dbadc2909aa904e7609980bac3b77745b6a503f5ebabd13'}


def fail(message):
    raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            fail('duplicate JSON field ' + key)
        result[key] = value
    return result


def parse(text):
    def bad(value):
        fail('non-JSON constant ' + value)
    return json.loads(text, object_pairs_hook=unique, parse_constant=bad)


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False)


# R11 closed schemas. A '?' permits null, '[]' is a homogeneous array.
SCHEMAS = {
 'common': 'key:s scenario:s snapshot_index:n checkpoint:selector status:s reason:s? refusal_checkpoint:n? boundary_ns:n? split_checked_ns:n? labels:s[] lifetimes:unused',
 'O': 'current_checkpoint:selector source_disposition:s terminal_present:b final_writer_evidence_present:b stream_status:s? stream_reason:s? scan_stop:s certificate_reason:s? certificate_checkpoint:n? witness_record:n? failure_checkpoint:n? failure_reasons:s[] incomplete_count:n incomplete_since_ns:n? incomplete_reason:s?',
 'Q': 'observation_key:s window_index:n window:window checked_window_ns:n? unchecked_window_ns:n? totals:totals?',
 'OL': 'pid:n lifetime_index:n horizon_ns:n? exit_ns:n? qualifications:s[] annotation_state:s observations:observation[]',
 'QL': 'pid:n lifetime_index:n coverage:coverage labels:s[] rows:row[] segments:segment[] counts:counts',
 'coverage': 'start_ns:n? end_ns:n end_kind:s window_ns:n outside_envelope_ns:n reason:s?',
 'row': 'class:s word:n? ns:n final_ns:n scheduler:scheduler counts:named?',
 'segment': 'start_ns:n end_ns:n clipped_start_ns:n clipped_end_ns:n class:s word:n? cause:s? final:b split:triple? split_reasons:s[]',
 'scheduler': 'split_ns:n not_split_ns:n measured:triple total:triple reasons:s[]',
 'triple': 'on_cpu_ns:n? run_queue_ns:n? asleep_ns:n?',
 'counts': 'observed:six final:six', 'named': 'observed:pair final:pair',
 'pair': 'completed_waits:n point_events:n',
 'six': 'completed_waits:n point_events:n unclassified_calls:n ends_not_observed:n open_at_stop:n unattributed_completions:n',
 'observation': 'id:n kind:s word:n? word_status:s timing_source:s ownership:s call_family:s syscall:n? observed_at_ns:n start:fact end:fact end_upper:fact duration:fact end_status:s annotation:annotation labels:s[]',
 'fact': 'value:n? state:s', 'annotation': 'episode:n source_seqs:n[] notes:s[]',
 'totals': 'state:s rows:row[] counts:counts',
 'warning': 'checkpoint:n W_ns:n? W_state:s reason:s',
}


def fields(name):
    return dict(token.split(':') for token in SCHEMAS[name].split())


def typed(value, spec, where):
    if spec.endswith('?'):
        if value is None:
            return
        return typed(value, spec[:-1], where)
    if spec.endswith('[]'):
        if type(value) is not list:
            fail(where + ': wrong value type; expected array')
        for i, item in enumerate(value):
            typed(item, spec[:-2], f'{where}[{i}]')
        return
    if spec in SCHEMAS:
        return shape(value, fields(spec), where)
    valid = {'n': lambda: type(value) is int and value >= 0,
             's': lambda: type(value) is str,
             'b': lambda: type(value) is bool,
             'selector': lambda: value is None or value == 'finished' and type(value) is str or type(value) is int and value > 0,
             'window': lambda: True}  # R02 preserves even invalid original windows
    if spec not in valid or not valid[spec]():
        fail(f'{where}: wrong value type for {spec}: {value!r}')


def shape(value, required, where):
    if type(value) is not dict:
        fail(where + ': expected object')
    if set(value) != set(required):
        fail(f'{where}: missing fields {sorted(set(required)-set(value))}; unknown fields {sorted(set(value)-set(required))}')
    for key, spec in required.items():
        typed(value[key], spec, where + '.' + key)


def validate(value, kind, where):
    required = fields('common') | fields(kind)
    required['lifetimes'] = ('OL' if kind == 'O' else 'QL') + '[]'
    if kind == 'O' and value.get('status') == 'FINISHED_OK' and value.get('certificate_reason') is not None:
        required['live_checkpoint_warning'] = 'warning'
    shape(value, required, where)


def jsonl(path):
    result = []
    for n, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        if not line.strip():
            continue
        try:
            result.append(parse(line))
        except ValueError as error:
            fail(f'{path}:{n}: {error}')
    return result


def inventory():
    for name, pin in DOCUMENT_PINS.items():
        if sha(ROOT/name) != pin:
            fail(name + ': pinned input document hash mismatch')
    path = ORACLE / 'BASE-SHA256.tsv'
    if sha(path) != BASE_PIN:
        fail('BASE-SHA256.tsv: pinned base inventory mismatch')
    rows = list(csv.DictReader(path.open(), delimiter='\t'))
    names = [row['path'] for row in rows]
    actual = {str(p.relative_to(ORACLE)) for p in (ORACLE/'base-r3').rglob('*') if p.is_file()}
    if len(set(names)) != len(names) or set(names) != actual:
        fail('base-r3: missing, duplicate or extra base inventory files')
    for row in rows:
        if sha(ORACLE/row['path']) != row['sha256']:
            fail(row['path'] + ': pinned base hash mismatch')
    for name, pin in MANIFESTS.items():
        base = ORACLE/'base-r3'/name
        manifest = base/'MANIFEST.tsv'
        if sha(manifest) != pin:
            fail(str(manifest) + ': pinned manifest mismatch')
        found = set()
        for row in csv.DictReader(manifest.open(), delimiter='\t'):
            path = row['path']
            if path.startswith(('answers/', 'observations/')):
                if path in found or sha(base/path) != row['sha256']:
                    fail(str(base/path) + ': original manifest output mismatch')
                found.add(path)
            upstream = {'STREAM-CONTRACT.md':'pure-stream-v1', 'WAITS-CONTRACT.md':'pure-waits-v1',
                        'ACCOUNTING-CONTRACT.md':'pure-accounting-v1', 'CHECKPOINT-CONTRACT.md':'pure-checkpoint-v1'}
            if path in upstream:
                current = sha(ROOT.parent/upstream[path]/'CONTRACT.md')
                neutral = ANSWER_NEUTRAL_UPSTREAM.get((path, row['sha256']), {})
                if current != row['sha256'] and current not in neutral:
                    fail(path + ': original upstream contract hash mismatch')
            if path.startswith('scenarios/'):
                if sha(ROOT/path) != row['sha256']:
                    fail(path + ': original input hash mismatch')
        if len(found) != 166:
            fail(str(manifest) + ': incomplete original output inventory')
    scenarios = {str(p.relative_to(ROOT)) for p in (ROOT/'scenarios').rglob('*') if p.is_file()}
    if scenarios != set(INPUT_PINS):
        fail('scenarios/: missing or extra input files')
    for path, pin in INPUT_PINS.items():
        if sha(ROOT/path) != pin:
            fail(path + ': pinned input hash mismatch')


def required_new(scenario):
    f = parse((ROOT/'scenarios'/(scenario+'.json')).read_text())
    result = set()
    for si, cut in enumerate(f['snapshots']):
        blocks = f['container']['blocks'][:cut]
        ordinal = 0
        selectors = []
        for block in blocks:
            if block['type'] in ('CLEAN', 'FAILED'):
                ordinal += 1
                if block['type'] == 'CLEAN':
                    selectors.append(str(ordinal))
        if any(b['type']=='FINAL' or b['type']=='DATA' and any(r['kind']==78 for r in b['records']) for b in blocks):
            selectors.append('finished')
        for selector in selectors or ['null']:
            key = f'{si}/{selector}'
            result.add(key)
            result.update(f'{key}/{wi}' for wi in range(len(f['windows'])))
    return result


def load_layer(directory, scenarios):
    result = {}
    for kind, subdir in [('O', 'observations'), ('Q', 'answers')]:
        actual = {p.name for p in (directory/subdir).iterdir()}
        wanted = {s+'.jsonl' for s in scenarios}
        if actual != wanted:
            fail(f'{directory/subdir}: missing files {sorted(wanted-actual)}; extra files {sorted(actual-wanted)}')
        for scenario in sorted(scenarios):
            path = directory/subdir/(scenario+'.jsonl')
            for obj in jsonl(path):
                if type(obj) is not dict:
                    fail(str(path)+': expected object')
                key = obj.get('key')
                where = str(path)+'/'+str(key)
                validate(obj, kind, where)
                if obj['scenario'] != scenario:
                    fail(where+': wrong scenario identity')
                parts = key.split('/')
                if len(parts) != (2 if kind=='O' else 3):
                    fail(where+': wrong key identity')
                token = 'null' if obj['checkpoint'] is None else str(obj['checkpoint'])
                expected_key = f'{obj["snapshot_index"]}/{token}'
                if kind == 'Q':
                    if obj['observation_key'] != expected_key:
                        fail(where+': wrong observation identity')
                    expected_key += '/'+str(obj['window_index'])
                    fixture = parse((ROOT/'scenarios'/(scenario+'.json')).read_text())
                    wi = obj['window_index']
                    if wi >= len(fixture['windows']) or canonical(obj['window']) != canonical(fixture['windows'][wi]):
                        fail(where+': wrong query window')
                if key != expected_key:
                    fail(where+': key does not match identity fields')
                full = scenario+'/'+key
                if full in result:
                    fail(where+': duplicate identity')
                result[full] = obj
    return result


def compose(name):
    old = {Path(p).stem for p in INPUT_PINS if Path(p).stem not in NEW}
    base = load_layer(ORACLE/'base-r3'/name, old)
    if len(base) != 655:
        fail(name+': incomplete base identities')
    composed = copy.deepcopy(base)
    overlay = ORACLE/'overlay-r4'/name
    evaluator = 'answer-r4.py' if name == 'sol' else 'eval_private.py'
    allowed_files = {'witness-values.jsonl', 'DERIVATIONS.md', 'QUESTIONS.md', 'MANIFEST.tsv', evaluator}
    allowed_files.update(f'{d}/{s}.jsonl' for d in ('answers','observations') for s in NEW)
    actual_files = {str(p.relative_to(overlay)) for p in overlay.rglob('*') if p.is_file()}
    if actual_files != allowed_files:
        fail(f'{overlay}: missing or extra overlay files: {sorted(actual_files ^ allowed_files)}')
    allowed = {(s,k,'witness_record') for s,keys in PERMITTED.items() for k in keys}
    with (ROOT/'PERMITTED.tsv').open() as stream:
        reader = csv.DictReader(stream, delimiter='\t')
        if reader.fieldnames != ['scenario', 'key', 'field']:
            fail('PERMITTED.tsv: unknown or missing whitelist columns')
        supplied = list(reader)
    triples = [(r['scenario'],r['key'],r['field']) for r in supplied]
    if len(triples) != len(allowed) or set(triples) != allowed:
        fail('PERMITTED.tsv: exact pinned whitelist mismatch')
    seen = set()
    changes = 0
    for obj in jsonl(overlay/'witness-values.jsonl'):
        where = str(overlay/'witness-values.jsonl')+'/'+str(obj.get('scenario'))+'/'+str(obj.get('key')) if type(obj) is dict else str(overlay)
        shape(obj, {'scenario':'s','key':'s','witness_record':'n?'}, where)
        triple = obj['scenario'],obj['key'],'witness_record'
        if triple not in allowed:
            fail(where+': triple not permitted')
        if triple in seen:
            fail(where+': duplicate permitted identity')
        seen.add(triple)
        full = obj['scenario']+'/'+obj['key']
        if full not in base:
            fail(where+': missing base identity')
        changes += canonical(base[full]['witness_record']) != canonical(obj['witness_record'])
        composed[full]['witness_record'] = obj['witness_record']
    if seen != allowed:
        fail(str(overlay/'witness-values.jsonl')+': missing permitted identities '+str(sorted(allowed-seen)))
    for full, obj in base.items():
        changed = {f for f in obj if canonical(obj[f]) != canonical(composed[full][f])}
        scenario = obj['scenario']
        if changed and (changed != {'witness_record'} or (scenario,obj['key'],'witness_record') not in allowed):
            fail(full+': old-field change outside permitted triples')
    additions = load_layer(overlay, NEW)
    required = {s+'/'+k for s in NEW for k in required_new(s)}
    if set(additions) != required:
        fail(str(overlay)+': incomplete new answers; missing identities '+str(sorted(required-set(additions)))+'; extra identities '+str(sorted(set(additions)-required)))
    composed.update(additions)
    return composed, len(seen), changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    inventory()
    a, applied, changes = compose('sol')
    b, b_applied, b_changes = compose('sonnet')
    if set(a) != set(b):
        fail('composed answer sets: identity disagreement')
    for key in sorted(a):
        if canonical(a[key]) != canonical(b[key]):
            fail(key+': composed answer sets disagree')
    if (applied,changes) != (b_applied,b_changes):
        fail('answer sets: applied/changed counts differ')
    path = ROOT/'expected.json'
    if args.check:
        existing = parse(path.read_text())
        if type(existing) is not dict or set(existing) != set(a):
            fail('expected.json: frozen identity set differs')
        for key in sorted(a):
            if canonical(existing[key]) != canonical(a[key]):
                fail('expected.json/'+key+': frozen extraction differs')
    else:
        path.write_text(json.dumps(a,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(f'PASS: scenarios={len(INPUT_PINS)} objects={len(a)} permitted_fields_applied={applied} values_changed_against_base={changes} answer_sets=2 expected={"checked" if args.check else "written"}')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        print('FAIL: '+str(error),file=sys.stderr)
        sys.exit(1)
