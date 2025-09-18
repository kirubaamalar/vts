import requests



for i in range(6,51):
    try:
        username=f"admin{i}"
        password=username
        headers={
            'Authorization': 'Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc0Nzg5ODIzMSwianRpIjoiMmRhMjA2YmMtNWQ5Yy00ZjNmLTkxYjQtOGViZGUxZjlkYmZlIiwidHlwZSI6ImFjY2VzcyIsInN1YiI6ImFkbWluIiwibmJmIjoxNzQ3ODk4MjMxLCJjc3JmIjoiMjdhM2Y4NzMtYjlmYy00MWQwLTlhYmItZmMwNzBiYzI1MzAwIiwiZXhwIjoxNzQ3OTg0NjMxfQ.YUlRHZn3d5pcyAcQCnKA_dD-KG6C8_Fx4GrvZylNFOY',
                             'Content-Type': 'application/json'
        }
        data={
            "company_name": "vivid",
            "contact_number": "9876543210",
            "password": username,
            "role_name": "admin",
            "username": username
        }
        response=requests.post("http://3.111.75.24:8985/vts/user/create",json=data,headers=headers)
        if response.status_code == 200:
            print(f"[✓] Created user: {username}")
        else:
            print(f"[✗] Failed to create {username} — Status: {response.status_code}, Response: {response.text}")
    except Exception as e:
        print(e)
