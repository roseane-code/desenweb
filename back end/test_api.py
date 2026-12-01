from app import app

client = app.test_client()

# Test API types
r = client.get('/api/types')
j = r.get_json()
print(f'GET /api/types: {r.status_code} - {j}')

# Test Pokemon API
r = client.get('/api/pokemon/pikachu')
j = r.get_json()
success = j.get('success', 'N/A') if j else 'N/A'
print(f'GET /api/pokemon/pikachu: {r.status_code} - success={success}')

# Test calculate effectiveness
r = client.get('/api/calculate-effectiveness?atk_type=fire&def_types=water')
j = r.get_json()
print(f'GET /api/calculate-effectiveness: {r.status_code} - {j}')

# Test builder POST
r = client.post('/builder', data={
    'locked_0': '',
    'locked_1': '',
    'locked_2': '',
    'locked_3': '',
    'locked_4': '',
    'locked_5': '',
    'type_filter': ''
})
print(f'POST /builder: {r.status_code}')

print('\nAPI tests complete!')