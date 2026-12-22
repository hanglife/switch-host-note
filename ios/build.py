"""Build small Quantumult X and Shadowrocket filters. Python 3.9+, no network."""
from pathlib import Path
from ipaddress import ip_network
import re
import sys

ROOT = Path(__file__).resolve().parent
VERSION = '2026.12.22'

# Names with "=" are exact. Others include the domain itself and its subdomains.
AI = """
gemini.google.com gemini.google gemini.gstatic.com bard.google.com
geller-pa.googleapis.com generativelanguage.googleapis.com
proactivebackend-pa.googleapis.com robinfrontend-pa.googleapis.com
=webchannel-robinfrontend-pa.googleapis.com
=geminiweb-pa.googleapis.com =appsgenaiserver-pa.googleapis.com
=ai.google.dev aistudio.google.com ai.studio makersuite.google.com
generativeai.google =alkalimakersuiteapplets.pa.googleapis.com
"""
for service in ('geminiweb-pa', 'appsgenaiserver-pa', 'alkalicore-pa',
                'alkalimakersuite-pa', 'webchannel-alkalimakersuite-pa', 'aicode'):
    for group in ('clients', 'clients6'):
        AI += f' ={service}.{group}.google.com'

DEV = """
antigravity.google antigravity.google.com antigravity.goog antigravity-unleash.goog
=antigravity.static.usercontent.goog
=antigravity.googleapis.com =antigravity-pa.googleapis.com
=jetski-webchannel.googleapis.com =aicode-webchannel.googleapis.com
=aicode-webchannel.clients6.google.com =businessaicode.clients6.google.com
=agentidentitycredentials.clients6.google.com =aiplatform.clients6.google.com
=cloudcode-pa.googleapis.com =daily-cloudcode-pa.googleapis.com
=cloudcode-experiments.googleapis.com =cloudaicompanion.googleapis.com
=cloudcode-pa.sandbox.googleapis.com =daily-cloudcode-pa.sandbox.googleapis.com
=autopush-cloudcode-pa.sandbox.googleapis.com =preprod-daily-cloudcode-pa.sandbox.googleapis.com
aicode.googleapis.com aida.googleapis.com
=businessaicode.googleapis.com =businessaicode.us.rep.googleapis.com
=businessaicode.eu.rep.googleapis.com =businessaicode.mtls.googleapis.com
=aiplatform.googleapis.com =aiplatform.us.rep.googleapis.com
=aiplatform.eu.rep.googleapis.com =aiplatform.mtls.googleapis.com
=discoveryengine.googleapis.com =us-discoveryengine.googleapis.com
=eu-discoveryengine.googleapis.com =discoveryengine.mtls.googleapis.com
=us-discoveryengine.mtls.googleapis.com =eu-discoveryengine.mtls.googleapis.com
=antigravity-hub-auto-updater-974169037036.us-central1.run.app
=antigravity-cli-auto-updater-974169037036.us-central1.run.app
=antigravity-ide-auto-updater-974169037036.us-central1.run.app
"""
LABS = """
notebook.google notebook.google.com notebooklm.google notebooklm.google.com
=notebooklm-pa.googleapis.com =notebooklm.googleapis.com labstailwind.pa.googleapis.com
=notebook.googleapis.com =notebook-pa.googleapis.com
=notebooklm-pa.clients6.google.com =notebooklm.clients6.google.com
=labstailwind-pa.googleapis.com =labstailwind-pa.clients6.google.com
jules.google jules.google.com labs.google labs.google.com
flow.google flow.google.com aisandbox-pa.googleapis.com
opal.google opal.google.com stitch.withgoogle.com deepmind.google deepmind.com
"""
# Exact matches also affect non-AI traffic to the same hosts. See ai-core.list.
SHARED = """
=accounts.google.com =oauth2.googleapis.com =www.googleapis.com
=oauthaccountmanager.googleapis.com =cloudresourcemanager.clients6.google.com
=cloudresourcemanager.googleapis.com =www.google.com =apis.google.com
=ogs.google.com =jnn-pa.googleapis.com =waa-pa.clients6.google.com
=push.clients6.google.com =www.gstatic.com =ssl.gstatic.com
=lh3.googleusercontent.com =lh5.googleusercontent.com =lh3.google.com
=content-push.googleapis.com =work.fife.usercontent.google.com
=contribution.usercontent.google.com
"""
X = """
x.com twitter.com t.co twimg.com twimg.co twimg.org twvid.com
pscp.tv periscope.tv tweetdeck.com twtrdns.net twttr.com twttr.net
cms-twdigitalassets.com =twitter.map.fastly.net
"""
TG = """
telegram.org telegram.me t.me telegram-cdn.org cdn-telegram.org
telegra.ph legra.ph graph.org telesco.pe tdesktop.com telegram.dog telegram.space
telega.one tg.dev tx.me usercontent.dev
"""
SITES = """
hanime1.me hembed.com =1497203185.rsc.cdn77.org nhentai.net
"""
EXTRA = """sb-cd.com sacdnssedge.com growcdnssedge.com"""
# Exact snapshot of https://core.telegram.org/resources/cidr.txt
CIDR = """
91.108.56.0/22 91.108.4.0/22 91.108.8.0/22 91.108.16.0/22
91.108.12.0/22 149.154.160.0/20 91.105.192.0/23 91.108.20.0/22
185.76.151.0/24 2001:b28:f23d::/48 2001:b28:f23f::/48 2001:67c:4e8::/48
2001:b28:f23c::/48 2a0a:f280::/32
"""
# Additional access points observed 2026-12-22, outside Telegram's public CIDRs.
# https://ruleset.skk.moe/Internal/mtproto-dc-config.json
TG_EXTRA = '95.161.76.100/32 95.161.76.101/32 194.221.250.50/32'
core = [('Gemini and AI Studio', AI), ('Antigravity and developer APIs', DEV),
        ('NotebookLM and Google AI tools', LABS)]
shared = [('Shared Google hosts - see ai-core.list for narrower scope', SHARED)]
ai = core + shared
social_domains = [('X', X), ('Telegram', TG)]
social_ips = [('Telegram IP', CIDR), ('Telegram - additional individual access points', TG_EXTRA)]
sites = [('Media sites', SITES)]
media = social_domains + sites + social_ips
bundles = {'ai': ai, 'ai-core': core, 'media': media, 'all': ai + media,
           'standard': core + media, 'google-shared': shared,
           'social': social_domains + social_ips, 'sites': sites,
           'extra-cdn': [('Optional shared CDNs', EXTRA)]}

def records(groups):
    for label, section in groups:
        for token in section.split():
            if '/' in token:
                net = ip_network(token)
                yield label, 'v' + str(net.version), str(net)
            else:
                exact = token.startswith('=')
                host = token.lstrip('=')
                if not re.fullmatch(r'([a-z0-9-]+\.)+[a-z]{2,}', host):
                    raise ValueError(host)
                yield label, 'exact' if exact else 'suffix', host

def render(client, name):
    entries = list(records(bundles[name]))
    # Leave existing subscriptions byte-identical unless their content changed.
    revision = VERSION + {
        'media': '.1', 'google-shared': '.2', 'extra-cdn': ''
    }.get(name, '.3')
    lines = [f'# {client.upper()} / {name} / {revision} / {len(entries)} rules']
    if client == 'qx' and name == 'all':
        lines.append('# Requires the 美国节点 policy. Disable parser and force-policy.')
    if client == 'qx' and name == 'standard':
        lines.append('# Requires 美国节点 and 媒体手选. Disable parser and force-policy.')
    if client == 'qx' and name == 'google-shared':
        lines.append('# Optional addition to standard.list. Requires 美国节点.')
    last = None
    for label, kind, value in entries:
        if label != last:
            lines.extend(['', '# ' + label])
            last = label
        if client == 'qx':
            tag = {'exact':'host', 'suffix':'host-suffix', 'v4':'ip-cidr', 'v6':'ip6-cidr'}[kind]
            policy = 'proxy'
            if name in ('all', 'standard', 'google-shared') and label in dict(ai):
                policy = '美国节点'
            elif name == 'standard':
                policy = '媒体手选'
            lines.append(f'{tag},{value},{policy}')
        else:
            tag = {'exact':'DOMAIN', 'suffix':'DOMAIN-SUFFIX', 'v4':'IP-CIDR', 'v6':'IP-CIDR'}[kind]
            tail = ',no-resolve' if kind in ('v4','v6') else ''
            lines.append(f'{tag},{value}{tail}')
    return '\n'.join(lines) + '\n'

if __name__ == '__main__':
    for client in ('qx', 'sr'):
        for name in bundles:
            path = ROOT / client / f'{name}.list'
            data = render(client, name).encode('utf-8')
            if '--check' in sys.argv:
                if path.read_bytes() != data:
                    raise SystemExit(f'Stale file: {path}')
            else:
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(data)
            print(path.relative_to(ROOT), data.splitlines()[0].decode())
