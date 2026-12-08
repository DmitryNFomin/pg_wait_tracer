"""Input generators for separating feature-removal checks, without answers.

Current CPU components below construct wire loss sums; this does not qualify
the excluded writer's sampling or aggregation. Descriptor components enter the
reader itself. The oracle, never these generators, decides the result objects.
"""
import copy

FAMILIES=(0,1,3,4,7,8)


def removals(c):
    def failed(W,reasons,changes,kind='PERSISTENT'):
        return dict(type='FAILED',W=W,reasons=reasons,**{'class':kind},set=changes)
    pairs=[]
    def add(name,on,off,path,unchanged=()):
        pairs.append(dict(name=name,on=on,off=off,path=path,unchanged=unchanged))
    add('late',c.fixture([c.clean(5),c.clean(20),c.data([c.point(10)])]),
        c.fixture([c.clean(5),c.clean(20)]),'certificate.reason')
    gap=dict(kind=68,pid=7,seq=1,flags=24,ts=10,end=40,val=1)
    add('address',c.fixture([c.clean(5),c.data([gap]),c.clean(20)]),
        c.fixture([c.clean(5),c.clean(20)]),'certificate.reason')
    for family,index in enumerate(FAMILIES):
        for cpu in range(2):
            def current(present):
                components=[[0]*6 for _ in range(2)]
                components[cpu][family]=int(present)
                value=sum(row[family] for row in components)
                return c.fixture([c.clean(5),c.clean(20,**{'/loss/'+str(family):value})])
            add(f'loss-{family}-cpu-{cpu}',current(True),current(False),'last_clean.checkpoint')
            def baseline(present):
                return c.fixture([c.clean(20)],descriptor={'set':{f'/cpus/{cpu}/counters/{index}':int(present)}})
            add(f'baseline-{family}-cpu-{cpu}',baseline(True),baseline(False),'last_clean')
        add(f'loss-unavailable-{family}',c.fixture([c.clean(5),failed(20,['COUNTER_UNAVAILABLE'],
            {'/loss/'+str(family):None},'NOT_COMPLETED')]),c.fixture([c.clean(5),c.clean(20)]),'not_completed.count')
    for program in range(2):
        descriptor={'set':{'/programs/0/skip':5,'/programs/1/skip':5}}
        for label,value in (('increment',6),('reset',4)):
            add(f'skip-{program}-{label}',c.fixture([c.clean(5),c.clean(20,**{f'/skips/{program}':value})],descriptor=descriptor),
                c.fixture([c.clean(5),c.clean(20)],descriptor=descriptor),'last_clean.checkpoint')
        add(f'skip-{program}-unavailable',c.fixture([c.clean(5),failed(20,['COUNTER_UNAVAILABLE'],
            {f'/skips/{program}':None},'NOT_COMPLETED')]),c.fixture([c.clean(5),c.clean(20)]),'not_completed.count')
    # Opposite components: remove each input change independently, regenerating
    # the honest reason list. Equal totals alone cannot be the asserted result.
    descriptor={'set':{'/programs/0/skip':5,'/programs/1/skip':5}}
    cancel=c.fixture([failed(20,['COUNTER_DISCONTINUITY','PROGRAM_SKIPPED'],{'/skips/0':4,'/skips/1':6})],descriptor=descriptor)
    add('skip-cancel-decrease',cancel,c.fixture([failed(20,['PROGRAM_SKIPPED'],{'/skips/1':6})],descriptor=descriptor),'failure.reasons')
    add('skip-cancel-increase',cancel,c.fixture([failed(20,['COUNTER_DISCONTINUITY'],{'/skips/0':4})],descriptor=descriptor),'failure.reasons')
    for cpu in range(2):
        descriptor={'set':{'/cpus/0/counters/2':5,'/cpus/1/counters/2':5}}
        add(f'wake-{cpu}',c.fixture([c.clean(5),c.clean(20,**{f'/missing_wake/{cpu}':6})],descriptor=descriptor),
            c.fixture([c.clean(5),c.clean(20)],descriptor=descriptor),'split_checked_through',('certificate','failure','last_clean','cut'))
        add(f'wake-baseline-{cpu}',c.fixture([c.clean(20)],descriptor={'set':{f'/cpus/{cpu}/counters/2':None}}),
            c.fixture([c.clean(20)]),'split_checked_through',('certificate','failure','last_clean','cut'))
    for ring in range(2):
        descriptor={'set':{f'/rings/{ring}/producer':8,f'/rings/{ring}/consumer':8}}
        for component in ('target','reached'):
            add(f'ring-{ring}-{component}',c.fixture([c.clean(5),c.clean(20,**{f'/rings/{ring}/{component}':0})],descriptor=descriptor),
                c.fixture([c.clean(5),c.clean(20)],descriptor=descriptor),'last_clean.checkpoint')
    for field,reason in (('reader_errors','READER_ERROR'),('writer_errors','WRITE_ERROR')):
        add(field,c.fixture([c.clean(5),failed(20,[reason],{'/'+field:1})]),
            c.fixture([c.clean(5),c.clean(20)]),'failure')
    previous=c.fixture([c.clean(5),failed(10,['RECORD_LOSS'],{'/loss/0':1}),
                        failed(20,['RECORD_LOSS','PREVIOUS_FAILURE'],{'/loss/0':1})])
    omitted=copy.deepcopy(previous);omitted['blocks'][-1]['reasons'].remove('PREVIOUS_FAILURE')
    add('previous-failure',previous,omitted,'certificate.reason',('failure','last_clean','cut'))
    return pairs


NAMES={'late','address','skip-cancel-decrease','skip-cancel-increase','reader_errors','writer_errors','previous-failure'}
NAMES |= {f'{kind}-{family}-cpu-{cpu}' for kind in ('loss','baseline') for family in range(6) for cpu in range(2)}
NAMES |= {f'loss-unavailable-{family}' for family in range(6)}
NAMES |= {f'skip-{p}-{kind}' for p in range(2) for kind in ('increment','reset','unavailable')}
NAMES |= {f'{kind}-{cpu}' for kind in ('wake','wake-baseline') for cpu in range(2)}
NAMES |= {f'ring-{ring}-{component}' for ring in range(2) for component in ('target','reached')}
