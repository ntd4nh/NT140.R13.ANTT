#!/bin/sh
# Askpass cua TV4 cho KB-01: KHONG tra mat khau.
# Ghi dau nhac ra file roi ngu; script chinh se dung ssh. Khong thoat som,
# vi askpass thoat loi co the lam ssh gui mat khau rong.
printf '%s\n' "$1" > "$TV4_ASKPASS_DAU"
# Cho toi da 600 s; thoat ngay khi script chinh tao file dung (tranh sleep treo, luu y K3).
i=0
while [ ! -f "$TV4_ASKPASS_DUNG" ] && [ "$i" -lt 600 ]; do sleep 1; i=$((i+1)); done
