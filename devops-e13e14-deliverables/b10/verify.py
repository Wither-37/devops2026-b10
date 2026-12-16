"""Offline demonstration of B10's archived A10 fix and rejected patch."""
from hashlib import sha256
import json
from pathlib import Path

archive = Path(__file__).parent/'evidence/20261208-b9d356d'
case = archive/'e14-a10'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def check(condition, what):
    if not condition:
        raise SystemExit('FAIL '+what)


def verify(path, expected):
    check(sha256(path.read_bytes()).hexdigest()==expected, path.name)


result = read(case/'result.json')
request = read(case/'request.json')
check(result['status']=='SUCCEEDED', 'terminal state')
print(result['job_id'],result['trace_id'])
check([s['name'] for s in result['stages']]==['draft','full-check','incremental-check','repair','recheck'],'stage order')
for stage in result['stages']:
    path = case/(stage['name']+'.json')
    verify(path,stage['artifact']['sha256'])
    report = read(path)
    commit = request['base' if stage['name']=='full-check' else 'target']
    check(report['commit']==commit and report['status']=='SUCCEEDED' and
          all(report[k]==result[k] for k in ('job_id','trace_id')),stage['name'])
    print(stage['name'],commit[:8],'SHA256 OK')
increment = read(case/'incremental-check.json')['data']
verify(case/'input-report.json',increment['sha256'])
check(any(f['type']=='MISSING' and f['dependency']=='feature.h' for f in increment['findings']),'missing feature.h')
repair = read(case/'repair.json')['data']
verify(case/'candidate.patch',repair['sha256'])
print((case/'candidate.patch').read_text(encoding='utf-8'))
check(repair['validation']==read(case/'validation.json') and repair['validation']['accepted'],'validation')
checks = repair['validation']['checks']
check(all(checks[k] for k in ('patch_applies','build','test','header_change','no_missing')),'repair checks')
final = read(case/'final-findings.json')
check(final==read(case/'recheck.json')['data']['result']['result'] and final['findings']==[],'recheck')
print('PASS accepted=true findings=[]')
bad = read(archive/'e13-c5/c5-result.json')
check(not bad['validation']['accepted'] and bad['validation']['rollback'] and bad['source_unchanged']
      and bad['before_makefile_sha256']==bad['after_makefile_sha256'],'C5 rollback')
print('PASS C5 rejected, original Makefile unchanged',bad['before_makefile_sha256'])

# The monitored run is a separate experiment, with a new job for each phase.
run = Path(__file__).resolve().parents[2]/'devops-microservice-deliverables/b10/evidence/49762486412'
observed = run/'observed-20261216T092023Z'
print('\nGitHub Actions 49762486412 / A10')
for phase, expected_up in [('normal', 1), ('down', 0), ('recovered', 1)]:
    folder = observed/phase
    state = read(folder/'status.json')
    task = read(folder/'result.json')
    job = state['job_id']
    check(job == task['job_id'] == read(folder/'repeated.json')['job_id']
          and state['trace_id'] == task['trace_id'], phase+' identity')
    metrics = read(folder/'prometheus.json')['data']['result']
    up = next(int(v['value'][1]) for v in metrics
              if v['metric']['__name__'] == 'up' and v['metric']['instance'] == 'draft:8080')
    check(up == expected_up, phase+' DRAFT up')
    check(state['status'] == task['status'] == ('SUCCEEDED' if up else 'FAILED'), phase+' status')
    if up:
        files = run/'e14-jobs'/job/'evidence'
        check([s['name'] for s in task['stages']] == [s['name'] for s in result['stages']], phase+' stages')
        for stage in task['stages']:
            artifact = stage['artifact']
            verify(files/artifact['uri'], artifact['sha256'])
        verify(files/'repair-work/candidate.patch', read(files/'repair.json')['data']['sha256'])
        check(read(files/'recheck.json')['data']['result']['result']['findings'] == [], phase+' recheck')
        detail = 'findings=[]'
    else:
        check(task['stage'] == 'draft' and task['error']['code'] == 'DOWNSTREAM_UNAVAILABLE'
              and task['attempts'] == 3 and not task['stages'], 'outage')
        detail = task['error']['code']+' attempts='+str(task['attempts'])
    print(phase, job[:12], 'DRAFT up='+str(up), state['status'], detail)
check(read(observed/'before.json') == read(observed/'after.json'), 'original repository')
print('PASS A10 normal / DRAFT unavailable / recovered')
