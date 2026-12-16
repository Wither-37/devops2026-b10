"""Exercise the monitored A10 route in an isolated Compose project."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import uuid

from orchestrate import ROOT, digest, save

COMPOSE = ['docker', 'compose', '-p', os.environ['COMPOSE_PROJECT_NAME'],
           '-f', 'labs/e13e14/compose.yaml', '-f', 'labs/e13e14/monitoring.yaml']
API = 'http://127.0.0.1:18085/v1/jobs'


def compose(*args):
    return subprocess.check_output([*COMPOSE,*args], cwd=ROOT, text=True)


def fetch(url, body=None):
    data = json.dumps(body).encode() if body else None
    with urlopen(Request(url, data, {'Content-Type':'application/json'}), timeout=10) as response:
        return json.load(response)


def observe(out, expected):
    for _ in range(45):
        try:
            response = fetch('http://127.0.0.1:19091/api/v1/query?' + urlencode({'query':
                'up{job="e14"} or lab_jobs_total{job="e14"} or lab_job_duration_seconds_sum{job="e14"}'}))
            values = response['data']['result']
            up = {v['metric']['instance']:int(v['value'][1]) for v in values if v['metric']['__name__']=='up'}
            counts = {v['metric']['status']:int(v['value'][1]) for v in values if 'status' in v['metric']}
            if up == {f'{name}:8080':int(name!='draft' or expected) for name in
                      ['api','draft','buildchecker','echecker','mdfixer']} and counts == metrics():
                save(out, response)
                return
        except OSError:
            pass
        time.sleep(1)
    raise RuntimeError(f'Prometheus targets or counters did not converge: {out}')


def metrics():
    with urlopen('http://127.0.0.1:18085/metrics',timeout=5) as response:
        return {line.split('"')[1]:int(line.split()[-1]) for line in response.read().decode().splitlines()
                if line.startswith('lab_jobs_total{')}


def submit(case, request, folder):
    out = folder/case
    body = {'input':request,'idempotency_key':uuid.uuid4().hex}
    save(out/'request.json',body)
    before = metrics()
    first = fetch(API,body)
    repeated = fetch(API,body)
    save(out/'submitted.json',first)
    save(out/'repeated.json',repeated)
    jid = first['job_id']
    assert repeated['job_id']==jid
    deadline = time.monotonic()+1000
    while time.monotonic()<deadline:
        state = fetch(API+'/'+jid)
        save(out/'status.json',state)
        if state['status'] not in ('QUEUED','RUNNING'):
            break
        time.sleep(1)
    result = fetch(API+'/'+jid+'/artifacts')
    save(out/'result.json',result)
    print(case, jid, state, flush=True)
    assert result['job_id']==jid and result['trace_id']==state['trace_id']
    assert (result['base_commit'],result['target_commit'])==(request['base'],request['target'])
    expected = 'FAILED' if case=='down' else 'SUCCEEDED'
    assert state['status']==result['status']==expected, result.get('error')
    before[expected]+=1
    assert metrics()==before
    if case=='down':
        assert (state['stage'],state['error']['code'],state['attempts'])==('draft','DOWNSTREAM_UNAVAILABLE',3)
        assert not result['stages']
    else:
        assert [s['name'] for s in result['stages']]==['draft','full-check','incremental-check','repair','recheck']
        evidence = ROOT/'work/e14-jobs'/jid/'evidence'
        for stage in result['stages']:
            path = evidence/stage['artifact']['uri']
            assert digest(path)==stage['artifact']['sha256']
            envelope = json.loads(path.read_text())
            assert envelope['job_id']==jid and envelope['trace_id']==state['trace_id']
            assert envelope['commit']==request['base' if stage['name']=='full-check' else 'target']
        def data(name):
            return json.loads((evidence/(name+'.json')).read_text())['data']
        assert any(f['type']=='MISSING' and f['dependency']=='feature.h' for f in data('incremental-check')['findings'])
        assert data('repair')['validation']['accepted']
        assert digest(evidence/'repair-work/candidate.patch')==data('repair')['sha256']
        assert data('recheck')['result']['result']['findings']==[]
    observe(out/'prometheus.json',case!='down')
    return jid


def main():
    folder = ROOT/'work'/('observed-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
    folder.mkdir(parents=True)
    print(folder,flush=True)
    request = json.loads((ROOT/'data/real-request.json').read_text())
    source = ROOT/'data/real-project'
    def snapshot():
        return [subprocess.check_output(['git',*args],cwd=source,text=True)
                for args in (['rev-parse','HEAD'],['status','--porcelain'])]
    original = snapshot()
    save(folder/'before.json',original)
    (folder/'services.txt').write_text(compose('ps')+compose('images'))
    observe(folder/'ready.json',True)
    normal = submit('normal',request,folder)
    try:
        compose('stop','draft')
        observe(folder/'offline.json',False)
        down = submit('down',request,folder)
    finally:
        compose('up','-d','--wait','--no-deps','draft')
    observe(folder/'online.json',True)
    recovered = submit('recovered',request,folder)
    assert len({normal,down,recovered})==3
    logs = compose('logs','--no-color','--timestamps','api','draft','buildchecker','echecker','mdfixer')
    (folder/'services.log').write_text(logs)
    for jid in (normal,down,recovered):
        trace = [line for line in logs.splitlines() if jid in line]
        (folder/(jid+'.log')).write_text('\n'.join(trace)+'\n')
        assert sum('"event": "service_call"' in line and '"role": "draft"' in line for line in trace)==(3 if jid==down else 1)
    after = snapshot()
    save(folder/'after.json',after)
    assert after==original
    print('PASS A10 normal / DRAFT unavailable / recovered',flush=True)


if __name__=='__main__':
    main()
