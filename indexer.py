import argparse
import json
import re
import sqlite3
import urllib.request

def rpc(url, method, params):
    body = json.dumps({"jsonrpc":"2.0","id":1,"method":method,"params":params}).encode()
    request = urllib.request.Request(url, data=body, headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(request, timeout=15) as response:
        raw = response.read(8_000_001)
    return parse_rpc_response(raw)

def parse_rpc_response(raw):
    if len(raw) > 8_000_000:
        raise ValueError("RPC response exceeds limit")
    result = json.loads(raw)
    if (not isinstance(result, dict) or result.get("jsonrpc") != "2.0"
        or type(result.get("id")) is not int or result["id"] != 1
        or "error" in result or result.get("result") is None):
        raise RuntimeError("RPC returned no valid result")
    return result["result"]

def quantity(value):
    if not isinstance(value,str) or not re.fullmatch(r"0x[0-9a-fA-F]+",value):
        raise ValueError("Invalid quantity")
    n = int(value,16)
    if n > 2**53-1:
        raise ValueError("Quantity exceeds interoperable JSON integer range")
    return n

def hash32(value):
    if not isinstance(value,str) or not re.fullmatch(r"0x[0-9a-fA-F]{64}",value):
        raise ValueError("Invalid hash")
    return value.lower()

def normalize(block):
    from datetime import datetime, timezone
    if not isinstance(block, dict):
        raise ValueError("Expected block object")
    timestamp = quantity(block["timestamp"]) * 1000
    if timestamp > 253402300799999:
        raise ValueError("Unsupported timestamp")
    used, limit = quantity(block["gasUsed"]), quantity(block["gasLimit"])
    if used > limit or not isinstance(block["transactions"],list):
        raise ValueError("Invalid block")
    return {"number":quantity(block["number"]),"timestamp":timestamp,
            "date":datetime.fromtimestamp(timestamp/1000,timezone.utc).strftime("%Y-%m-%d %H:%M"),
            "hash":hash32(block["hash"]),"stateRoot":hash32(block["stateRoot"]),
            "receiptsRoot":hash32(block["receiptsRoot"]),"transactionCount":len(block["transactions"]),
            "gasUsed":used,"gasLimit":limit}

def initialize(db):
    db.execute("CREATE TABLE IF NOT EXISTS blocks (chain_id INTEGER NOT NULL, number INTEGER NOT NULL, hash TEXT NOT NULL, observation TEXT NOT NULL, PRIMARY KEY(chain_id, number))")

def store(db, chain, observation):
    with db:
        db.execute("INSERT INTO blocks VALUES (?, ?, ?, ?) ON CONFLICT(chain_id, number) DO UPDATE SET hash=excluded.hash, observation=excluded.observation", (chain,observation["number"],observation["hash"],json.dumps(observation)))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--rpc",required=True)
    parser.add_argument("--start",type=int,required=True)
    parser.add_argument("--end",type=int,required=True)
    parser.add_argument("--db",default="history.sqlite")
    parser.add_argument("--chain-id",type=int,help="Reject a mismatched RPC chain ID")
    args=parser.parse_args()
    if not 0 <= args.start <= args.end or args.end-args.start >= 1000:
        parser.error("Choose an inclusive range of at most 1000 nonnegative blocks")
    chain=quantity(rpc(args.rpc,"eth_chainId",[]))
    if args.chain_id is not None and chain != args.chain_id:
        parser.error("RPC chain ID mismatch")
    with sqlite3.connect(args.db) as db:
        initialize(db)
        for n in range(args.start,args.end+1):
            observation=normalize(rpc(args.rpc,"eth_getBlockByNumber",[hex(n),False]))
            if observation["number"] != n:
                raise RuntimeError("Block number mismatch")
            observation["chainId"]=chain
            store(db,chain,observation)
            print(json.dumps(observation),flush=True)

if __name__ == "__main__":
    main()
