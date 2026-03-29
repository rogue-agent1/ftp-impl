#!/usr/bin/env python3
"""FTP protocol — command/data channels, directory listing, transfer modes."""
import sys, os

class FTPFileSystem:
    def __init__(self):
        self.files = {"/": {"type":"dir","children":{"home":{"type":"dir","children":{
            "user":{"type":"dir","children":{"file.txt":{"type":"file","size":1024,"data":"Hello world"}}}}}}}}
    def resolve(self, path):
        parts = [p for p in path.split("/") if p]; node = self.files["/"]
        for p in parts:
            if node["type"] != "dir" or p not in node.get("children",{}): return None
            node = node["children"][p]
        return node
    def list_dir(self, path):
        node = self.resolve(path.lstrip("/")) if path != "/" else self.files["/"]
        if not node or node["type"] != "dir": return None
        entries = []
        for name, info in node.get("children",{}).items():
            if info["type"] == "dir": entries.append(f"drwxr-xr-x  1 user group    0 Jan 01 00:00 {name}")
            else: entries.append(f"-rw-r--r--  1 user group {info.get('size',0):>4} Jan 01 00:00 {name}")
        return entries

class FTPSession:
    def __init__(self, fs):
        self.fs = fs; self.cwd = "/"; self.authenticated = False
        self.user = None; self.transfer_type = "A"
    def handle(self, command):
        parts = command.strip().split(None, 1); cmd = parts[0].upper()
        arg = parts[1] if len(parts) > 1 else ""
        if cmd == "USER": self.user = arg; return "331 Password required"
        if cmd == "PASS": self.authenticated = True; return f"230 Welcome {self.user}"
        if cmd == "PWD": return f'257 "{self.cwd}"'
        if cmd == "CWD":
            path = arg if arg.startswith("/") else self.cwd.rstrip("/")+"/"+arg
            if self.fs.resolve(path.lstrip("/") or "/"): self.cwd = path; return "250 OK"
            return "550 Directory not found"
        if cmd == "LIST":
            entries = self.fs.list_dir(self.cwd)
            if entries: return "150 Opening\n" + "\n".join(entries) + "\n226 Complete"
            return "550 Failed"
        if cmd == "TYPE": self.transfer_type = arg; return f"200 Type set to {arg}"
        if cmd == "QUIT": return "221 Goodbye"
        return "502 Not implemented"

def main():
    fs = FTPFileSystem(); session = FTPSession(fs)
    commands = ["USER anonymous", "PASS email@example.com", "PWD", "CWD /home/user", "LIST", "TYPE I", "QUIT"]
    for cmd in commands:
        resp = session.handle(cmd)
        print(f"  > {cmd}"); 
        for line in resp.split("\n"): print(f"    {line}")

if __name__ == "__main__": main()
