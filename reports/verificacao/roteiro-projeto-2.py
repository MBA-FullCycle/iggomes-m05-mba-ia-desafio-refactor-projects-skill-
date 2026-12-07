import os, sys, json, requests
base = sys.argv[1]
# Chave de administração exigida pela versão refatorada (o original ignora o header).
ADMIN = {"Authorization": "Bearer " + os.environ.get("ADMIN_API_KEY", "")}
def shape(v):
    if isinstance(v, dict): return {k: shape(x) for k, x in sorted(v.items())}
    if isinstance(v, list): return [shape(v[0])] if v else []
    return type(v).__name__
def call(label, m, path, body=None, headers=None):
    r = requests.request(m, base + path, json=body, headers=headers, timeout=10)
    try: j = r.json()
    except Exception: j = r.text[:60]
    print(json.dumps({"ep": label, "status": r.status_code, "shape": shape(j)}, sort_keys=True))
    return j
call("POST /api/checkout ok","POST","/api/checkout",{"usr":"G","eml":"g@x.com","pwd":"senhaforte","c_id":2,"card":"4111222233334444"})
call("POST /api/checkout recusado","POST","/api/checkout",{"usr":"J","eml":"j@x.com","pwd":"123","c_id":1,"card":"5111222233334444"})
call("POST /api/checkout invalid","POST","/api/checkout",{})
call("POST /api/checkout conta existente, senha certa","POST","/api/checkout",{"usr":"L","eml":"leonan@fullcycle.com.br","pwd":"123","c_id":2,"card":"4111222233334444"})
call("POST /api/checkout conta existente, senha errada","POST","/api/checkout",{"usr":"L","eml":"leonan@fullcycle.com.br","pwd":"errada","c_id":2,"card":"4111222233334444"})
call("GET /api/admin/financial-report sem credencial","GET","/api/admin/financial-report")
call("GET /api/admin/financial-report","GET","/api/admin/financial-report",headers=ADMIN)
call("DELETE /api/users/999 sem credencial","DELETE","/api/users/999")
call("DELETE /api/users/1","DELETE","/api/users/1",headers=ADMIN)
