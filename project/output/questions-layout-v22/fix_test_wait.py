from pathlib import Path
p=Path(__file__).resolve().parent/'verify_v22.py';s=p.read_text(encoding='utf-8');needle="check('another player can publish answer with source'";s=s.replace(needle,"c.wait_for_function('document.querySelector(\"#question-answers\").textContent.includes(\"QA22-\")');"+needle);p.write_text(s,encoding='utf-8')
