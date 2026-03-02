from flask import Flask, request, Response
import socket, json

app = Flask(__name__)

def udp_send(as_ip, as_port, msg: str, timeout=2):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    s.sendto(msg.encode(), (as_ip, int(as_port)))
    data, _ = s.recvfrom(4096)
    return data.decode(errors="ignore")

@app.put("/register")
def register():
    try:
        body = request.get_json(force=True)
        hostname = body["hostname"]
        ip = body["ip"]
        as_ip = body["as_ip"]
        as_port = body["as_port"]
    except Exception:
        return Response("Bad Request", status=400)

    # 按你们 lab 要求的格式：TYPE=A NAME=... VALUE=... TTL=10
    msg = f"TYPE=A NAME={hostname} VALUE={ip} TTL=10"
    try:
        resp = udp_send(as_ip, as_port, msg)
    except Exception:
        return Response("AS not reachable", status=500)

    if resp.strip() == "OK":
        return Response("Registered", status=201)
    return Response("Register failed", status=500)

def fib(n: int) -> int:
    if n < 0:
        raise ValueError
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a

@app.get("/fibonacci")
def fibonacci():
    num = request.args.get("number", None)
    if num is None:
        return Response("Bad Request", status=400)
    try:
        n = int(num)
        if n < 0:
            return Response("Bad Request", status=400)
    except Exception:
        return Response("Bad Request", status=400)

    return Response(str(fib(n)), status=200, mimetype="text/plain")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9090)