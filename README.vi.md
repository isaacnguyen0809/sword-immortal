# Sword Immortal

**Liếc qua là biết agent nào đang cần bạn, không phải mở từng cái ra xem.**

Sword Immortal ("kiếm tiên") là một layout cho app [Herdr](https://herdr.dev) trên macOS.
Mỗi phiên Claude Code, Codex hay Antigravity là một thanh phi kiếm trong bầu trời tiên hiệp phía trên terminal, và một kiếm tiên điều khiển tất cả bằng ý niệm, không cần dây.
Khi đang làm việc, kiếm bay ngang và để bạn yên.
Khi cần bạn, kiếm đứng thẳng, rực sáng, hiện tên bên dưới, và có tiếng sáo gọi nếu bạn đang nhìn chỗ khác.

![Kiếm bay, kiếm gọi và kiếm về tay](docs/flight.webp)

![Sword Immortal ban đêm](preview.png)

[Read in English](README.md)

## Đọc bầu trời

| Thanh kiếm | Là phiên |
|---|---|
| đứng thẳng, rực sáng, có dấu `?` hoặc `!`, tên ở bên dưới | **đang cần bạn**: hỏi bạn, xin quyền hoặc bị kẹt |
| bay ngang cùng rồng, sen, sóng, lông vũ, dải lụa hoặc vệt sáng | đang chạy |
| nghiêng, có chấm xanh | đã xong mà bạn chưa xem |
| cắm mờ xuống núi | đang rảnh |
| nằm trong kiếm trủng, ngoài cùng bên phải | không ai đụng tới 24 giờ rồi |

- Kiếm nhỏ sau kiếm lớn là các sub-agent của nó.
- Phiên trả lời thì một đốm sáng bay về tay kiếm tiên. Phiên đóng thì cả thanh kiếm bay về.
- Mỗi space có màu riêng, và mỗi phiên đã trả lời trong ngày để lại một viên đan sáng trên mặt hồ.

| Bạn muốn | Làm thế này |
|---|---|
| tới một phiên | bấm vào thanh kiếm |
| tới phiên tiếp theo đang cần mình | bấm `⌘J` |
| đọc câu trả lời cuối mà không rời chỗ | để con trỏ lên thanh kiếm |
| mở phiên mới hoặc mở lại phiên cũ | bấm `⌘K`, gõ vài chữ tên project, Enter |
| đổi sáng/tối | bấm vào mặt trời hoặc mặt trăng |

### Thời tiết

Mây thuỷ mặc trôi tới khi máy bạn làm việc nặng. Khi máy đuối sức thì có thêm mưa và chớp.
Để con trỏ lên mây để xem chương trình nào đang ngốn máy.

![Mây ban đêm và ban ngày](docs/storm.png)

### Giao diện sáng

Trời đổi theo giờ thật: bình minh, ban ngày, hoàng hôn, ban đêm.

![Sword Immortal ban ngày](preview-light.png)

## Cài

Bạn cần máy Mac chip Apple, app Herdr đã mở ít nhất một lần, và ít nhất một trong Claude Code, Codex, Antigravity (`agy`).
Layout được làm trên Herdr 0.1.21.

```sh
git clone --depth 1 https://github.com/isaacnguyen0809/sword-immortal.git ~/sword-immortal
~/sword-immortal/install-sword-immortal.sh
```

Sau đó bấm `⇧⌘L` trong Herdr tới khi hiện Sword Immortal.
Layout cũ của bạn vẫn còn nguyên, bấm `⇧⌘L` là quay lại.
Nếu tiêu đề hiện font thường, hãy đổi layout qua lại một lần: Herdr chỉ nạp font mới khi giao diện thay đổi.

Cập nhật:

```sh
cd ~/sword-immortal && git pull && ./install-sword-immortal.sh
```

Script giữ theme và phím tắt bạn đã chọn, nhưng thay toàn bộ file của mod này.

## Phím tắt

| Phím | Việc |
|---|---|
| `⌘K` | Mở phiên mới hoặc phiên cũ. `Tab` để chọn agent khác |
| `⌘J` | Phiên tiếp theo đang cần bạn |
| `⌘E` | Các phiên gần đây |
| `⇧⌘N` | Workspace mới từ một thư mục |
| `⌥⌘B` | Hiện hoặc ẩn file |
| `⌥⇧⌘[` `⌥⇧⌘]` | Đưa space lên hoặc xuống |

Các phím này chỉ có tác dụng trong layout này.

## Tuỳ chọn

Trong Herdr, mở Settings > Look.

| Tuỳ chọn | Mặc định | Việc |
|---|---|---|
| Sky | Bật | Bức tranh phía trên cửa sổ |
| Wind | Bật | Cho kiếm, sương và đốm sáng chuyển động |
| Real hours | Bật | Ánh sáng của trời theo giờ thật |
| Light by day, dark by night | Tắt | Đổi theme lúc mặt trời mọc và lặn |
| Storms | Bật | Có mây khi máy nóng hoặc thiếu RAM |
| Flutes | Bật | Tiếng sáo khi có phiên cần bạn |
| Group threads by | Space | Xếp theo space, hoặc theo phiên nào cần bạn trước |
| Quick look | Bật | Hiện câu trả lời cuối khi để con trỏ lên kiếm |
| Skip permission prompts | Tắt | Xem bên dưới |
| Pane gaps | 4 | Khoảng cách giữa các pane |

**Skip permission prompts** bỏ đi một lớp an toàn.
Khi bật, phiên mới sẽ chạy mà không hỏi quyền nếu phần lớn phiên đang chạy của cùng agent đó cũng vậy, và Codex còn chạy ngoài sandbox.

Máy yếu thì nên tắt Wind.
Với 20 phiên, bật Wind và cửa sổ nằm sau app khác, Herdr dùng 22 đến 24% một nhân trên M1 Pro.
Chưa đo lúc cửa sổ nằm trước.

## Mod này đụng vào những gì

Mod của Herdr không có sandbox mà chạy với quyền của bạn, nên bạn nên biết mod này làm gì.

- **Đọc** trong `~/.claude`, `~/.codex` và `~/.gemini/antigravity-cli`: các phiên đang chạy, đoạn cuối transcript, số quota lưu ở đó, và lịch sử prompt để gợi ý thư mục trong `⌘K`. Mod cũng liệt kê các thư mục nằm cạnh project của bạn, và hỏi macOS xem Codex và Antigravity đang mở file nào.
- **Chạy** `python3`, `git status`, `ps`, `netstat`, và agent của bạn khi bạn mở phiên.
- **Ghi** trạng thái của mod trong Herdr, và cài đặt sáng/tối của Herdr khi bạn bấm mặt trời hoặc mặt trăng, hoặc lúc mặt trời mọc và lặn nếu bạn bật tuỳ chọn đó.
- **Mạng:** không dùng.

Script cài thêm một mục vào `keys.json` của Herdr và giữ file cũ thành `keys.json.before-sword-immortal`.

## Giới hạn

- Chỉ phiên Claude Code, Codex và Antigravity trên máy này mới hiện câu trả lời, sub-agent và kích thước context. Agent khác mà Herdr nhận ra vẫn có kiếm và trạng thái, nhưng không có nội dung.
- Nội dung lấy từ file riêng của các agent, nên khi agent cập nhật thì nội dung có thể mất. Kiếm vẫn còn.
- Mặt trời và mặt trăng mọc, lặn theo giờ Hà Nội.
- Vòng quota chỉ hiện khi agent đang mở có lưu số: Codex có, Claude Code chỉ có nếu cài mod `usage`, Antigravity thì không.

## Gỡ

Bấm `⇧⌘L` để sang layout khác, rồi chạy:

```sh
cd ~/.config/herdr-app &&
  rm -r mods/sword-immortal \
    layouts/sword-immortal.json layouts/sword-immortal.png \
    themes/sword-immortal-light.json themes/sword-immortal-dark.json
```

Mục `layout:sword-immortal` trong `keys.json` không có tác dụng gì khi layout đã gỡ, nên để lại cũng được.

## Chỉnh sửa

`mods/sword-immortal` được sinh ra tự động, nên hãy sửa script chứ đừng sửa thẳng vào mod.

| Đường dẫn | Chứa |
|---|---|
| `concepts/sword-immortal/art` | tranh gốc |
| `concepts/sword-immortal/mod_art.py`, `kiem_art.py`, `sang.py`, `may.py` | trời, kiếm, giao diện sáng và mây |
| `concepts/sword-immortal/tao.py`, `kiem_mod.py` | code, layout, theme, phím tắt và script cài, dựng từ `mods/kite-herder` |
| `mods/sword-immortal` | kết quả, là thứ script cài sẽ chép đi |

Để dựng lại, bạn cần Google Chrome và một Python có `numpy`, `pillow`, `scipy`:

```sh
python3 -m venv .venv && .venv/bin/pip install numpy pillow scipy
concepts/sword-immortal/build.sh "$PWD/.venv/bin/python"
```

Rồi kiểm tra, dòng đầu cần [Bun](https://bun.sh):

```sh
cd mods/sword-immortal
bun test
python3 test_peek.py && python3 test_readers.py && python3 test_vitals.py
```

## Ghi công

Sword Immortal dựng từ [Kite Herder](https://github.com/namht1st/kite-herder) của [namht1st](https://github.com/namht1st), và giữ nguyên lịch sử commit.
Phần đọc agent, thanh bên, hộp mở phiên, đồng hồ đo, thời tiết và tiếng sáo là của Kite Herder.
Kiếm, bầu trời, mây, theme và dòng tiêu đề là phần làm mới.
Kite Herder vẫn nằm trong repo này, chỉ đổi font tiêu đề; [RECIPE.md](RECIPE.md) của nó mô tả cách layout hoạt động.

Tranh gốc được tạo bằng công cụ AI sinh ảnh.

## Giấy phép

[MIT](LICENSE).
Font, icon và file layout của Herdr giữ giấy phép riêng, ghi trong [NOTICE](NOTICE).
