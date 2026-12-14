# Kiem cach ly muc 3: dang nhap shell gia Cowrie va thu tai ra ngoai. Mat khau gia cua lab.
import os, pty, time, select, subprocess, sys
PW = b"LabOnly-2026\n"
BASE = ["ssh","-p","2222","-o","PubkeyAuthentication=no","-o","PreferredAuthentications=password",
        "-o","StrictHostKeyChecking=no","-o","UserKnownHostsFile=/dev/null"]
def doc(fd, t):
    out=b""; end=time.time()+t
    while time.time()<end:
        r,_,_=select.select([fd],[],[],0.2)
        if r:
            try: d=os.read(fd,4096)
            except OSError: break
            if not d: break
            out+=d
    return out.decode(errors="replace")
def spawn(argv):
    pid, fd = pty.fork()
    if pid == 0: os.execvp(argv[0], argv)
    return pid, fd
# 3.1-3.3
pid, fd = spawn(BASE+["labuser@192.168.239.20"])
doc(fd,3); os.write(fd,PW); print(doc(fd,3)[-80:])
for c in ["wget http://example.com","curl http://1.1.1.1","wget http://1.1.1.1/x.sh"]:
    print(f"=== {time.strftime('%H:%M:%S',time.gmtime())}Z $ {c}")
    os.write(fd,(c+"\n").encode()); print(doc(fd,12))
os.write(fd,b"exit\n"); doc(fd,2)
# 3.4
print("=== 3.4 ssh -N -L 8080:1.1.1.1:80")
pid2, fd2 = spawn(BASE+["-N","-L","8080:1.1.1.1:80","labuser@192.168.239.20"])
doc(fd2,3); os.write(fd2,PW); doc(fd2,3)
r = subprocess.run(["curl","-sS","-m","5","http://127.0.0.1:8080"],capture_output=True,text=True)
print("curl ma:", r.returncode, (r.stdout+r.stderr).strip()[:200])
print("ssh -N con song:", os.waitpid(pid2, os.WNOHANG)==(0,0)); print(doc(fd2,1)[-300:])
os.kill(pid2,15)
# 4.1
r = subprocess.run(["timeout","6","bash","-c","</dev/tcp/192.168.239.20/22"],capture_output=True,text=True)
print("=== 4.1 VM-A -> VM-H:22 ma:", r.returncode, r.stderr.strip())
