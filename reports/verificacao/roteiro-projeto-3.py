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
call("GET /", "GET", "/"); call("GET /health", "GET", "/health")
call("GET /users", "GET", "/users"); call("GET /users/1", "GET", "/users/1")
u = call("POST /users", "POST", "/users", {"name": "Probe", "email": "probe@x.com", "password": "secret123", "role": "user"})
call("PUT /users/1", "PUT", "/users/1", {"name": "Renamed"})
call("GET /users/1/tasks", "GET", "/users/1/tasks")
call("POST /login", "POST", "/login", {"email": "probe@x.com", "password": "secret123"})
call("GET /categories", "GET", "/categories")
call("POST /categories", "POST", "/categories", {"name": "ProbeCat", "color": "#112233"})
call("PUT /categories/1", "PUT", "/categories/1", {"name": "Edited"})
call("GET /tasks", "GET", "/tasks"); call("GET /tasks/1", "GET", "/tasks/1")
call("POST /tasks", "POST", "/tasks", {"title": "Probe task", "user_id": 1, "category_id": 1, "priority": 2})
call("PUT /tasks/1", "PUT", "/tasks/1", {"status": "done"})
call("GET /tasks/search", "GET", "/tasks/search?q=a")
call("GET /tasks/stats", "GET", "/tasks/stats")
call("GET /reports/summary", "GET", "/reports/summary")
call("GET /reports/user/1", "GET", "/reports/user/1")
call("POST /tasks invalid", "POST", "/tasks", {})
call("GET /tasks/9999", "GET", "/tasks/9999")
call("DELETE /tasks/2", "DELETE", "/tasks/2")
call("DELETE /categories/2", "DELETE", "/categories/2")
call("DELETE /users/2", "DELETE", "/users/2")
