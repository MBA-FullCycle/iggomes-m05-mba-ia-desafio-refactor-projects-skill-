import sys, json, requests
base = sys.argv[1]
def shape(v):
    if isinstance(v, dict): return {k: shape(x) for k, x in sorted(v.items())}
    if isinstance(v, list): return [shape(v[0])] if v else []
    return type(v).__name__
def call(label, m, path, body=None):
    r = requests.request(m, base + path, json=body, timeout=10)
    try: j = r.json()
    except Exception: j = r.text[:60]
    print(json.dumps({"ep": label, "status": r.status_code, "shape": shape(j)}, sort_keys=True))
    return j
call("POST /api/checkout ok","POST","/api/checkout",{"usr":"G","eml":"g@x.com","pwd":"senhaforte","c_id":2,"card":"4111222233334444"})
call("POST /api/checkout recusado","POST","/api/checkout",{"usr":"J","eml":"j@x.com","pwd":"123","c_id":1,"card":"5111222233334444"})
call("POST /api/checkout invalid","POST","/api/checkout",{})
call("GET /api/admin/financial-report","GET","/api/admin/financial-report")
call("DELETE /api/users/1","DELETE","/api/users/1")
