"""Export deterministic prompt examples without a model, subprocess or grading."""
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
import sys,json,hashlib
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]))
from pairbench import protocols,run,llm
task=dict(id='EXAMPLE',difficulty='example',title='{TITLE}',statement='{STATEMENT}',
          public_tests=[dict(input='{INPUT}',output='{OUTPUT}')],hidden_tests=[])
examples={}
def fake_cli(cmd,**kw):
    calls.append(kw['input'])
    Path(cmd[cmd.index('--output-last-message')+1]).write_text('{RESPONSE_'+str(len(calls))+'}\n```python\npass\n```')
    return SimpleNamespace(returncode=0,stdout='',stderr='')
for protocol in ['solo','pair','adversarial']:
    calls=[]
    with patch.object(llm.subprocess,'run',side_effect=fake_cli), \
         patch.object(run.sandbox,'run_tests',return_value={'passed':0,'total':1,'all_pass':False,'results':[]}), \
         patch.object(run.sandbox,'format_public_feedback',return_value='{PUBLIC_FEEDBACK}'):
        run.run_episode(task,protocol,'codex:gpt-5.6-luna','low')
    assert len(calls)==5
    examples[protocol]=[dict(agent=a,role=r,system=protocols.system_prompt(protocol,a),
        instruction=protocols.turn_instruction(r,a),cli_stdin=s,sha256=hashlib.sha256(s.encode()).hexdigest())
        for (a,r),s in zip(protocols.PROTOCOLS[protocol]['schedule'],calls)]
(here/'prompts.json').write_text(json.dumps(examples,indent=2,ensure_ascii=False)+'\n')
