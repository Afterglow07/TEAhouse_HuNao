"""Persistent cloud-backed store for teahouse co-creation content.

Visitor content (stories / questions / answers) lives in the application's
managed cloud database, so it is shared by every visitor and survives
redeployments and sandbox restarts. Connection details come from server-side
environment variables only - nothing is written into the repo or browser bundle.
"""
import os, json, time
from collections import Counter
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError

ENDPOINT = os.environ.get('TEAHOUSE_CLOUD_ENDPOINT', '').strip().rstrip('/')
KEY = os.environ.get('TEAHOUSE_CLOUD_KEY', '').strip()
BASE = ENDPOINT + '/.cloud/database/rest'
ORIGIN = ENDPOINT

STORY_COLS = 'id,scope,name,text,source,created,client,ip,request_id'
Q_COLS = 'id,scope,text,name,created,client,ip,request_id'
A_COLS = 'id,question_id,text,name,source,created,client,ip,request_id'


class StoreError(Exception):
    pass


def enabled():
    return bool(ENDPOINT and KEY)


def _request(method, table, params=None, body=None, prefer=None):
    if not enabled():
        raise StoreError('cloud store not configured')
    url = BASE + '/' + table
    if params:
        url += '?' + urlencode(params, safe='.,()*')
    headers = {
        'x-wb-webapp-access-key': KEY,
        'Origin': ORIGIN,
        'Content-Type': 'application/json',
        'Accept': 'application/json',
    }
    if prefer:
        headers['Prefer'] = prefer
    data = None
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode('utf-8')
    req = Request(url, data=data, headers=headers, method=method)
    try:
        with urlopen(req, timeout=20) as r:
            raw = r.read().decode('utf-8')
            cr = r.headers.get('Content-Range', '')
            rows = json.loads(raw) if raw.strip() else []
            return rows, cr
    except HTTPError as e:
        detail = e.read().decode('utf-8', 'replace')
        raise StoreError('cloud HTTP %d: %s' % (e.code, detail[:300]))
    except (URLError, TimeoutError, OSError) as e:
        raise StoreError('cloud unreachable: %s' % e)


def _count(cr):
    try:
        return int(cr.rsplit('/', 1)[1])
    except Exception:
        return 0


def stories_list(scope, before=0):
    params = {'select': STORY_COLS, 'scope': 'eq.' + scope, 'order': 'id.desc', 'limit': '31'}
    if before:
        params['id'] = 'lt.' + str(before)
    rows, _ = _request('GET', 'teahouse_stories', params)
    _, cr = _request('GET', 'teahouse_stories', {'select': 'id', 'scope': 'eq.' + scope}, prefer='count=exact')
    return rows[:30], (rows[29]['id'] if len(rows) > 30 else None), _count(cr)


def stories_add(scope, name, text, source, created, client, ip, rid, min_interval):
    dup, _ = _request('GET', 'teahouse_stories', {'select': STORY_COLS, 'client': 'eq.' + client, 'request_id': 'eq.' + rid})
    if dup:
        row = dup[0]
        same = (row['scope'], row['name'], row['text'], row['source']) == (scope, name, text, source)
        return ('same' if same else 'conflict', row)
    since = time.time() - 60
    recent, _ = _request('GET', 'teahouse_stories', {'select': 'created', 'client': 'eq.' + client, 'created': 'gte.' + str(since), 'limit': '1000'})
    iprows, _ = _request('GET', 'teahouse_stories', {'select': 'id', 'ip': 'eq.' + ip, 'created': 'gte.' + str(since), 'limit': '1000'})
    times = [r['created'] for r in recent]
    interval = min_interval - (time.time() - max(times)) if times else 0
    if interval > 0 or len(times) >= 6 or len(iprows) >= 40:
        return ('rate', max(1, int(interval + 1)) if interval > 0 else 60)
    payload = dict(scope=scope, name=name, text=text, source=source, created=created, client=client, ip=ip, request_id=rid)
    try:
        rows, _ = _request('POST', 'teahouse_stories', body=payload, prefer='return=representation')
    except StoreError as e:
        if '23505' in str(e):
            again, _ = _request('GET', 'teahouse_stories', {'select': STORY_COLS, 'client': 'eq.' + client, 'request_id': 'eq.' + rid})
            if again:
                row = again[0]
                same = (row['scope'], row['name'], row['text'], row['source']) == (scope, name, text, source)
                return ('same' if same else 'conflict', row)
        raise
    return ('ok', rows[0])


def _answer_counts(qids):
    if not qids:
        return {}
    ids = ','.join(str(x) for x in qids)
    rows, _ = _request('GET', 'teahouse_answers', {'select': 'question_id', 'question_id': 'in.(' + ids + ')', 'limit': '10000'})
    return Counter(int(r['question_id']) for r in rows)


def questions_list(scope, before, qid):
    if qid:
        rows, _ = _request('GET', 'teahouse_questions', {'select': Q_COLS, 'id': 'eq.' + str(qid)})
        if not rows:
            return None
        ap = {'select': A_COLS, 'question_id': 'eq.' + str(qid), 'order': 'id.asc', 'limit': '31'}
        if before:
            ap['id'] = 'gt.' + str(before)
        answers, _ = _request('GET', 'teahouse_answers', ap)
        _, cr = _request('GET', 'teahouse_answers', {'select': 'id', 'question_id': 'eq.' + str(qid)}, prefer='count=exact')
        q = dict(rows[0])
        q['answerCount'] = _count(cr)
        return q, answers, (answers[29]['id'] if len(answers) > 30 else None)
    params = {'select': Q_COLS, 'order': 'id.desc', 'limit': '21'}
    if scope:
        params['scope'] = 'eq.' + scope
    if before:
        params['id'] = 'lt.' + str(before)
    rows, _ = _request('GET', 'teahouse_questions', params)
    counts = _answer_counts([r['id'] for r in rows[:20]])
    items = []
    for r in rows[:20]:
        d = dict(r)
        d['answerCount'] = counts.get(int(r['id']), 0)
        items.append(d)
    return items, (rows[19]['id'] if len(rows) > 20 else None)


def questions_add(is_answer, scope, text, name, source, qid, created, client, ip, rid, min_interval):
    table = 'teahouse_answers' if is_answer else 'teahouse_questions'
    cols = A_COLS if is_answer else Q_COLS
    if is_answer:
        exists, _ = _request('GET', 'teahouse_questions', {'select': 'id', 'id': 'eq.' + str(qid)})
        if not exists:
            return ('notfound', None)
    dup, _ = _request('GET', table, {'select': cols, 'client': 'eq.' + client, 'request_id': 'eq.' + rid})
    if dup:
        row = dup[0]
        same = (row['text'], row['name']) == (text, name) and ((row['question_id'] == qid and row['source'] == source) if is_answer else row['scope'] == scope)
        return ('same' if same else 'conflict', row)
    since = time.time() - 60
    qr, _ = _request('GET', 'teahouse_questions', {'select': 'created', 'client': 'eq.' + client, 'created': 'gte.' + str(since), 'limit': '1000'})
    ar, _ = _request('GET', 'teahouse_answers', {'select': 'created', 'client': 'eq.' + client, 'created': 'gte.' + str(since), 'limit': '1000'})
    times = [r['created'] for r in qr + ar]
    _, qcr = _request('GET', 'teahouse_questions', {'select': 'id', 'ip': 'eq.' + ip, 'created': 'gte.' + str(since)}, prefer='count=exact')
    _, acr = _request('GET', 'teahouse_answers', {'select': 'id', 'ip': 'eq.' + ip, 'created': 'gte.' + str(since)}, prefer='count=exact')
    total = _count(qcr) + _count(acr)
    if len(times) >= 6 or total >= 40 or (times and time.time() - max(times) < min_interval):
        return ('rate', None)
    payload = dict(text=text, name=name, created=created, client=client, ip=ip, request_id=rid)
    if is_answer:
        payload.update(question_id=qid, source=source)
    else:
        payload.update(scope=scope)
    try:
        rows, _ = _request('POST', table, body=payload, prefer='return=representation')
    except StoreError as e:
        if '23505' in str(e):
            again, _ = _request('GET', table, {'select': cols, 'client': 'eq.' + client, 'request_id': 'eq.' + rid})
            if again:
                return ('same', again[0])
        raise
    return ('ok', rows[0])
