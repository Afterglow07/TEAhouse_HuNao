from pathlib import Path
O=Path(__file__).resolve().parent;p=O/'build_native.py';s=p.read_text(encoding='utf-8');old='"adventure-card.css"]';assert old in s;s=s.replace(old,'"adventure-card.css","card-polish.css"]');p.write_text(s,encoding='utf-8')
p=O/'src/index.html';s=p.read_text(encoding='utf-8').replace('</head>','<link rel="stylesheet" href="card-polish.css">\n</head>');p.write_text(s,encoding='utf-8')
