# Sword Immortal

Layout cho app [Herdr](https://herdr.dev) trên macOS, giúp bạn liếc qua là biết agent nào đang cần mình.
Mỗi phiên Claude Code, Codex hay Antigravity là một thanh phi kiếm, do một kiếm tiên đứng trên đỉnh núi điều khiển bằng ý niệm, không có dây.

![Sword Immortal, bản tối](preview.png)
![Sword Immortal, bản sáng](preview-light.png)

[English](README.md)

## Thanh kiếm nói gì

| Thanh kiếm | Phiên |
| --- | --- |
| đứng thẳng, rực sáng, có tên bên dưới và dấu `?` hoặc `!` | đang cần bạn |
| bay ngang, kéo theo rồng, sen, sóng, lông vũ, dải lụa hoặc vệt sáng | đang chạy |
| nghiêng, có chấm xanh | đã xong, bạn chưa xem |
| cắm mờ xuống núi | đang rảnh |
| nằm trong kiếm trủng ở ngọn núi xa | bỏ đó quá 24 giờ |

- Phiên trả lời thì một đốm sáng bay về tay kiếm tiên. Phiên đóng thì cả thanh kiếm bay về.
- Kiếm nhỏ quanh kiếm lớn là các sub-agent.
- Trời đổi theo giờ thật: bình minh, ngày, hoàng hôn, đêm. Bấm vào mặt trời hoặc mặt trăng để đổi sáng/tối.

## Cài

```sh
git clone https://github.com/isaacnguyen0809/sword-immortal.git
cd sword-immortal
bash install-sword-immortal.sh
```

Sau đó bấm `cmd-shift-L` trong Herdr cho tới khi hiện Sword Immortal. Script chỉ thêm file và một mục trong `keys.json`, không đổi layout khác hay phím tắt riêng của bạn.
Herdr nạp font mới lúc khởi động hoặc khi đổi giao diện, nên nếu tiêu đề hiện sai font thì đổi layout qua lại một lần.

Mod chạy không có sandbox, với quyền của bạn. Mod này đọc file phiên của các agent trên máy để biết từng phiên đang làm gì, và không gửi gì ra mạng.

Gỡ: chuyển sang layout khác, rồi xoá `mods/sword-immortal`, `layouts/sword-immortal.*`, `themes/sword-immortal-*.json` và mục `layout:sword-immortal` của `keys.json` trong `~/.config/herdr-app`.

## Dựng lại

`mods/sword-immortal` được sinh ra từ `mods/kite-herder` và tranh gốc trong `concepts/sword-immortal/art`:

```sh
concepts/sword-immortal/build.sh đường/dẫn/python   # cần numpy, pillow, scipy và Google Chrome
```

Hãy sửa script trong `concepts/sword-immortal`, đừng sửa thẳng vào mod.

## Ghi công

Dựng từ [Kite Herder](https://github.com/namht1st/kite-herder) của namht1st, giấy phép MIT, giữ nguyên lịch sử commit. Phần nhận biết trạng thái, thanh bên, đồng hồ đo, hộp mở phiên và phần đọc phiên là của Kite Herder.
Tranh gốc được tạo bằng công cụ sinh ảnh. Font, icon và các phần khác ghi trong [NOTICE](NOTICE).
