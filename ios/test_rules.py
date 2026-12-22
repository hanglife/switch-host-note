"""Offline format, policy, route and scope checks. Does not launch either iOS app."""
from ipaddress import ip_address, ip_network
from pathlib import Path
from urllib.parse import parse_qs, urlparse
import json
import re
import unittest

ROOT = Path(__file__).resolve().parent
CLIENTS = ('qx','sr')
NAMES = ('ai','ai-core','media','all','standard','extra-cdn','google-shared','social','sites')
NOTEBOOK = """notebook.googleapis.com notebook-pa.googleapis.com
    notebooklm-pa.clients6.google.com notebooklm.clients6.google.com
    labstailwind-pa.googleapis.com labstailwind-pa.clients6.google.com""".split()


# Independent checkpoints for 2026-12-22. Compare these with upstream when refreshing.
# https://core.telegram.org/resources/cidr.txt
PUBLISHED_NETS = frozenset("""
    91.108.56.0/22 91.108.4.0/22 91.108.8.0/22
    91.108.16.0/22 91.108.12.0/22 149.154.160.0/20
    91.105.192.0/23 91.108.20.0/22 185.76.151.0/24
    2001:b28:f23d::/48 2001:b28:f23f::/48 2001:67c:4e8::/48
    2001:b28:f23c::/48 2a0a:f280::/32
""".split())
# https://ruleset.skk.moe/Internal/mtproto-dc-config.json (2026-12-22 20:44 CST)
DC_ADDRESSES = frozenset("""
    149.154.175.50 149.154.175.54 2001:b28:f23d:f001::a
    95.161.76.100 149.154.167.41 149.154.167.50
    149.154.167.51 149.154.167.151 2001:67c:4e8:f002::a
    2001:67c:4e8:f002::b 149.154.175.100 2001:b28:f23d:f003::a
    95.161.76.101 149.154.167.43 149.154.167.91
    194.221.250.50 2001:67c:4e8:f004::a 2001:67c:4e8:f004::b
    91.108.56.139 149.154.171.5 2001:b28:f23f:f005::a
""".split())
# TelegramMessenger/Telegram-iOS, production seedAddressList in Network.swift
IOS_SEEDS = frozenset("""
    149.154.175.50 2001:b28:f23d:f001::a 149.154.167.50
    95.161.76.100 2001:67c:4e8:f002::a 149.154.175.100
    2001:b28:f23d:f003::a 149.154.167.91 2001:67c:4e8:f004::a
    149.154.171.5 2001:b28:f23f:f005::a
""".split())
# Cats-Team/AdRules@59f082c, X suffixes blocked before the media rule.
AD_EXCEPTIONS = frozenset("""
    ads-api.twitter.com ads-api.x.com ads-bidder-api.twitter.com
    ads.twitter.com analytics.twitter.com p.twitter.com
    scribe.twitter.com syndication-o.twitter.com syndication.twitter.com
    t.e.x.com urls.api.twitter.com
""".split())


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
            if name == 'google-shared':
                self.assertTrue(all(k == 'exact' and p == '美国节点' for k,v,p in q))
            elif name not in ('all', 'standard'):
                self.assertTrue(all(p == 'proxy' for k,v,p in q))
        for c in CLIENTS:
            combined = parse(c,'all')
            ai, media = parse(c,'ai'), parse(c,'media')
            core, standard = parse(c,'ai-core'), parse(c,'standard')
            shared = parse(c,'google-shared')
            self.assertEqual([r[:2] for r in ai],[r[:2] for r in core+shared])
            self.assertFalse({r[1] for r in standard} & {r[1] for r in shared})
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
                notebooklm.google.com """ + ' '.join(NOTEBOOK),
            'google-shared': """www.google.com accounts.google.com oauth2.googleapis.com
                www.googleapis.com www.gstatic.com lh3.googleusercontent.com
                oauthaccountmanager.googleapis.com cloudresourcemanager.clients6.google.com
                cloudresourcemanager.googleapis.com apis.google.com ogs.google.com
                jnn-pa.googleapis.com waa-pa.clients6.google.com push.clients6.google.com
                ssl.gstatic.com lh5.googleusercontent.com lh3.google.com
                content-push.googleapis.com work.fife.usercontent.google.com
                contribution.usercontent.google.com""",
            'social': """x.com api.x.com twitter.com pbs.twimg.com video.twimg.com
                abs.twimg.com ton.twitter.com twitter.map.fastly.net t.me web.telegram.org
                cdn1.telegram-cdn.org cdn-telegram.org 149.154.167.51 91.108.56.100
                2001:b28:f23d::1 2a0a:f280:1::10
                95.161.76.100 95.161.76.101 194.221.250.50""",
            'sites': """hanime1.me vdownload.hembed.com 1497203185.rsc.cdn77.org
                nhentai.net t1.nhentai.net i2.nhentai.net""",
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
                95.161.76.99 95.161.76.102 194.221.250.49 194.221.250.51
                unrelated.usercontent.google.com other.work.fife.usercontent.google.com
                other.content-push.googleapis.com foo.contribution.usercontent.google.com
                work.fife.usercontent.google.com.example.org"""}
        for c in CLIENTS:
            for name in NAMES:
                rules = parse(c,name)
                for group, targets in samples.items():
                    allowed = (group == name or
                               (name in ('all','ai') and group in ('ai-core','google-shared')) or
                               (name == 'standard' and group == 'ai-core') or
                               (name in ('media','standard','all') and group in ('social','sites')))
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


    def test_telegram_checkpoints(self):
        self.assertEqual((len(PUBLISHED_NETS),len(DC_ADDRESSES),len(IOS_SEEDS)), (14,21,11))
        for client in CLIENTS:
            for name in ('media','all','standard','social'):
                rules = parse(client,name)
                actual = {v for k,v,_ in rules if k.startswith('v')}
                extras = {'95.161.76.100/32','95.161.76.101/32','194.221.250.50/32'}
                self.assertEqual(actual, PUBLISHED_NETS | extras)
                for target in DC_ADDRESSES | IOS_SEEDS:
                    self.assertTrue(matches(rules,target), (client,name,target))

    def test_five_scenarios(self):
        # Reference first-match model. No DNS, network, GeoIP, apps or real node selection.
        cases = {
            'AI': """gemini.google.com webchannel-robinfrontend-pa.googleapis.com aistudio.google.com
                alkalimakersuite-pa.clients6.google.com generativelanguage.googleapis.com
                geminiweb-pa.clients6.google.com antigravity.google.com aicode.googleapis.com
                daily-cloudcode-pa.googleapis.com jetski-webchannel.googleapis.com""".split()+NOTEBOOK,
            'X': """x.com api.x.com t.co api.twitter.com video.twimg.com pbs.twimg.com abs.twimg.com
                prod-fastly-us-east-1.video.pscp.tv twitter.map.fastly.net""".split(),
            'Telegram': ['t.me','web.telegram.org','cdn1.telegram-cdn.org',*sorted(DC_ADDRESSES)],
            'Hanime1': ['hanime1.me','vdownload.hembed.com','1497203185.rsc.cdn77.org'],
            'NH': ['nhentai.net']+[f'{p}{n}.nhentai.net' for p in ('i','t') for n in ('',1,2,3,4)]}
        self.assertEqual(sum(map(len,cases.values())),63)
        for client in CLIENTS:
            rules = parse(client,'standard')
            rejects = [('suffix',d,'reject') for d in AD_EXCEPTIONS]
            ads_first = rejects + rules
            for service, targets in cases.items():
                expected = ('美国节点' if service=='AI' else '媒体手选') if client=='qx' else ''
                for target in targets:
                    hits = [r for r in ads_first if matches([r],target)]
                    self.assertEqual(len(hits),1,(client,service,target,hits))
                    self.assertEqual(hits[0][2],expected,(client,service,target))
            for target in AD_EXCEPTIONS:
                winner = next(r for r in ads_first if matches([r],target))
                self.assertEqual(winner[2],'reject')
                self.assertTrue(matches(rules,target),target)  # order really matters

    def test_independent_rollback(self):
        for c in CLIENTS:
            social, sites, ai = (parse(c,n) for n in ('social','sites','ai'))
            self.assertEqual((len(social),len(sites),len(ai)), (48,4,114))
            self.assertCountEqual(social+sites, parse(c,'media'))
            self.assertEqual({v for k,v,p in sites},
                             {'hanime1.me','hembed.com','1497203185.rsc.cdn77.org','nhentai.net'})
            for kind,host,_ in sites:
                self.assertFalse(matches(ai+social,host))
                self.assertFalse(matches(ai+social,'i1.'+host))
            for host in NOTEBOOK:
                self.assertIn(('exact',host,'proxy' if c == 'qx' else ''),ai)
                self.assertFalse(matches(social+sites,host))
            for host in ('accounts.google.com','oauth2.googleapis.com','gemini.google.com',
                         'notebook.google.com','notebooklm-pa.googleapis.com', *NOTEBOOK):
                hits = [r for r in ai+social+sites if matches([r],host)]
                self.assertEqual(len(hits), 1, (c,host,hits))
                self.assertIn(hits[0],ai)

    def test_suffix_boundaries_and_exact_hosts(self):
        for client in CLIENTS:
            for name in NAMES:
                rules = parse(client,name)
                for kind,d,_ in rules:
                    if kind.startswith('v'):
                        continue
                    for target, expected in ((d,True),('edge.'+d,kind=='suffix'),
                                             ('bad-'+d,False),(d+'.example.invalid',False)):
                        hits = sum(matches([r],target) for r in rules)
                        self.assertEqual(hits,int(expected),(client,name,target,hits))

    def test_documented_subscriptions(self):
        doc = (ROOT / 'README.md').read_text(encoding='utf-8')
        prefix = 'https://raw.githubusercontent.com/hanglife/switch-host-note/main/ios/'
        refs = set(re.findall(re.escape(prefix)+r'([a-z/-]+\.list)',doc))
        self.assertEqual(refs,{c+'/'+name+'.list' for c in CLIENTS for name in NAMES})
        for client in CLIENTS:
            self.assertEqual({p.stem for p in (ROOT/client).glob('*.list')},set(NAMES))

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
