"""Conservative, explicit, public-HTTPS source collection into a private file.

This is not proof of permission or legal compliance. No redirects, cookies, login,
private network addresses, proxy, query strings, or automated follow-up requests.
"""
from datetime import datetime, timezone
import hashlib
import http.client
import ipaddress
import json
import os
from pathlib import Path
import re
import ssl
import time
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

AGENT='PersonaResearchLab/0.1'
MAX_BYTES=1_000_000

def validate_url(url, allowed_domain):
    parsed=urlsplit(url)
    if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password or parsed.port not in (None,443) or parsed.query or parsed.fragment:
        raise ValueError('Use a public HTTPS URL on port 443 without credentials, query, or fragment.')
    host=parsed.hostname.lower()
    if host != allowed_domain.lower() or not re.fullmatch(r'[a-z0-9.-]+',host):
        raise ValueError('URL host must exactly match the explicitly allowed domain.')
    try:
        address=ipaddress.ip_address(host)
    except ValueError: address=None
    if address is not None: raise ValueError('Use a domain name, not an IP address.')
    return host,parsed.path or '/'

def _get(host,path):
    conn=http.client.HTTPSConnection(host,443,timeout=12,context=ssl.create_default_context())
    try:
        conn.connect()
        peer=ipaddress.ip_address(conn.sock.getpeername()[0])
        if not peer.is_global: raise ValueError('Refusing a nonpublic network destination.')
        conn.request('GET',path,headers={'User-Agent':AGENT,'Accept':'text/plain,text/html;q=0.9'})
        response=conn.getresponse()
        if response.status != 200:
            raise ValueError(f'Source returned HTTP {response.status}; redirects and access failures are not followed.')
        mime=response.getheader('Content-Type','').split(';',1)[0].strip().lower()
        if mime not in ('text/plain','text/html'):
            raise ValueError('Only text/plain and text/html responses are accepted.')
        body=response.read(MAX_BYTES+1)
        if len(body)>MAX_BYTES: raise ValueError('Source exceeded the 1 MB limit.')
        return body,mime
    finally: conn.close()

def collect(url, allowed_domain, access_basis, reuse_basis, output):
    if len(access_basis.strip())<8 or len(reuse_basis.strip())<8:
        raise ValueError('Document the access and reuse basis before collecting.')
    host,path=validate_url(url,allowed_domain)
    dest=Path(output)
    if dest.exists(): raise FileExistsError(f'Output already exists: {dest}')
    robots_bytes,_=_get(host,'/robots.txt')
    robots=robots_bytes.decode('utf-8',errors='strict')
    # Python's standard parser cannot reliably interpret all extended wildcard
    # patterns; reject files containing them rather than silently over-collect.
    for line in robots.splitlines():
        directive=line.split('#',1)[0].strip()
        m=re.match(r'^(allow|disallow)\s*:\s*(.*)$',directive,re.I)
        if m and ('*' in m.group(2) or '$' in m.group(2)):
            raise ValueError('Robots rules need a more capable parser; collection stopped.')
    parser=RobotFileParser();parser.parse(robots.splitlines())
    if not parser.can_fetch(AGENT,url): raise ValueError('robots.txt disallows this request.')
    delay=parser.crawl_delay(AGENT)
    if delay is not None:
        if delay>10: raise ValueError('robots.txt crawl delay exceeds the collector limit.')
        if delay>0: time.sleep(delay)
    body,mime=_get(host,path)
    try:text=body.decode('utf-8')
    except UnicodeDecodeError as e:raise ValueError('Source must be UTF-8.') from e
    record={'url':url,'collected_at':datetime.now(timezone.utc).isoformat(),
        'access_basis':access_basis,'reuse_basis':reuse_basis,'content_type':mime,
        'sha256':hashlib.sha256(body).hexdigest(),'robots_sha256':hashlib.sha256(robots_bytes).hexdigest(),'text':text}
    dest.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    fd=os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w',encoding='utf-8') as f:f.write(json.dumps(record,ensure_ascii=False)+'\n')
    return {'url':url,'bytes':len(body),'sha256':record['sha256'],'output':str(dest),
        'note':'Private source captured; the stated access and reuse basis still requires independent review.'}
