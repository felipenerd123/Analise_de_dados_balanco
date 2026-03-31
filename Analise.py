
import requests

base_url = "https://laboratoriodefinancas.com/api/v2"
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzc2NTEyNTU3LCJpYXQiOjE3NzM5MjA1NTcsImp0aSI6IjFkM2QxMDA0YTI4ZDRjMzk5N2ZhM2Q2ZTg3OTZhNjhlIiwidXNlcl9pZCI6Ijk3In0.M83oF3cJTJHKAk36o8hVl72eIzopngrBieqXDqOqgTc"
params = {
    "id_pais": "76,840",
    "id_produto": "1701,1001",
    "tipo_operacao": "EXP",
    "periodo": "2023,2024",
}
resp = requests.get(
    f"{base_url}/pesquisa/operacao",
    headers={"Authorization": f"Bearer {token}"},
    params=params,
)
print(resp.json())
