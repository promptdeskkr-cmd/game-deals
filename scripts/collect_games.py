"""Incremental collection. Default offline dry-run; explicit --live --apply for operation."""
import argparse, json, time, urllib.request, urllib.error
from pathlib import Path
from common import load,write,validate,steam_id,index_for,now
from legacy import array
from parse_requirements import game, Review
from requirements_catalog import catalog_game, validate_catalog, merged_index
def fetch(app):
    url=f'https://store.steampowered.com/api/appdetails?appids={app}&cc=kr&l=english'
    req=urllib.request.Request(url,headers={'User-Agent':'GameDealsRequirements/1.0 (public game requirements checker)','Accept':'application/json'})
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs):return None
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=15) as r:
        if r.geturl()!=url:raise OSError('unexpected redirect')
        raw=r.read(1000001)
        if len(raw)>1000000:raise OSError('response too large')
        obj=json.loads(raw)
    row=obj.get(app,{})
    if not row.get('success') or not isinstance(row.get('data'),dict):raise Review('store data unavailable')
    data=row['data']
    if str(data.get('steam_appid'))!=app:raise Review('response App ID mismatch')
    return data
def collect(deals,h,games,queue,provider,max_new=10,delay=0,catalog=None):
    validate(h,games)
    if not isinstance(queue,dict):raise ValueError('invalid review queue')
    games=list(games);queue=dict(queue);known=index_for(games)
    partial=None if catalog is None else list(catalog)
    if partial is not None:validate_catalog(partial)
    partial_ids={g['id'] for g in partial or []}
    stats={'deals':len(deals),'existing':0,'attempted':0,'added':0,'new_review':0,'deferred':0,'queued_skip':0,'unsupported':0,'duplicates':0,'transient':0}
    if partial is not None:stats['partial_added']=0
    seen=set()
    for d in deals:
        if not isinstance(d,dict):raise ValueError('invalid DEALS row')
        url=d.get('url','');app=steam_id(url)
        if not app:
            stats['unsupported']+=1
            # Do not guess cross-store identity; retain one review row per stable deal id.
            deal_id=d.get('id')
            if type(deal_id) not in (str,int) or not str(deal_id):continue
            key='deal:'+str(deal_id)
            if key not in queue:
                from urllib.parse import urlsplit
                try:u=urlsplit(url)
                except (ValueError,TypeError):u=None
                safe_url=url if u and u.scheme=='https' and u.netloc and not u.username and not u.password else ''
                queue[key]={'reason':'non-Steam or unsupported store URL; no title matching','title':str(d.get('title',''))[:250],'url':safe_url[:500],'state':'manual','first_seen':now()}
                stats['new_review']+=1
            continue
        if app in seen:stats['duplicates']+=1;continue
        seen.add(app)
        if app in known:
            stats['existing']+=1;queue.pop('steam:'+app,None);continue
        key='steam:'+app
        if key in queue or 'steam-'+app in partial_ids:stats['queued_skip']+=1;continue
        if stats['attempted']>=max_new:stats['deferred']+=1;continue
        stats['attempted']+=1
        if delay:time.sleep(delay)
        data=None
        try:
            data=provider(app)
            g=game(data,app,h);g['checked_at']=now()
            validate(h,games+[g])
            games.append(g);known[app]=g['id'];stats['added']+=1
        except Review as e:
            queue[key]={'reason':str(e)[:350],'title':str(d.get('title',''))[:250],'url':'https://store.steampowered.com/app/'+app+'/','state':'manual','first_seen':now()}
            stats['new_review']+=1
            if partial is not None and data is not None:
                try:
                    item=catalog_game(data,app,h,e);item['checked_at']=now()
                    partial.append(item);partial_ids.add(item['id'])
                    queue[key]['state']='partial'
                    stats['partial_added']+=1
                except Review:pass  # no usable source: retain manual review
        except (urllib.error.HTTPError,urllib.error.URLError,TimeoutError,OSError,json.JSONDecodeError) as e:
            stats['transient']+=1
            # Stop on throttling/transport failure; next existing run can retry safely.
            stats['stop_reason']=type(e).__name__+(' '+str(e.code) if isinstance(e,urllib.error.HTTPError) else '')
            break
    validate(h,games)
    if partial is not None:
        partial=[g for g in partial if g['id'] not in set(known.values())]
        validate_catalog(partial)
        if not stats['transient']:catalog[:]=partial
    return games,queue,stats
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--root',type=Path,default=Path('.'))
    p.add_argument('--fixture',type=Path,help='offline appid -> appdetails data fixture')
    p.add_argument('--live',action='store_true',help='explicitly allow Steam Store endpoint after policy check')
    p.add_argument('--apply',action='store_true',help='write validated DB; no git operations')
    p.add_argument('--max-new',type=int,default=10)
    args=p.parse_args()
    if args.live==bool(args.fixture):p.error('choose exactly one of --fixture or --live')
    if not 1<=args.max_new<=30:p.error('max-new must be 1..30')
    root=args.root;d=root/'data'
    h=load(d/'hardware.json');games=load(d/'games.json');q=load(d/'needs_review.json')
    catalog_path=d/'requirements-catalog.json'
    catalog=load(catalog_path) if catalog_path.exists() else []
    validate_catalog(catalog)
    deals=array((root/'index.html').read_text(encoding='utf-8'),'DEALS')
    if args.fixture:
        fixtures=load(args.fixture)
        def provider(app):
            if app not in fixtures:raise Review('fixture not available')
            return fixtures[app]
    else:provider=fetch
    g,q,s=collect(deals,h,games,q,provider,args.max_new,2 if args.live else 0,catalog=catalog)
    if args.apply:
        # Never apply fixture data to the real repo by accident.
        if args.fixture:p.error('fixture mode is dry-run only')
        # On any transport outage preserve all previously published files, no partial transaction.
        if s['transient']:print(json.dumps(s,ensure_ascii=False));raise SystemExit(2)
        write(d/'games.json',g);write(d/'needs_review.json',q)
        # link index is derived; version-control all changes in a single commit.
        write(catalog_path,catalog)
        write(d/'game-index.json',merged_index(g,catalog))
    print(json.dumps(s,ensure_ascii=False,indent=2))
    if s['transient']:raise SystemExit(2)
if __name__=='__main__':main()
