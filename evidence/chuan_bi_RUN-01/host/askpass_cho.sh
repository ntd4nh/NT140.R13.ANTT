#!/bin/sh
# Askpass cua TV4 cho KB-01: KHONG tra mat khau.
# Ghi dau nhac ra file roi ngu; script chinh se dung ssh. Khong thoat som,
# vi askpass thoat loi co the lam ssh gui mat khau rong.
printf '%s\n' "$1" > "$TV4_ASKPASS_DAU"
sleep 600
