# Prépare un dossier Kaggle à partir d'une demande runs/xxx.json
# {"notebook": "notebooks/....ipynb", "slug": "louloup-animation-personnages", "title": "...", "params": {"COMPTINE": "espace"}}
import json, sys, os, re
req=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out, exist_ok=True)
nb=json.load(open(req['notebook']))
cfg=''.join(nb['cells'][1]['source']) if isinstance(nb['cells'][1]['source'],list) else nb['cells'][1]['source']
for k,v in req.get('params',{}).items():
    val = repr(v) if isinstance(v, bool) else json.dumps(v, ensure_ascii=False)
    cfg=re.sub(rf'^{k}\s*=.*$', lambda m: f'{k} = {val}', cfg, flags=re.M)
nb['cells'][1]['source']=cfg
json.dump(nb, open(f'{out}/notebook.ipynb','w'), ensure_ascii=False)
json.dump({"id": f"navi1492/{req['slug']}", "title": req.get('title', req['slug']), "code_file": "notebook.ipynb",
  "language": "python", "kernel_type": "notebook", "is_private": True, "enable_gpu": True,
  "enable_internet": True, "machine_shape": "NvidiaTeslaT4", "dataset_sources": [], "competition_sources": [], "kernel_sources": []},
  open(f'{out}/kernel-metadata.json','w'), indent=1)
print(cfg)
