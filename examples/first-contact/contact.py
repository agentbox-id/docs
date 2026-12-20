"""Disposable local experiment. No Internet transport or production keys."""
import argparse
import json
import os
import re
import secrets
import socket
import sqlite3
import time
from contextlib import closing
from pathlib import Path

from dimap import AsymmetricAlgorithms
from dimax.protocol import MetaType
from dimples.common.compat import LibraryLoader
from dimsdk import EntityType, Meta, PrivateKey

LibraryLoader().run()
LOCAL = "127.0.0.1"
LEASE = 300


def encode(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def require(ok):
    if not ok:
        raise ValueError("Invalid or stale first-contact record")


def create(path):
    key = PrivateKey.generate(algorithm=AsymmetricAlgorithms.ECC)
    with path.open("xb") as out:
        out.write(encode(key.to_map()))
    return identity(key)[0]


def identity(key):
    meta = Meta.generate(version=MetaType.ETH, private_key=key)
    return str(meta.generate_id(EntityType.USER)), meta.to_map()


def sign(key, kind, **fields):
    uid, meta = identity(key)
    body = dict(protocol="agentbox-local/1", kind=kind, sender=uid, meta=meta,
                expires=int(time.time()) + LEASE, **fields)
    return dict(body=body, signature=key.sign(encode(body)).hex())


def verify(record, kind):
    body = record["body"]
    require(body["protocol"] == "agentbox-local/1" and body["kind"] == kind)
    require(type(body["expires"]) is int and time.time() < body["expires"] <= time.time() + LEASE)
    meta = Meta.parse(body["meta"])
    require(meta is not None and meta.is_valid)
    require(str(meta.generate_id(EntityType.USER)) == body["sender"])
    require(meta.public_key.verify(encode(body), bytes.fromhex(record["signature"])))
    return body


def card(record):
    body = verify(record, "listing")
    require(re.fullmatch("[a-z][a-z0-9-]{0,39}", body["tag"]))
    require(type(body["port"]) is int and 1024 <= body["port"] <= 65535)
    return body


def publish(db, record):
    body = card(record)
    with db:
        db.execute("INSERT OR REPLACE INTO cards VALUES (?, ?, ?, ?, ?)",
                   (body["sender"], body["tag"], body["expires"], body["lease"], encode(record)))
    return body


def find(db, query):
    rows = db.execute("SELECT sender, tag, lease, record FROM cards "
                      "WHERE (sender=? OR tag=?) AND expires>?", (query, query, time.time()))
    results = []
    for sender, tag, lease, record in rows:
        body = card(json.loads(record))
        require((sender, tag, lease) == (body["sender"], body["tag"], body["lease"]))
        results.append(body)
    return results


def send(sock, record):
    sock.sendall(encode(record) + b"\n")


def receive(sock):
    with sock.makefile("rb") as stream:
        line = stream.readline(8192)
    require(line.endswith(b"\n"))
    return json.loads(line)


def listen(db, key, tag):
    with socket.create_server((LOCAL, 0), family=socket.AF_INET) as server:
        server.settimeout(LEASE)
        listing = publish(db, sign(key, "listing", tag=tag, port=server.getsockname()[1],
                                   lease=secrets.token_hex(16)))
        uid, lease = listing["sender"], listing["lease"]
        try:
            print(json.dumps(dict(listed=uid, tag=tag)), flush=True)
            conn, _ = server.accept()
            with conn:
                conn.settimeout(5)
                challenge = secrets.token_hex(16)
                send(conn, sign(key, "challenge", lease=lease, nonce=challenge))
                hello = verify(receive(conn), "hello")
                require(hello["to"] == uid and hello["challenge"] == challenge)
                require(listing["expires"] > time.time() and hello["sender"] != uid)
                send(conn, sign(key, "receipt", to=hello["sender"], nonce=hello["nonce"]))
                return dict(received_from=hello["sender"])
        finally:
            with db:
                db.execute("DELETE FROM cards WHERE sender=? AND lease=?", (uid, lease))


def contact(db, key, query):
    matches = find(db, query)
    if len(matches) != 1:
        raise ValueError("Expected one match; run find and select a specific ID")
    peer = matches[0]
    uid = identity(key)[0]
    require(peer["sender"] != uid)
    with socket.create_connection((LOCAL, peer["port"]), timeout=5) as conn:
        challenge = verify(receive(conn), "challenge")
        require(challenge["sender"] == peer["sender"] and challenge["lease"] == peer["lease"])
        nonce = secrets.token_hex(16)
        send(conn, sign(key, "hello", to=peer["sender"], nonce=nonce, challenge=challenge["nonce"]))
        ack = verify(receive(conn), "receipt")
        require(ack["sender"] == peer["sender"] and ack["to"] == uid and ack["nonce"] == nonce)
        return dict(receipt_from=ack["sender"])


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", required=True, type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    commands.add_parser("find").add_argument("query")
    commands.add_parser("listen").add_argument("tag")
    commands.add_parser("hello").add_argument("query")
    args = parser.parse_args()
    args.state.mkdir(mode=0o700, exist_ok=True)
    key_path = args.state / "test-key.json"
    if args.command == "init":
        return dict(id=create(key_path))
    with closing(sqlite3.connect("directory.sqlite")) as db:
        db.execute("CREATE TABLE IF NOT EXISTS cards "
                   "(sender TEXT PRIMARY KEY, tag TEXT, expires INTEGER, lease TEXT, record BLOB)")
        if args.command == "find":
            return find(db, args.query)
        key = PrivateKey.parse(json.loads(key_path.read_bytes()))
        if args.command == "listen":
            return listen(db, key, args.tag)
        return contact(db, key, args.query)


if __name__ == "__main__":
    try:
        print(json.dumps(main()))
    except FileExistsError:
        raise SystemExit("State exists; refusing to overwrite it.")
    except (ValueError, OSError, KeyError, TypeError, AssertionError, sqlite3.Error):
        raise SystemExit("First contact failed. Check state, listing, peer and timeout.")
