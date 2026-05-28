import base64

user = "logs-dev"
password = "xxx"
encoded = base64.encodebytes(f"{user}:{password}".encode())
authorization = f"Basic {encoded}"

print(authorization)
# echo -n "logs-dev:xxx" | base64