#!/usr/bin/env python3
"""Manual hosted GitHub-to-Drive custody; no scheduling or source deletion."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import time
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler
from uuid import uuid4

LIMIT = 4 * 1024 * 1024
SCHEMA = 'rafaelia.git-drive-custody/v1'
FOLDER = 'application/vnd.google-apps.folder'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode('utf-8')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def unique(pairs):
    d = {}
    for k, v in pairs:
        require(k not in d, 'DUPLICATE_KEY')
        d[k] = v
    return d


def valid_id(v):
    return isinstance(v, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,256}', v) is not None


def valid_sha(v):
    return isinstance(v, str) and re.fullmatch(r'[0-9a-f]{40}', v) is not None


def valid_name(v):
    return isinstance(v, str) and 0 < len(v.encode('utf-8')) <= 200 and v not in ('.', '..') and not any(ord(c) < 32 or c in '/\\' for c in v)


def validate(p, now):
    require(type(p) is dict and set(p) == set('schema repo commit path blob size folder name classification expires_at claim_allowed'.split()), 'PLAN_FIELDS')
    require(p['schema'] == SCHEMA and p['claim_allowed'] is False, 'SCHEMA_OR_CLAIM')
    require(isinstance(p['repo'], str) and re.fullmatch(r'[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+', p['repo']) and p['repo'].split('/')[1] not in ('.', '..'), 'REPO')
    require(valid_sha(p['commit']) and valid_sha(p['blob']), 'IMMUTABLE_REF')
    require(isinstance(p['path'], str) and 1 <= len(p['path'].split('/')) <= 12 and all(valid_name(s) for s in p['path'].split('/')), 'PATH')
    require(valid_id(p['folder']) and valid_name(p['name']), 'DESTINATION')
    require(type(p['size']) is int and 0 <= p['size'] <= LIMIT, 'SIZE_LIMIT')
    require(p['classification'] == 'OPERATOR_AUTHORIZED_NON_SECRET', 'CLASSIFICATION')
    require(type(p['expires_at']) is int and now < p['expires_at'] <= now + 86400, 'EXPIRY')
    return sha(canonical(p))


def owner_only(meta, ident):
    return (meta.get('id') == ident and meta.get('ownedByMe') is True and meta.get('shared') is False and not meta.get('driveId') and meta.get('trashed') is False and meta.get('permissions') is not None and len(meta['permissions']) == 1 and meta['permissions'][0].get('type') == 'user' and meta['permissions'][0].get('role') == 'owner')


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class Transport:
    """Fixed HTTPS origins; tokens supplied by trusted host, never persisted."""
    def __init__(self, github_token, drive_token):
        require(all(isinstance(t, str) and t and '\r' not in t and '\n' not in t for t in (github_token, drive_token)), 'TOKEN_REQUIRED')
        self.tokens = {'github': github_token, 'drive': drive_token}
        self.opener = build_opener(NoRedirect())

    def request(self, service, path, data=None, content_type=None, raw=False, limit=2 * LIMIT):
        origins = {'github': 'https://api.github.com', 'drive': 'https://www.googleapis.com'}
        require(path.startswith('/') and not path.startswith('//'), 'URL')
        headers = {'Authorization': 'Bearer ' + self.tokens[service], 'Cache-Control': 'no-store'}
        if service == 'github':
            headers['Accept'] = 'application/vnd.github+json'
        if content_type:
            headers['Content-Type'] = content_type
        with self.opener.open(Request(origins[service] + path, data=data, headers=headers), timeout=30) as r:
            result = r.read(limit + 1)
        require(len(result) <= limit, 'RESPONSE_LIMIT')
        return result if raw else json.loads(result, object_pairs_hook=unique)

    def source(self, p):
        root = '/repos/' + p['repo'] + '/git/'
        c = self.request('github', root + 'commits/' + p['commit'])
        require(c.get('sha') == p['commit'] and valid_sha(c['tree']['sha']), 'COMMIT_MISMATCH')
        tree = c['tree']['sha']
        parts = p['path'].split('/')
        for i, part in enumerate(parts):
            t = self.request('github', root + 'trees/' + tree)
            require(t.get('sha') == tree and t.get('truncated') is False, 'TREE_INCOMPLETE')
            hits = [x for x in t['tree'] if x.get('path') == part]
            require(len(hits) == 1, 'PATH_NOT_UNIQUE')
            node = hits[0]
            require(valid_sha(node.get('sha')), 'OBJECT_ID')
            if i + 1 < len(parts):
                require(node.get('type') == 'tree' and node.get('mode') == '040000', 'NOT_TREE')
                tree = node['sha']
            else:
                require(node.get('type') == 'blob' and node.get('mode') in ('100644', '100755') and node['sha'] == p['blob'] and node.get('size') == p['size'], 'BLOB_BINDING')
        obj = self.request('github', root + 'blobs/' + p['blob'])
        require(obj.get('sha') == p['blob'] and obj.get('size') == p['size'] and obj.get('encoding') == 'base64', 'BLOB_RESPONSE')
        return base64.b64decode(''.join(obj['content'].split()), validate=True)

    def meta(self, ident):
        require(valid_id(ident), 'ID')
        fields = 'id,name,mimeType,parents,size,ownedByMe,shared,driveId,trashed,permissions(type,role),capabilities(canAddChildren)'
        return self.request('drive', '/drive/v3/files/' + ident + '?' + urlencode({'fields': fields, 'supportsAllDrives': 'true'}))

    def matches(self, folder, name):
        def esc(x):
            return x.replace('\\', '\\\\').replace("'", "\\'")
        q = "'" + folder + "' in parents and trashed = false and name = '" + esc(name) + "'"
        x = self.request('drive', '/drive/v3/files?' + urlencode({'q': q, 'fields': 'nextPageToken,incompleteSearch,files(id)', 'pageSize': 100}))
        require(not x.get('nextPageToken') and x.get('incompleteSearch') is not True, 'NAME_SEARCH_INCOMPLETE')
        return [v['id'] for v in x['files']]

    def reserve(self):
        x = self.request('drive', '/drive/v3/files/generateIds?count=1&space=drive')
        require(len(x['ids']) == 1 and valid_id(x['ids'][0]), 'RESERVE_ID')
        return x['ids'][0]

    def create(self, p, ident, raw):
        boundary = uuid4().hex
        metadata = canonical({'id': ident, 'name': p['name'], 'parents': [p['folder']], 'mimeType': 'application/octet-stream'})
        marker = ('--' + boundary).encode()
        require(marker not in raw and marker not in metadata, 'MULTIPART_BOUNDARY')
        body = marker + b'\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n' + metadata + b'\r\n' + marker + b'\r\nContent-Type: application/octet-stream\r\n\r\n' + raw + b'\r\n' + marker + b'--\r\n'
        r = self.request('drive', '/upload/drive/v3/files?uploadType=multipart&fields=id', body, 'multipart/related; boundary=' + boundary)
        require(r.get('id') == ident, 'CREATE_ID_MISMATCH')

    def readback(self, ident):
        require(valid_id(ident), 'ID')
        return self.request('drive', '/drive/v3/files/' + ident + '?alt=media', raw=True, limit=LIMIT)


def private_dir(directory):
    p = Path(directory).resolve(strict=True)
    require(p.is_dir() and p.stat().st_mode & 0o077 == 0 and not any((v / '.git').exists() for v in (p, *p.parents)), 'PRIVATE_DIR')
    return p


def write_new(path, value):
    raw = canonical(value)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o600)
    with os.fdopen(fd, 'wb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    require(path.read_bytes() == raw, 'LOCAL_READBACK')


def run(p, confirmed, directory, provider, clock=time.time):
    digest = validate(p, int(clock()))
    require(confirmed == digest, 'CONFIRM_EXACT_PLAN')
    d = private_dir(directory)
    intent = d / (digest + '.intent.json')
    require(not intent.exists(), 'RECONCILE_EXISTING_INTENT')
    folder = provider.meta(p['folder'])
    require(owner_only(folder, p['folder']) and folder.get('mimeType') == FOLDER and folder.get('capabilities', {}).get('canAddChildren') is True, 'DESTINATION_ACL')
    require(provider.matches(p['folder'], p['name']) == [], 'NAME_COLLISION')
    raw = provider.source(p)
    require(type(raw) is bytes and len(raw) == p['size'] and git_blob(raw) == p['blob'], 'SOURCE_BYTES')
    require(not raw.startswith(b'version https://git-lfs.github.com/spec/v1\n'), 'LFS_POINTER')
    source_hash = sha(raw)
    ident = provider.reserve()
    require(valid_id(ident), 'RESERVE_ID')
    validate(p, int(clock()))
    folder = provider.meta(p['folder'])
    require(owner_only(folder, p['folder']) and folder.get('mimeType') == FOLDER and folder.get('capabilities', {}).get('canAddChildren') is True, 'DESTINATION_ACL_CHANGED')
    require(provider.matches(p['folder'], p['name']) == [], 'NAME_COLLISION')
    validate(p, int(clock()))
    write_new(intent, {'plan': p, 'plan_sha256': digest, 'source_sha256': source_hash, 'destination_id': ident, 'state': 'CLAIMED_RECONCILE_IF_INTERRUPTED', 'claim_allowed': False})
    provider.create(p, ident, raw)
    target = provider.meta(ident)
    require(owner_only(target, ident) and target.get('parents') == [p['folder']] and target.get('name') == p['name'] and target.get('mimeType') == 'application/octet-stream' and target.get('size') == str(p['size']), 'DESTINATION_METADATA')
    dest = provider.readback(ident)
    require(len(dest) == len(raw) and sha(dest) == source_hash and provider.matches(p['folder'], p['name']) == [ident], 'DESTINATION_READBACK')
    receipt = {'schema': SCHEMA, 'plan_sha256': digest, 'destination_id': ident, 'source_sha256': source_hash, 'destination_sha256': sha(dest), 'bytes': len(raw), 'state': 'BYTE_READBACK_MATCH_SCOPED', 'claim_allowed': False}
    write_new(d / (digest + '.receipt.json'), receipt)
    return receipt


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('action', choices=('inspect', 'run'))
    a.add_argument('plan')
    a.add_argument('--private-dir')
    a.add_argument('--confirm-digest')
    args = a.parse_args()
    try:
        with open(args.plan, 'rb') as f:
            raw = f.read(16385)
        require(len(raw) <= 16384, 'PLAN_LIMIT')
        p = json.loads(raw, object_pairs_hook=unique)
        digest = validate(p, int(time.time()))
        if args.action == 'inspect':
            print(json.dumps({'plan_sha256': digest, 'state': 'NOT_EXECUTED', 'claim_allowed': False}))
        else:
            require(args.private_dir and args.confirm_digest == digest, 'CONFIRM_EXACT_PLAN')
            provider = Transport(os.environ.get('RAF_GITHUB_READ_TOKEN'), os.environ.get('RAF_DRIVE_WRITE_TOKEN'))
            print(json.dumps(run(p, args.confirm_digest, args.private_dir, provider)))
        return 0
    except Exception:
        # Avoid leaking URLs, credentials, private IDs or payloads in public logs.
        print('{"state":"BLOCKED_RECONCILE_IF_INTENT_EXISTS","claim_allowed":false}')
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
