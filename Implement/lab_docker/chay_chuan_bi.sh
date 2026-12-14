#!/usr/bin/env bash
# Chạy phiên chuẩn bị (không phải RUN) các kịch bản nguồn VM-A trong lab Docker.
# Cách dùng (ở thư mục Implement/lab_docker, sau "docker compose up -d"):
#   ./chay_chuan_bi.sh CHUAN-BI-DOCKER-01 [KB-01 KB-02 ...]
# Không có danh sách KB thì chạy đủ theo thứ tự docs/03 mục 0.4 (phần nguồn VM-A),
# nghỉ 12 s giữa hai kịch bản, rồi chạy đối chứng KB-03-THAT.
set -eu
export MSYS_NO_PATHCONV=1          # Git Bash: không đổi /home/... thành đường dẫn Windows
RUN="${1:?Cần mã lượt, ví dụ CHUAN-BI-DOCKER-01}"; shift || true
case "$RUN" in CHUAN-BI*) ;; *) echo "Lab Docker chỉ dùng mã CHUAN-BI…, không dùng RUN-xx" >&2; exit 2;; esac
KBS="${*:-KB-01 KB-02 KB-03 KB-06 KB-07 KB-08 KB-09 KB-03-THAT}"
OUT="/home/labadmin/tv4/out/$RUN"
SC="/home/labadmin/tv4/scripts"
for kb in $KBS; do
  echo "===== $kb ($(date -u +%H:%M:%SZ))"
  if [ "$kb" = "KB-09" ]; then
    docker compose exec -T attacker python3 "$SC/kb_host.py" --run "$RUN" --kb KB-09 --out "$OUT"
  else
    docker compose exec -T attacker python3 "$SC/kb_vma.py" --run "$RUN" --kb "$kb" --out "$OUT"
  fi
  sleep 12
done
echo "Xong. Nhật ký và transcript: du_lieu/attacker/$RUN/ ; log Cowrie: du_lieu/log/cowrie.json"
