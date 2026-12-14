<!-- ĐƠN VỊ ĐẾM: phiên | NGUỒN DỮ LIỆU: run_id=RUN-01; data_origin=lab | SCRIPT: experiments/scripts/phan_loai_hanh_vi.py -->

# Đánh giá bộ phân loại hành vi bằng nhãn kịch bản – RUN-01

Phiên gán đúng toàn bộ tập nhãn: **13/13**.

| session_id | Kịch bản | Nhãn kỳ vọng (H.6) | Nhãn gán | Thuộc tính | Kết quả |
| --- | --- | --- | --- | --- | --- |
| d5b6941583f6 | KB-01 | B1 | B1 | – | đúng |
| f6f1b75f4921 | KB-02 | B2 | B2 | lap_lai_trong_phien=3;kieu=doan_mat_khau | đúng |
| 65720ef3f652 | KB-02 | B2 | B2 | kieu=doan_mat_khau | đúng |
| c8bbd14b9393 | KB-06 | B2 | B2 | kieu=rai_mat_khau | đúng |
| 43ab74c1990e | KB-06 | B2 | B2 | kieu=rai_mat_khau | đúng |
| f62aaddaf62e | KB-06 | B2 | B2 | kieu=rai_mat_khau | đúng |
| b1bbdd2a53b2 | KB-06 | B2 | B2 | kieu=rai_mat_khau | đúng |
| c67d5a3559b9 | KB-07 | B3 | B3 | tu_dong=exec_khong_pty | đúng |
| 721079319abc | KB-03 | B3 | B3 | – | đúng |
| 4c021631d776 | KB-08 | B5 | B5 | – | đúng |
| 4a3d311f2a6f | KB-09 | B2+B3 | B2+B3 | – | đúng |
| e6939c612454 | KB-05 | B2+B3 | B2+B3 | – | đúng |
| 217327995358 | KB-01 | B1 | B1 | – | đúng |

## Theo từng nhóm hành vi

| Nhóm | Gán đúng (TP) | Gán thừa (FP) | Bỏ sót (FN) |
| --- | --- | --- | --- |
| B1 | 2 | 0 | 0 |
| B2 | 8 | 0 | 0 |
| B3 | 4 | 0 | 0 |
| B4 | 0 | 0 | 0 |
| B5 | 1 | 0 | 0 |

Giới hạn: quy tắc viết khi đã biết kịch bản, nên kết quả này chỉ là kiểm trên tình huống đã biết. Đánh giá khách quan hơn cần một lượt hỗn hợp mà người viết quy tắc không biết trước (H.6, việc của TV3).
