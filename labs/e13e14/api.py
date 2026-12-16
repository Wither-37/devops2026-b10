"""Run the existing asynchronous job API against the four Compose services."""
from orchestrate import ROOT, execute
from server import serve

if __name__ == '__main__':
    serve('0.0.0.0', executor=execute, root=ROOT/'work/e14-jobs')
