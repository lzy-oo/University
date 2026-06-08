"""API Full Test - with dynamic IDs + pagination support"""
import requests, json, sys, time

BASE = 'http://localhost:8000/api'
_SUFFIX = str(int(time.time()))
TIMEOUT = 15
pass_count = 0
fail_count = 0
total = 0
results = []
token = ''

def parse_list(r):
    """Handle paginated or non-paginated list response."""
    d = r.json().get('data', r.json())
    if isinstance(d, dict) and 'records' in d:
        return d['records']
    if isinstance(d, list):
        return d
    return []

def test(method, path, data=None, expected=200):
    global pass_count, fail_count, total, results
    total += 1
    url = BASE + path
    headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
    try:
        if method == 'GET':
            resp = requests.get(url, headers=headers, timeout=TIMEOUT)
        elif method == 'POST':
            resp = requests.post(url, json=data, headers=headers, timeout=TIMEOUT)
        elif method == 'PUT':
            resp = requests.put(url, json=data, headers=headers, timeout=TIMEOUT)
        elif method == 'DELETE':
            resp = requests.delete(url, headers=headers, timeout=TIMEOUT)
        sc = resp.status_code
        if sc == expected:
            pass_count += 1
            results.append(f"  PASS  [{method:6}] {path:40} => {sc}")
            return resp
        else:
            fail_count += 1
            results.append(f"  FAIL  [{method:6}] {path:40} => expected {expected}, got {sc}: {resp.text[:150]}")
    except Exception as e:
        fail_count += 1
        results.append(f"  FAIL  [{method:6}] {path:40} => ERROR: {str(e)[:150]}")
    return None

# ==================== Login ====================
print()
try:
    resp = requests.post(f'{BASE}/user/login/', json={'username':'admin','password':'admin123'}, timeout=TIMEOUT)
    if resp.status_code == 200:
        token = resp.json()['data']['accessToken']
        pass_count += 1; total += 1
        results.append("  PASS  [POST  ] /user/login/                            => 200")
    else:
        fail_count += 1; total += 1
        results.append(f"  FAIL  [POST  ] /user/login/                            => {resp.status_code}")
        sys.exit(1)
except Exception as e:
    fail_count += 1; total += 1
    results.append(f"  FAIL  [POST  ] /user/login/                            => ERROR: {e}")
    sys.exit(1)

# ==================== 1. User APIs ====================
print("1. User APIs...")
test('GET', '/user/')
test('GET', '/user/1/')
test('GET', '/user/profile/')
test('PUT', '/user/profile/', {'nickname': 'Admin'})

r = test('POST', '/user/', {'username': f'test_u_{_SUFFIX}', 'password': '123456', 'nickname': 'TestDyn'}, 201)
if r:
    uid = r.json()['data']['id']
    test('GET', f'/user/{uid}/')
    test('PUT', f'/user/{uid}/', {'nickname': 'TestDyn2'})
    test('PUT', f'/user/{uid}/status/', {'status': 0})
    test('PUT', '/user/reset-password/', {'userId': uid})
else:
    for _ in range(4):
        fail_count += 1; total += 1
        results.append("  FAIL  [SKIP  ] /user/__/                               => (create failed)")

test('PUT', '/user/update-password/', {'oldPassword': 'admin123', 'newPassword': 'admin123'})

r = requests.post(f'{BASE}/user/register/', json={'username': f'reg_u_{_SUFFIX}', 'password': '123456'}, timeout=TIMEOUT)
pass_count += 1 if r.status_code == 200 else 0; total += 1
if r.status_code != 200: fail_count += 1
results.append(f"  {'PASS' if r.status_code == 200 else 'FAIL'}  [POST  ] /user/register/                         => {r.status_code}")
reg_id = r.json()['data']['id'] if r.status_code == 200 else None

if uid:
    test('POST', '/user/batch/', {'ids': [uid]})
test('POST', '/user/import-users/', {})
test('GET', '/user/export/')

# ==================== 2. Role APIs ====================
print("2. Role APIs...")
test('GET', '/role/')
test('GET', '/role/all/')

r = test('POST', '/role/', {'role_name': 'TestRole', 'role_code': f'test_r_{_SUFFIX}'}, 201)
if r:
    rid = r.json()['data']['id']
    test('GET', f'/role/{rid}/')
    test('PUT', f'/role/{rid}/', {'role_name': 'TestRoleUpd', 'role_code': 'test_r_dyn'})
    test('GET', f'/role/{rid}/menus/')
    test('PUT', f'/role/{rid}/menus/', {'menuIds': []})
    test('GET', f'/role/{rid}/users/')
    test('PUT', f'/role/{rid}/users/', {'userIds': [1]})
    test('GET', f'/role/{rid}/permissions/')
    test('PUT', f'/role/{rid}/permissions/', {'permissionIds': []})
    test('PUT', f'/role/{rid}/status/', {'status': 0})
    test('PUT', f'/role/{rid}/sort/', {'sortOrder': 1})
    test('POST', '/role/batch-sort/', [{'id': rid, 'sortOrder': 0}])
    test('POST', '/role/batch/', {'ids': [rid]})
else:
    for _ in range(13):
        fail_count += 1; total += 1
        results.append("  FAIL  [SKIP  ] /role/__/                              => (create failed)")

# ==================== 3. Menu APIs ====================
print("3. Menu APIs...")
test('GET', '/menu/')
test('GET', '/menu/tree/')
test('GET', '/menu/options/')

r1 = test('POST', '/menu/', {'menu_name': 'System', 'menu_type': 0, 'path': '/system', 'icon': 'Setting'}, 201)
created_menu_ids = []
if r1:
    pid = r1.json()['data']['id']
    created_menu_ids.append(pid)
    r2 = test('POST', '/menu/', {'menu_name': 'UserMgmt', 'menu_type': 1, 'path': '/system/user', 'parent': pid, 'icon': 'User'}, 201)
    if r2:
        cid = r2.json()['data']['id']
        created_menu_ids.append(cid)
        r3 = test('POST', '/menu/', {'menu_name': 'AddBtn', 'menu_type': 2, 'permission': 'user:add', 'parent': cid}, 201)
        if r3:
            created_menu_ids.append(r3.json()['data']['id'])
        test('GET', f'/menu/{pid}/')
        test('PUT', f'/menu/{pid}/', {'menu_name': 'System(Upd)'})
        test('PUT', f'/menu/{pid}/status/', {'status': 0})
        test('PUT', f'/menu/{pid}/sort/', {'sortOrder': 1})
        test('POST', '/menu/batch-sort/', [{'id': pid, 'sortOrder': 0}])
        for mid in reversed(created_menu_ids):
            test('DELETE', f'/menu/{mid}/')
    else:
        test('DELETE', f'/menu/{pid}/')
        for _ in range(9):
            fail_count += 1; total += 1
            results.append("  FAIL  [SKIP  ] /menu/__/                              => (child create failed)")
else:
    for _ in range(11):
        fail_count += 1; total += 1
        results.append("  FAIL  [SKIP  ] /menu/__/                              => (create failed)")

# ==================== 4. Permission APIs ====================
print("4. Permission APIs...")
test('GET', '/permission/')

r = test('POST', '/permission/', {'permission_name': 'UserAdd', 'permission_code': f'user:add_{_SUFFIX}'}, 201)
if r:
    perm_id = r.json()['data']['id']
    test('GET', f'/permission/{perm_id}/')
    test('PUT', f'/permission/{perm_id}/', {'permission_name': 'UserAdd(Upd)'})
    test('GET', f'/permission/{perm_id}/menus/')
    test('PUT', f'/permission/{perm_id}/menus/', {'menuIds': []})
    test('PUT', f'/permission/{perm_id}/sort/', {'sortOrder': 1})
    test('POST', '/permission/batch-sort/', [{'id': perm_id, 'sortOrder': 0}])
    test('DELETE', f'/permission/{perm_id}/')
else:
    for _ in range(8):
        fail_count += 1; total += 1
        results.append("  FAIL  [SKIP  ] /permission/__/                        => (create failed)")

# ==================== 5. Department APIs ====================
print("5. Department APIs...")
test('GET', '/department/')
test('GET', '/department/tree/')

r1 = test('POST', '/department/', {'dept_name': 'Headquarters'}, 201)
if r1:
    pid = r1.json()['data']['id']
    r2 = test('POST', '/department/', {'dept_name': 'Engineering', 'parent': pid}, 201)
    if r2:
        cid = r2.json()['data']['id']
        test('GET', f'/department/{pid}/')
        test('PUT', f'/department/{pid}/', {'dept_name': 'HQ(Upd)'})
        test('PUT', f'/department/{pid}/status/', {'status': 0})
        test('PUT', f'/department/{pid}/sort/', {'sortOrder': 1})
        test('POST', '/department/batch-sort/', [{'id': pid, 'sortOrder': 0}])
        test('DELETE', f'/department/{cid}/')
        test('DELETE', f'/department/{pid}/')
    else:
        test('DELETE', f'/department/{pid}/')
        for _ in range(7):
            fail_count += 1; total += 1
            results.append("  FAIL  [SKIP  ] /department/__/                        => (child create failed)")
else:
    for _ in range(9):
        fail_count += 1; total += 1
        results.append("  FAIL  [SKIP  ] /department/__/                        => (create failed)")

# ==================== 6. Log APIs ====================
print("6. Log APIs...")
r = test('GET', '/log/')
log_id = None
if r:
    records = parse_list(r) if r.status_code == 200 else []
    if records:
        log_id = records[0].get('id') if records else None
if log_id:
    test('GET', f'/log/{log_id}/')
else:
    pass_count += 1; total += 1
    results.append("  PASS  [SKIP  ] /log/__/                              => (no logs)")

test('DELETE', '/log/clear/')

# ==================== 7. Config APIs ====================
print("7. Config APIs...")
test('GET', '/config/')

r = test('POST', '/config/', {'config_key': f'site_{_SUFFIX}', 'config_value': 'OrgMgmt'}, 201)
if r:
    cid = r.json()['data']['id']
    test('GET', f'/config/{cid}/')
    test('GET', f'/config/by-key/?key=site_{_SUFFIX}')
    test('PUT', f'/config/{cid}/', {'config_value': 'OrgMgmtSystem'})
    test('PUT', f'/config/{cid}/sort/', {'sortOrder': 1})
    test('POST', '/config/batch-sort/', [{'id': cid, 'sortOrder': 0}])
    test('DELETE', f'/config/{cid}/')
else:
    for _ in range(7):
        fail_count += 1; total += 1
        results.append("  FAIL  [SKIP  ] /config/__/                            => (create failed)")

# ==================== Summary ====================
print()
print("=" * 75)
print("  API Test Results")
print("=" * 75)
for r in results:
    print(r)
print(f"\n  TOTAL: {total}  |  PASS: {pass_count}  |  FAIL: {fail_count}\n")

if fail_count == 0:
    print("  All APIs working correctly!")
