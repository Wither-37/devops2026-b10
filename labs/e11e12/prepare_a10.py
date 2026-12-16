"""Add the A10 historical dataset and two controlled experiment requests."""
import argparse
import json
from pathlib import Path
import subprocess

from pipeline import ROOT, save
from lab import commit

BASE_IMAGE = 'docker.m.daocloud.io/library/python:3.13-slim'
BASE_DIGEST = 'sha256:70729b46c69b4f1e97c4822c1af3df53a1476cf5ddc6c087c0c10bc3a5678c2f'


def make_candidate(broken, *, debian_default=False):
    first, rest = broken.split('\n', 1)
    if first not in ('FROM ' + BASE_IMAGE, 'FROM python:3.13-slim'):
        raise ValueError('Unexpected A10 base image')
    mirror = "" if debian_default else (
        "sed -i 's|http://deb.debian.org|https://mirrors.aliyun.com|g' "
        "/etc/apt/sources.list.d/debian.sources && ")
    install = (f"RUN {mirror}apt-get -o Acquire::Retries=1 update "
               "&& apt-get install -y --no-install-recommends build-essential && rm -rf /var/lib/apt/lists/*")
    return f'{first}@{BASE_DIGEST}\n{install}\n{rest}'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--debian-default', action='store_true', help='Keep the image APT sources on GitHub runners')
    args = parser.parse_args()
    data = ROOT / 'data'
    sample = data / 'integration-sample'
    req = json.loads((sample / 'e12.json').read_text())
    # The request carries container paths (/course/...); host-side writes must use ROOT.
    project = ROOT / 'data/integration-sample/repo'
    if (data / 'real-project').exists():
        raise SystemExit('A10 dataset already prepared')
    bundle = ROOT / 'devops-e3-deliverables/evidence/20261009-175307-177907/baseline.bundle'
    repo = data / 'real-project'
    subprocess.run(['git', 'clone', '-b', 'baseline', str(bundle), str(repo)], check=True)
    def revision(name):
        return subprocess.check_output(['git', 'rev-parse', name], cwd=repo, text=True).strip()
    base, target = revision('C0'), revision('C1')
    assert revision('C1^') == base
    candidate = data / 'real-candidate.Dockerfile'
    broken = (ROOT / 'labs/e11e12/a10-e3/Dockerfile.broken').read_text()
    candidate.write_text(make_candidate(broken, debian_default=args.debian_default))
    save(data / 'real-request.json', dict(mode='e12', profile='a10-e3', repo=str(repo), base=base,
         target=target, candidate=str(candidate), expected_output='12', build_timeout=600))
    save(data / 'real-dataset.json', dict(source='A10 E3 historical C/Make baseline',
         repository='https://git.nju.edu.cn/devops2026/devops2026.git',
         bundle=str(bundle.relative_to(ROOT)), base_commit=base, target_commit=target,
         change='C1 reads feature.h without declaring it on main.o', expected_outputs=[12, 13]))
    (project / 'helper.c').write_text('int helper(void){ return 1 - 1; }\n')
    body_sha = commit(project, 'A10 E11 independent body-only change')
    save(data / 'e11-body.json', dict(req, mode='e11-a', base=req['target'], target=body_sha))
    old_report = json.loads((sample / 'fixed-md.json').read_text())
    old_report['commit'] = req['base']
    stale = data / 'stale-fixed.json'
    save(stale, old_report)
    save(data / 'e11-stale.json', dict(req, mode='e11-b', fixed_report=str(stale)))


if __name__ == '__main__':
    main()
