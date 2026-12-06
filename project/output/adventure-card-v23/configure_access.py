"""Store only in the official CLI's OS credential store, never a project file."""
import getpass,subprocess,json,os
from pathlib import Path
secret=getpass.getpass('Access Secret (hidden input): ')
binary=Path(os.environ['LOCALAPPDATA'])/'ZhihuCLI/current/zhihu-cli.exe'
r=subprocess.run([str(binary),'auth','set','--secret-stdin'],input=secret+'\n',capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=30,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
secret=None
print(json.dumps({'configuredInSystemCredentialStore':r.returncode==0,'credentialPrinted':False}))
