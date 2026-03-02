from flask import Flask, request, Response
import socket, urllib.request

app = Flask(__name__)

def udp_query(as_ip, as_port, hostname, timeout=2):
    msg = f"TYPE=A NAME={hostname}"
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    s.sendto(msg.encode(), (as_ip, int(as_port)))
    data, _ = s.recvfrom(4096)
    return data.decode(errors="ignore")

@app.get("/fibonacci")
def fib_proxy():
    hostname = request.args.get("hostname")
    fs_port = request.args.get("fs_port")
    number = request.args.get("number")
    as_ip = request.args.get("as_ip")
    as_port = request.args.get("as_port")

    if not all([hostname, fs_port, number, as_ip, as_port]):
        return Response("Bad Request", status=400)

    # 1) ask AS
    try:
        resp = udp_query(as_ip, as_port, hostname).strip()
    except Exception:
        return Response("AS not reachable", status=500)

    if resp == "NOTFOUND" or resp == "ERROR":
        return Response("DNS record not found", status=400)

    # parse: TYPE=A NAME=... VALUE=ip TTL=...
    parts = {}
    for t in resp.split():
        if "=" in t:
            k, v = t.split("=", 1)
            parts[k] = v
    ip = parts.get("VALUE")
    if not ip:
        return Response("Bad DNS response", status=500)

    # 2) call FS
    url = f"http://{ip}:{fs_port}/fibonacci?number={number}"
    try:
        with urllib.request.urlopen(url, timeout=3) as r:
            body = r.read().decode(errors="ignore")
            return Response(body, status=200, mimetype="text/plain")
    except Exception:
        return Response("FS error", status=500)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)