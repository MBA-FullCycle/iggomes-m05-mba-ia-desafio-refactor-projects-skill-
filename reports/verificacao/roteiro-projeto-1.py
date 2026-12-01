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
call("GET /","GET","/"); call("GET /health","GET","/health")
call("GET /produtos","GET","/produtos"); call("GET /produtos/1","GET","/produtos/1")
call("GET /produtos/busca","GET","/produtos/busca?q=a")
call("POST /produtos","POST","/produtos",{"nome":"Probe","descricao":"d","preco":10.5,"estoque":5,"categoria":"x"})
call("PUT /produtos/1","PUT","/produtos/1",{"nome":"Edit","descricao":"d","preco":11,"estoque":4,"categoria":"x"})
call("GET /usuarios","GET","/usuarios"); call("GET /usuarios/1","GET","/usuarios/1")
call("POST /usuarios","POST","/usuarios",{"nome":"P","email":"p@x.com","senha":"abc123"})
call("POST /login","POST","/login",{"email":"p@x.com","senha":"abc123"})
call("POST /pedidos","POST","/pedidos",{"usuario_id":1,"itens":[{"produto_id":1,"quantidade":1}]})
call("GET /pedidos","GET","/pedidos"); call("GET /pedidos/usuario/1","GET","/pedidos/usuario/1")
call("PUT /pedidos/1/status","PUT","/pedidos/1/status",{"status":"aprovado"})
call("GET /relatorios/vendas","GET","/relatorios/vendas")
call("POST /pedidos invalid","POST","/pedidos",{})
call("GET /produtos/9999","GET","/produtos/9999")
call("DELETE /produtos/2","DELETE","/produtos/2")
call("POST /admin/query","POST","/admin/query",{"sql":"SELECT 1 AS x"})
call("POST /admin/reset-db","POST","/admin/reset-db")
