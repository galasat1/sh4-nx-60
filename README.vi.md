# sh4-nx-60

Phần tối ưu **Silent Hill 4: The Room** cho Nintendo Switch đời đầu, dùng với bản port [cutarev/sh4-nx](https://github.com/cutarev/sh4-nx).

Người tối ưu: **Ninh Trần** · [English](README.md)

> Đây là mã nguồn để tham khảo, chưa phải bản cài sẵn. Chưa thử dựng lại từ kho này.

## Đã tối ưu và cải thiện

| Phần | Trước | Sau |
|---|---|---|
| CPU mỗi khung | 25,1 ms | **18,8 ms** |
| Bệnh viện, fps thật | 25,9–26,2 | **~30** |
| fps hiển thị (LSFG x2) | ~26–30 | **~60** |
| Khung khựng dài nhất lúc đổi phòng | 540–645 ms | **100–153 ms** |

- Rung bị tắt vì một cờ ghi sai (0x200 thay vì 0x100), nên game gửi lực rung mà máy luôn nhận 0. Đã sửa và cầm máy xác nhận.
- Bớt khựng khi đổi phòng: đọc file theo khối lớn thay vì từng 1 KB, bỏ việc chép thừa ảnh GPU về RAM.
- Làm nét hình bằng MAKO.

Không ép xung. Số đo trên một máy Switch V1, ở các cảnh đã ghi; chưa chơi trọn game. fps hiển thị có tính khung do LSFG sinh ra, độ trễ bấm nút vẫn theo fps thật.

## Kho này có gì và không có gì

- Chỉ có script và mã do dự án này viết.
- **Không có mã của bản port gốc.** Kho [cutarev/sh4-nx](https://github.com/cutarev/sh4-nx) không kèm giấy phép, nên bạn lấy mã trực tiếp từ đó. Script của mình chỉ trích vài dòng ngắn để tìm đúng chỗ cần sửa.
- Vài bước tối ưu CPU được tính trong bảng nhưng chưa để ở đây, vì script còn trích nhiều dòng của bản gốc.
- Không có file game, NRO hay `Lossless.dll`.

Cần thêm [lsfg-nx-x3](https://github.com/galasat1/lsfg-nx-x3) và [hd-rumble-nx](https://github.com/galasat1/hd-rumble-nx). Đường dẫn trong script phải sửa tay.

## Ghi công

- Bản port gốc: [cutarev/sh4-nx](https://github.com/cutarev/sh4-nx). Đưa game lên Switch là công của tác giả bản đó.
- LSFG là công nghệ của Lossless Scaling (THS); nguồn mã xem ở lsfg-nx-x3.

## Giấy phép

Copyright (C) 2026 Ninh Trần, cho phần mã do dự án này viết: GPL-3.0-or-later. Giấy phép này không áp dụng cho mã của bản port gốc.

## Bản quyền và miễn trừ trách nhiệm

- Phần mã do dự án này viết thuộc bản quyền của Ninh Trần. **Ai dùng lại phần mã này đều phải ghi danh "Ninh Trần" kèm link https://github.com/galasat1/sh4-nx-60**, giữ tệp [NOTICE](NOTICE) và tuân theo GPL-3.0 (điều khoản bổ sung theo mục 7b).
- Tên game, hình ảnh, âm thanh, nội dung và nhãn hiệu thuộc về chủ sở hữu tương ứng. Dự án không liên kết và không được bảo trợ bởi các hãng game, Nintendo hay Lossless Scaling.
- Kho này không cung cấp game và không ủng hộ vi phạm bản quyền. Chỉ dùng với bản game bạn sở hữu hợp pháp, và tự kiểm tra luật nơi bạn sống.
- Mã được cung cấp nguyên trạng, **không có bất kỳ bảo hành nào**. Chạy homebrew hoặc ép xung có thể gây treo máy, mất dữ liệu, hỏng máy hoặc bị khoá tài khoản. Bạn tự chịu rủi ro; trong phạm vi luật cho phép, tác giả không chịu trách nhiệm về thiệt hại phát sinh.
- Nếu bạn là chủ bản quyền và thấy nội dung cần gỡ, hãy mở Issue để được xem xét.
