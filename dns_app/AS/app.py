import socket, os

HOST = "0.0.0.0"
PORT = 53533
DB_FILE = "records.txt"

def load_db():
    db = {}
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line: 
                    continue
                # NAME VALUE TTL
                parts = line.split()
                if len(parts) == 3:
                    name, value, ttl = parts
                    db[name] = (value, ttl)
    return db

def save_db(db):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        for name, (value, ttl) in db.items():
            f.write(f"{name} {value} {ttl}\n")

def parse_msg(msg: str):
    # accept either newline-separated or space-separated key=val-like pairs
    # expected keys: TYPE, NAME, VALUE(optional), TTL(optional)
    tokens = []
    for line in msg.replace("\r", "").split("\n"):
        line = line.strip()
        if line:
            tokens += line.split()
    kv = {}
    for t in tokens:
        if "=" in t:
            k, v = t.split("=", 1)
            kv[k.strip().upper()] = v.strip()
    return kv

def main():
    db = load_db()
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind((HOST, PORT))
    print(f"AS listening on UDP {HOST}:{PORT}")

    while True:
        data, addr = s.recvfrom(4096)
        msg = data.decode(errors="ignore")
        kv = parse_msg(msg)
        typ = kv.get("TYPE", "")
        name = kv.get("NAME", "")
        value = kv.get("VALUE")
        ttl = kv.get("TTL")

        if typ != "A" or not name:
            s.sendto(b"ERROR", addr)
            continue

        # register
        if value is not None and ttl is not None:
            db[name] = (value, ttl)
            save_db(db)
            s.sendto(b"OK", addr)
        else:
            # query
            if name in db:
                v, t = db[name]
                resp = f"TYPE=A NAME={name} VALUE={v} TTL={t}"
                s.sendto(resp.encode(), addr)
            else:
                s.sendto(b"NOTFOUND", addr)

if __name__ == "__main__":
    main()