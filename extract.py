import json,sys
src,dst=sys.argv[1:3]
d=json.load(open(src))
K=['faction','won','alive','eliminated_turn','cities','cities_at_turns','population','vp','cities_lost','cities_captured','techs','rank','buildings_completed']
rows=[{'seed':g['seed'],'turns':g['turns'],'outcome':g['outcome'],'winners':g['winner_factions'],
       'factions':[p.get('faction') for p in g['players']],'captures':g['city_captures'],
       'players':[{k:p.get(k) for k in K} for p in g['players']]} for g in d['games']]
json.dump({'meta':d['meta'],'games':rows},open(dst,'w'))
