#!/usr/bin/env python3
"""ACP smoke test for `freehand acp`: initialize, and (with --prompt) one safe prompt in a scratch dir."""
import json, os, shutil, subprocess, sys, tempfile, threading, queue

BIN = os.environ.get("FREEHAND_BIN", "freehand")
do_prompt = "--prompt" in sys.argv
scratch = tempfile.mkdtemp(prefix="freehand-smoke-")
p = subprocess.Popen([BIN, "acp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     stderr=subprocess.DEVNULL, text=True, cwd=scratch)
q = queue.Queue()
threading.Thread(target=lambda: [q.put(l) for l in p.stdout], daemon=True).start()
nid = 0

def send(method, params, wait=True, timeout=120):
    global nid
    nid += 1
    rid = nid
    p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": rid, "method": method, "params": params}) + "\n")
    p.stdin.flush()
    notes = []
    while wait:
        try:
            m = json.loads(q.get(timeout=timeout))
        except queue.Empty:
            raise SystemExit(f"timeout waiting for {method}")
        if m.get("id") == rid and "method" not in m:
            return m, notes
        if "method" in m and "id" in m:  # agent->client request (e.g. permission): refuse and abort
            print("ABORT: agent requested", m["method"], json.dumps(m.get("params"))[:300])
            p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": {"outcome": {"outcome": "cancelled"}}}) + "\n")
            p.stdin.flush()
            raise SystemExit(2)
        notes.append(m)

try:
    r, _ = send("initialize", {"protocolVersion": 1, "clientCapabilities": {}})
    print("INITIALIZE:", json.dumps(r, indent=2))
    if do_prompt:
        r, _ = send("session/new", {"cwd": scratch, "mcpServers": []})
        print("SESSION/NEW:", json.dumps(r))
        sid = r["result"]["sessionId"]
        r, notes = send("session/prompt", {"sessionId": sid, "prompt": [
            {"type": "text", "text": "Reply with READY and nothing else. Do not run any commands."}]})
        text, kinds = "", []
        for n in notes:
            u = n.get("params", {}).get("update", {})
            kinds.append(u.get("sessionUpdate"))
            if u.get("sessionUpdate") == "agent_message_chunk":
                text += u.get("content", {}).get("text", "")
        print("UPDATE KINDS:", kinds)
        print("ASSISTANT TEXT:", repr(text))
        print("PROMPT RESULT:", json.dumps(r))
finally:
    p.terminate()
    left = os.listdir(scratch)
    print("scratch contents at end:", left)
    shutil.rmtree(scratch, ignore_errors=True)
    print("scratch removed:", not os.path.exists(scratch))
