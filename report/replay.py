"""Verify five program identities. Execution is opt-in and requires local benchmark data."""
import argparse,csv,gzip,hashlib,json,subprocess,sys,tempfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
TASK_DIGEST='6b677e88389c31814802c408f66f9e0a49546ffa1a0e7abeed1615a58a89804a'
def programs():
    with (HERE/'recovered.csv').open() as f:
        rows=list(csv.DictReader(f))
    seen=set()
    for r in rows:
        path=HERE/'programs'/'{task}-{protocol}-{effort}-r{repeat}.py'.format(**r)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=r['sha256']:
            raise ValueError(f'Source mismatch: {path.name}')
        if path not in seen:
            seen.add(path)
            yield path,r['task']
    if len(seen)!=5 or len(rows)!=125:
        raise ValueError('Unexpected coverage')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute',metavar='TASKS.jsonl.gz',type=Path,
                        help='Run the five supplied programs. Use an isolated environment.')
    args=parser.parse_args()
    sources=list(programs())
    print('Verified five source hashes.')
    if not args.execute:
        return
    raw=gzip.decompress(args.execute.read_bytes())
    if hashlib.sha256(raw).hexdigest()!=TASK_DIGEST:
        raise ValueError('Benchmark bytes differ from the original sample. Check the upstream revision.')
    tasks={t['id']:t for t in map(json.loads,raw.splitlines())}
    with tempfile.TemporaryDirectory() as tmp:
        for path,task in sources:
            cases=tasks[task]['hidden_tests']
            if len(cases)!=25:raise ValueError('Unexpected case count')
            for i,q in enumerate(cases):
                r=subprocess.run([sys.executable,'-I','-S','-c',path.read_text()],cwd=tmp,
                    env={},capture_output=True,text=True,input=q['input'],timeout=10,check=True)
                a=r.stdout.strip()
                if a.split()!=q['output'].split() or (task=='abc398_f' and
                    (not a.startswith(q['input'].strip()) or a!=a[::-1] or len(a)!=len(q['output'].strip()))):
                    raise ValueError(f'{path.name} failed case {i}')
            print(path.name,'25/25')
if __name__=='__main__':main()
