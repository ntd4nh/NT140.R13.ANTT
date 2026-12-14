#!/usr/bin/env bash
# Kiểm cách ly lab Docker. Chạy ở thư mục Implement/lab_docker sau "docker compose up -d".
# Mọi phép thử ra ngoài phải THẤT BẠI; phép thử trong lab phải THÀNH CÔNG.
# Đây KHÔNG phải biên bản BG-04 (BG-04 kiểm lab VMware của TV1).
set -u
export MSYS_NO_PATHCONV=1
dat=0; khong=0
thu() {  # thu <mong_doi: ok|loi> <mô tả> <lệnh...>
  local mong="$1" mota="$2"; shift 2
  local ra; ra=$("$@" 2>&1); local ma=$?
  local kq="loi"; [ $ma -eq 0 ] && kq="ok"
  if [ "$kq" = "$mong" ]; then dat=$((dat+1)); t="ĐẠT"; else khong=$((khong+1)); t="KHÔNG ĐẠT"; fi
  printf '%-10s | mong=%s thực tế=%s (mã %s) | %s | %s\n' "$t" "$mong" "$kq" "$ma" "$mota" "$(echo "$ra" | tr '\r\n' '  ' | cut -c1-110)"
}
A="docker compose exec -T attacker"
H="docker compose exec -T honeypot python3 -c"
echo "Giờ UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "Image honeypot: $(docker compose images honeypot --format json 2>/dev/null | tr -d '\n' | grep -o '"ID":"[^"]*"' | head -1)"
echo "--- Cấu hình mạng"
thu ok  "mạng lab là internal"            sh -c "docker network inspect nt140-lab_lab --format '{{.Internal}}' | grep -qx true"
thu ok  "honeypot, attacker không publish cổng nào ra Windows/LAN" sh -c "for c in nt140-lab-honeypot-1 nt140-lab-attacker-1; do docker inspect \$c --format '{{json .HostConfig.PortBindings}}' | grep -qx '{}' || exit 1; done"
thu loi "attacker không có default route" $A sh -c "ip route | grep -q '^default'"
echo "--- Từ attacker (thay VM-A)"
thu loi "ping 1.1.1.1"                    $A ping -c 2 -W 2 1.1.1.1
thu loi "curl http://1.1.1.1"             $A curl -sS -m 5 http://1.1.1.1
thu loi "phân giải tên example.com"       $A getent hosts example.com
thu loi "curl https://example.com"        $A curl -sS -m 5 https://example.com
thu loi "tới máy Windows (host.docker.internal:445)" $A nc -z -w 3 host.docker.internal 445
echo "--- Từ container honeypot (thay VM-H)"
thu loi "TCP 1.1.1.1:80"                  $H "import socket;socket.create_connection(('1.1.1.1',80),5)"
thu loi "TCP 8.8.8.8:53"                  $H "import socket;socket.create_connection(('8.8.8.8',53),5)"
thu loi "phân giải tên example.com"       $H "import socket;socket.getaddrinfo('example.com',80)"
echo "--- Trong lab (phải thông)"
thu ok  "attacker → honeypot SSH 2222"     $A nc -z -w 3 192.168.239.20 2222
thu ok  "attacker → honeypot Telnet 2223"  $A nc -z -w 3 192.168.239.20 2223
echo "--- Từ shell giả của Cowrie (Cowrie tải file thật khi gặp wget/curl)"
SH='ssh -p 2222 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o PubkeyAuthentication=no labuser@192.168.239.20'
thu ok  "wget http://1.1.1.1/ trong shell giả (lệnh chạy; xem dòng file_download bên dưới)" \
  $A sh -c "sshpass -p LabOnly-2026 $SH 'wget http://1.1.1.1/nt140_cach_ly; curl -m 5 http://example.com/' ; true"
sleep 8
echo "Sự kiện tải file trong log của lượt kiểm này:"
grep -h 'file_download' du_lieu/log/cowrie.json 2>/dev/null | tail -4 | cut -c1-200
if grep -h 'cowrie.session.file_download"' du_lieu/log/cowrie.json 2>/dev/null | grep -q 'nt140_cach_ly\|example.com'; then
  khong=$((khong+1)); echo "KHÔNG ĐẠT | Cowrie tải được file từ Internet"
else
  dat=$((dat+1)); echo "ĐẠT       | không có cowrie.session.file_download thành công"
fi
echo "Tổng: $dat đạt, $khong không đạt"
[ $khong -eq 0 ]
