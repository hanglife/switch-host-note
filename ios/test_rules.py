"""Offline format, policy, route and scope checks. Does not launch either iOS app."""
from ipaddress import ip_address, ip_network
from pathlib import Path
from urllib.parse import parse_qs, urlparse
import json
import re
import unittest

ROOT = Path(__file__).resolve().parent
CLIENTS = ('qx','sr')
NAMES = ('ai','ai-core','media','all','standard','extra-cdn')


def parse(client, name):
    path = ROOT / client / f'{name}.list'
    text = path.read_text(encoding='utf-8')
    rules = []
    for row in text.splitlines():
        if not row or row.startswith('#'):
            continue
        tag, val, *tail = row.split(',')
        if client == 'qx':
            kind = {'host':'exact','host-suffix':'suffix','ip-cidr':'v4','ip6-cidr':'v6'}[tag]
            if tail not in (['proxy'],['美国节点'],['媒体手选']):
                raise ValueError(row)
        else:
            kind = {'DOMAIN':'exact','DOMAIN-SUFFIX':'suffix','IP-CIDR':'ip'}[tag]
            if kind == 'ip':
                kind = 'v' + str(ip_network(val).version)
                if tail != ['no-resolve']:
                    raise ValueError(row)
            elif tail:
                raise ValueError(row)
        if kind.startswith('v'):
            if 'v' + str(ip_network(val).version) != kind:
                raise ValueError(row)
        rules.append((kind, val, tail[0] if client == 'qx' else ''))
    if f'/ {len(rules)} rules' not in text.splitlines()[0]:
        raise ValueError(path)
    return rules


def matches(rules, target):
    try:
        ip = ip_address(target)
    except ValueError:
        ip = None
    for kind, val, policy in rules:
        if kind.startswith('v'):
            if ip is not None and ip in ip_network(val):
                return True
        elif target == val or (kind == 'suffix' and target.endswith('.' + val)):
            return True
    return False


class TestRules(unittest.TestCase):
    def test_parity_and_union(self):
        for name in NAMES:
            q, s = (parse(c,name) for c in CLIENTS)
            self.assertTrue(q)
            self.assertEqual([x[:2] for x in q], [x[:2] for x in s])
            self.assertEqual(len(q),len({v for k,v,p in q}))
            if name not in ('all', 'standard'):
                self.assertTrue(all(p == 'proxy' for k,v,p in q))
        for c in CLIENTS:
            combined = parse(c,'all')
            ai, media = parse(c,'ai'), parse(c,'media')
            core, standard = parse(c,'ai-core'), parse(c,'standard')
            self.assertEqual([r[:2] for r in standard], [r[:2] for r in core+media])
            self.assertEqual([r[:2] for r in combined], [r[:2] for r in ai+media])
            self.assertLess(set(parse(c,'ai-core')),set(ai))
            if c == 'qx':
                self.assertEqual([p for k,v,p in combined], ['美国节点']*len(ai)+['proxy']*len(media))
                self.assertEqual([p for k,v,p in standard], ['美国节点']*len(core)+['媒体手选']*len(media))

    def test_service_isolation(self):
        samples = {
            'ai-core': """gemini.google.com webchannel-robinfrontend-pa.googleapis.com
                antigravity.google.com api.antigravity.google aicode.googleapis.com
                aicode-webchannel.googleapis.com aicode-webchannel.clients6.google.com
                jetski-webchannel.googleapis.com daily-cloudcode-pa.googleapis.com
                cloudcode-pa.googleapis.com aistudio.google.com
                alkalimakersuite-pa.clients6.google.com webchannel-alkalimakersuite-pa.clients.google.com
                geminiweb-pa.clients6.google.com generativelanguage.googleapis.com
                notebooklm.google.com""",
            'shared': """www.google.com accounts.google.com oauth2.googleapis.com
                www.googleapis.com www.gstatic.com lh3.googleusercontent.com""",
            'media': """x.com api.x.com twitter.com pbs.twimg.com video.twimg.com
                abs.twimg.com ton.twitter.com twitter.map.fastly.net t.me web.telegram.org
                cdn1.telegram-cdn.org cdn-telegram.org 149.154.167.51 91.108.56.100
                2001:b28:f23d::1 2a0a:f280:1::10 hanime1.me vdownload.hembed.com
                1497203185.rsc.cdn77.org nhentai.net t1.nhentai.net i2.nhentai.net
                95.161.76.100 95.161.76.101 194.221.250.50""",
            'extra-cdn': 'sb-cd.com a.sacdnssedge.com growcdnssedge.com',
            'outside': """notx.com eviltwimg.com x.com.example.org www.google.com.example.org
                www.youtube.com i.ytimg.com maps.google.com mail.google.com drive.google.com
                voice.google.com play.google.com mtalk.google.com dl.google.com
                external.clients6.google.com storage.googleapis.com example.run.app
                random.cdn77.org 1497203186.rsc.cdn77.org other.map.fastly.net
                example.cloudflare.com challenges.cloudflare.com example.cloudfront.net
                example.googleapis.com example.gstatic.com www.bilibili.com weixin.qq.com
                chatgpt.com github.com www.apple.com www.doubleclick.net 127.0.0.1
                192.168.1.1 91.108.0.1 149.154.159.255 149.154.176.0
                2a0a:f281::1 2001:b28:f23e::1 2001:db8::1
                95.161.76.99 95.161.76.102 194.221.250.49 194.221.250.51"""}
        for c in CLIENTS:
            for name in NAMES:
                rules = parse(c,name)
                for group, targets in samples.items():
                    allowed = (group == name or
                               (name in ('all','ai') and group in ('ai-core','shared')) or
                               (name == 'standard' and group in ('ai-core','media')) or
                               (name == 'all' and group == 'media'))
                    for target in targets.split():
                        self.assertEqual(matches(rules,target), allowed, (c,name,target))

    def test_ip_scope(self):
        for c in CLIENTS:
            rules = parse(c,'media')
            nets = [ip_network(v) for k,v,p in rules if k.startswith('v')]
            self.assertEqual([sum(n.version == v for n in nets) for v in (4,6)], [12,5])
            self.assertEqual({str(n) for n in nets if n.prefixlen == 32 and n.version == 4},
                             {'95.161.76.100/32','95.161.76.101/32','194.221.250.50/32'})
            for i, net in enumerate(nets):
                self.assertFalse(any(net.overlaps(other) for other in nets[:i] if other.version == net.version))
                for edge in (net.network_address,net.broadcast_address):
                    self.assertTrue(matches(rules,str(edge)))
            self.assertFalse(any(k.startswith('v') for k,v,p in parse(c,'ai')))

    def test_qx_add_resource(self):
        doc = (ROOT / 'README.md').read_text(encoding='utf-8')
        links = re.findall(r'\]\((https://quantumult\.app/[^)]+)\)', doc)
        self.assertEqual(len(links), 1)
        link = urlparse(links[0])
        self.assertEqual(link.path, '/x/open-app/add-resource')
        params = parse_qs(link.query, strict_parsing=True)
        self.assertEqual(list(params), ['remote-resource'])
        self.assertEqual(len(params['remote-resource']), 1)
        self.assertEqual(json.loads(params['remote-resource'][0]), {'filter_remote': [
            'https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/qx/standard.list, '
            'tag=AI-Media, update-interval=86400, opt-parser=false, enabled=true'
        ]})


if __name__ == '__main__':
    unittest.main()
