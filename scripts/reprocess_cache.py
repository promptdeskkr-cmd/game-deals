"""Reprocess approved cached responses once. No network, no changes to source repository.
Output is an isolated staging directory for reviewed atomic Git commit."""
import argparse,json
from pathlib import Path
from common import load,write,validate,steam_id,index_for
from parse_requirements import game,Review
from requirements_catalog import catalog_game,validate_catalog,merged_index
def replay(root,rawdir,out=None,checked_at=None):
    d=root/'data'
    h=load(d/'hardware.json');games=load(d/'games.json');q=load(d/'needs_review.json')
    if not isinstance(q,dict):raise ValueError('review queue must be object')
    cp=d/'requirements-catalog.json';catalog=load(cp) if cp.exists() else []
    validate(h,games);validate_catalog(catalog)
    known=index_for(games);partial={g['id']:g for g in catalog};report=[]
    for file in sorted(rawdir.glob('*.json')):
        app=file.stem
        if not app.isdigit() or app.startswith('0'):raise ValueError('invalid cache filename')
        key='steam:'+app
        if app in known or key not in q:
            report.append({'appid':app,'status':'skipped'});continue
        obj=load(file)
        row=obj.get(app)
        if not isinstance(row,dict) or row.get('success') is not True or not isinstance(row.get('data'),dict) or str(row['data'].get('steam_appid'))!=app:raise ValueError('invalid source identity '+app)
        data=row['data'];source_time=checked_at or q[key].get('first_seen')
        if not isinstance(source_time,str) or not source_time:raise ValueError('missing source date for '+app)
        try:
            g=game(data,app,h);g['checked_at']=source_time
            validate(h,games+[g]);games.append(g);known[app]=g['id'];partial.pop(g['id'],None);q.pop(key)
            report.append({'appid':app,'name':g['name'],'status':'full'})
        except Review as e:
            try:
                g=catalog_game(data,app,h,e);g['checked_at']=source_time
                partial[g['id']]=g
                q[key]={**q[key],'state':'partial','reason':str(e)[:350],'parser_version':'1.1'}
                t=g['tiers'].get('minimum',{})
                report.append({'appid':app,'name':g['name'],'status':'partial','ram_mb':t.get('ram_mb'),'storage_mb':t.get('storage_mb'),'cpu_exact':t.get('cpu_ids') is not None,'gpu_exact':t.get('gpu_models') is not None,'reason':str(e)})
            except Review as bad:
                report.append({'appid':app,'status':'manual','reason':str(bad)})
    catalog=[g for g in partial.values() if steam_id(g['url']) not in known]
    validate(h,games);validate_catalog(catalog)
    result={'games':len(games),'catalog':len(catalog),'queue':len(q),'results':report}
    if out:
        # Explicit isolated output only; refuse to write to production files or overwrite staging.
        if out.resolve()==d.resolve() or out.exists():raise ValueError('output must be a new staging directory')
        out.mkdir(parents=True)
        for name,obj in [('games',games),('needs_review',q),('requirements-catalog',catalog),('game-index',merged_index(games,catalog))]:write(out/(name+'.json'),obj)
        write(out/'replay-report.json',result)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path('.'));p.add_argument('--raw-dir',type=Path,required=True);p.add_argument('--output',type=Path);p.add_argument('--source-time',help='timestamp of captured source (not reprocess time)');a=p.parse_args()
    print(json.dumps(replay(a.root,a.raw_dir,a.output,a.source_time),ensure_ascii=False,indent=2))
