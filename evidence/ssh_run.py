#!/usr/bin/env python3
"""Tiny SSH runner for the DC-2 box. Usage: ssh_run.py user pass 'cmd1' 'cmd2' ..."""
import sys, paramiko

host, port = "10.0.2.8", 7744
user, pw = sys.argv[1], sys.argv[2]
cmds = sys.argv[3:]

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(host, port=port, username=user, password=pw, timeout=15,
          allow_agent=False, look_for_keys=False)
print(f"### connected {user}@{host}:{port}")
for cmd in cmds:
    print(f"\n$ {cmd}")
    stdin, stdout, stderr = c.exec_command(cmd, timeout=30)
    out = stdout.read().decode(errors="replace")
    err = stderr.read().decode(errors="replace")
    print(out, end="")
    if err.strip():
        print("[stderr] " + err, end="")
c.close()
