"""Redraws the activity pictures and the merged pull request count. Run every day by .github/workflows/update.yml."""
import collections,datetime,html,json,math,os,pathlib,re,urllib.request
ME='SujailXD'; h=pathlib.Path(__file__).parent; im=h/'images'
MINE={'sujailxd','nebucoders'}   # pull requests to these owners are not counted as other people's projects
SANS='font-family="Segoe UI,Helvetica,Arial,sans-serif"'; BG='#151b23'; LINE='#2b353b'; TXT='#a3b1ae'; HI='#f1f8f2'; MINT='#acdab4'
Q="""{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}
repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{languages(first:20){edges{size node{name}}}}}
pullRequests(states:MERGED,first:100,after:%s){pageInfo{hasNextPage endCursor} nodes{repository{nameWithOwner owner{login}}}}}}"""
def ask(after='null'):
    r=urllib.request.Request('https://api.github.com/graphql',json.dumps({'query':Q%(ME,after)}).encode(),{'Authorization':'bearer '+os.environ['GITHUB_TOKEN'],'User-Agent':ME})
    j=json.load(urllib.request.urlopen(r,timeout=60))
    if j.get('errors'): raise SystemExit(j['errors'])   # stop, so the old pictures stay
    return j['data']['user']
def merged_prs(u):
    p=u['pullRequests']; n=p['nodes']
    while p['pageInfo']['hasNextPage']: p=ask(json.dumps(p['pageInfo']['endCursor']))['pullRequests']; n+=p['nodes']
    return [x['repository']['nameWithOwner'] for x in n if x['repository']['owner']['login'].lower() not in MINE]
def load(user,prs):
    global u,cal,W,days,lang,cur,merged,projects
    u=user; cal=u['contributionsCollection']['contributionCalendar']; W=cal['weeks']; days=[(x['date'],x['contributionCount']) for w in W for x in w['contributionDays']]
    lang=collections.Counter(); merged,projects=len(prs),len(set(prs)); cur=0
    for r in u['repositories']['nodes']:
        for e in r['languages']['edges']: lang[e['node']['name']]+=e['size']
    for _,c in reversed(days if days[-1][1] else days[:-1]):
        if not c: break
        cur+=1
def panel(W,H,b,l): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {SANS} role="img" aria-label="{html.escape(l)}"><clipPath id="z"><rect width="{W}" height="{H}" rx="12"/></clipPath><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{BG}" stroke="{LINE}"/>{b}</svg>'
def stats(A):
    C=2*math.pi*42
    b=f'<circle cx="80" cy="88" r="42" fill="none" stroke="{LINE}" stroke-width="6"/><circle cx="80" cy="88" r="42" fill="none" stroke="{A}" stroke-width="6" stroke-linecap="round" stroke-dasharray="{C:.0f}" transform="rotate(-90 80 88)"><animate attributeName="stroke-dashoffset" from="{C:.0f}" to="0" dur="1.6s" fill="freeze"/></circle><text x="80" y="99" font-size="32" font-weight="700" fill="{HI}" text-anchor="middle">{cur}</text><text x="80" y="156" font-size="13.5" fill="{TXT}" text-anchor="middle">day streak</text>'
    for i,(n,t) in enumerate(((cal['totalContributions'],'contributions in a year'),(merged,'pull requests merged'),(u['repositories']['totalCount']-1,'public projects'))): b+=f'<text x="222" y="{57+i*43}" font-size="25" font-weight="700" fill="{HI}" text-anchor="end">{n}</text><text x="236" y="{55+i*43}" font-size="14.5" fill="{TXT}">{t}</text>'
    return panel(410,176,b,f'{cur} day streak, {cal["totalContributions"]} contributions in a year')
def langs(A):
    top=lang.most_common(5); m=top[0][1]; tot=sum(lang.values()); b=f'<text x="24" y="34" font-size="15" font-weight="600" fill="{HI}">Most used languages</text>'
    for i,(n,s) in enumerate(top): y=60+i*23; b+=f'<text x="24" y="{y+4}" font-size="13.5" fill="#dbe6ea">{n}</text><rect x="110" y="{y-4}" width="226" height="7" rx="3.5" fill="{LINE}"/><rect x="110" y="{y-4}" width="{226*s/m:.0f}" height="7" rx="3.5" fill="{A}" fill-opacity="{1-i*.13:.2f}"/><text x="386" y="{y+4}" font-size="13" fill="{TXT}" text-anchor="end">{100*s/tot:.0f}%</text>'
    return panel(410,176,b,'Most used languages: '+', '.join(n for n,_ in top))
def snake(A):
    C,GX,GY,T,go=14.7,40,48,26,.94; E='#252e36'; pts=[(GX-7*C,GY)]; pos={}
    op=lambda c:0 if not c else .35 if c<4 else .55 if c<10 else .78 if c<18 else 1
    for i in range(len(W)):
        for j in (range(7) if i%2==0 else range(6,-1,-1)): pts.append((GX+i*C,GY+j*C)); pos[i,j]=len(pts)-1
    pts.append((GX+(len(W)+8)*C,pts[-1][1])); d=[0]
    for p,q in zip(pts,pts[1:]): d.append(d[-1]+abs(p[0]-q[0])+abs(p[1]-q[1]))
    b='<g clip-path="url(#z)">'; seen=''
    for i,w in enumerate(W):
        m=w['contributionDays'][0]['date'][:7]
        if m!=seen and i<len(W)-2:
            if seen: b+=f'<text x="{GX+i*C-5:.0f}" y="28" font-size="11.5" fill="{TXT}">{datetime.date.fromisoformat(m+"-01"):%b}</text>'
            seen=m
        for x in w['contributionDays']:
            c,j=x['contributionCount'],x['weekday']; r=f'x="{GX+i*C-5.7:.1f}" y="{GY+j*C-5.7:.1f}" width="11.4" height="11.4" rx="2.6"'; b+=f'<rect {r} fill="{E}"/>'
            if c: b+=f'<rect {r} fill="{A}" fill-opacity="{op(c)}"><animate attributeName="fill-opacity" dur="{T}s" repeatCount="indefinite" calcMode="discrete" keyTimes="0;{d[pos[i,j]]/d[-1]*go:.4f};.985" values="{op(c)};0;{op(c)}"/></rect>'
    path='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)
    for s in range(6,-1,-1): z=12.4-s*.7; b+=f'<rect x="{-z/2:.1f}" y="{-z/2:.1f}" width="{z:.1f}" height="{z:.1f}" rx="3.6" fill="#fff" fill-opacity="{1-s*.1:.1f}"><animateMotion dur="{T}s" begin="{s*C/d[-1]*T*go-T:.3f}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;1;1" keyTimes="0;{go};1" path="{path}"/></rect>'
    return panel(846,166,b+'</g>',f'Contribution calendar, {cal["totalContributions"]} contributions in the last year')
def graph(A):
    L=days[-31:]; X0,X1,Y0,Y1=52,820,176,54; t=(max(c for _,c in L)//10+1)*10; px=lambda i:X0+(X1-X0)*i/30; py=lambda c:Y0-(Y0-Y1)*c/t; b=f'<text x="24" y="32" font-size="15" font-weight="600" fill="{HI}">Last 31 days</text>'
    for g in range(0,t+1,10): b+=f'<path d="M{X0} {py(g):.0f}H{X1}" stroke="{LINE}"/><text x="{X0-10}" y="{py(g)+4:.0f}" font-size="11.5" fill="{TXT}" text-anchor="end">{g}</text>'
    ln='M'+'L'.join(f'{px(i):.1f} {py(c):.1f}' for i,(_,c) in enumerate(L)); b+=f'<path d="{ln}L{X1} {Y0}L{X0} {Y0}Z" fill="{A}" fill-opacity=".16"/><path d="{ln}" fill="none" stroke="{A}" stroke-width="2.5" stroke-linejoin="round"/>'
    for i,(dt,c) in enumerate(L):
        if i%5==0: q=datetime.date.fromisoformat(dt); b+=f'<text x="{px(i):.0f}" y="198" font-size="11.5" fill="{TXT}" text-anchor="middle">{q.day} {q:%b}</text>'
    return panel(846,212,b,'Contributions per day over the last 31 days')
def count(t):
    t,a=re.subn(r'\d+ pull requests merged',f'{merged} pull requests merged',t); t,b=re.subn(r'Into \d+ open source projects',f'Into {projects} open source projects',t)
    assert a and b,'the merged pull requests line is missing'
    return t
def draw(o):
    for n,f in (('stats',stats),('languages',langs),('snake',snake),('graph',graph)): (o/f'{n}.svg').write_text(f(MINT),encoding='utf8',newline='\n')
if __name__=='__main__':
    user=ask(); load(user,merged_prs(user)); draw(im)
    for f in (im/'record-1.svg',h/'README.md'): f.write_text(count(f.read_text(encoding='utf8')),encoding='utf8',newline='\n')
    print(f'{cur} day streak, {cal["totalContributions"]} contributions, {merged} merged into {projects} projects, {u["repositories"]["totalCount"]-1} public projects')
