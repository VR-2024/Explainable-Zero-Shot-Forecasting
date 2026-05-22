import requests, time
headers = {'Authorization': 'Bearer demo-token-123'}
r = requests.get('http://localhost:8000/jobs', headers=headers, timeout=30).json()
if not r:
    print("No jobs found")
    exit()
job_id = r[0]['job_id']
print('Watching job:', job_id)
for i in range(120):
    s = requests.get(f'http://localhost:8000/forecast/{job_id}/status', headers=headers, timeout=10).json()
    status = s['status']
    msg = s['message']
    print(f'  [{i+1}] {status} - {msg}')
    if status in ('completed', 'failed'):
        print('Final status:', status)
        if s.get('error'):
            print('Error:', s['error'])
        break
    time.sleep(3)
