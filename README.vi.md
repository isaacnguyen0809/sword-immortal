# Kite Herder

**Biết ngay agent nào đang cần bạn, không phải mở từng tab ra xem.**

Bạn mở ba phiên Claude Code và hai phiên Codex, rồi quay lại việc của mình.
Bốn phiên đang chạy.
Phiên thứ năm đã hỏi bạn từ hai mươi phút trước, trong một tab bạn không nhìn tới, và nó vẫn đang chờ.

Kite Herder là một giao diện cho ứng dụng [Herdr](https://herdr.dev) trên macOS, giúp bạn khó bỏ sót chuyện đó.
Mỗi phiên là một con diều, trên bức tranh phía trên các terminal.
Đang làm thì diều bay cao và để bạn yên.
Khi cần hỏi hoặc bị kẹt, nó hạ xuống thấp, to hẳn ra, và có tiếng sáo trúc gọi nếu bạn đang nhìn chỗ khác.
Nó đọc được Claude Code, Codex và Antigravity, và khi bạn dùng lẫn, mỗi phiên có một icon nhỏ cho biết là của agent nào.

![Kite Herder lúc chiều tà](preview.png)

| Bạn muốn biết | Bạn có |
|---|---|
| **Phiên nào cần tôi?** | Những con diều to, bay thấp, có dấu `?` hoặc `!`. Bấm `⌘J` để tới phiên tiếp theo. |
| **Nó nói gì?** | Rê chuột lên diều để đọc câu trả lời gần nhất, không phải rời chỗ đang làm. |
| **Các phiên còn lại cứ để đó được không?** | Được, khi diều còn bay cao. Diều con phía sau là sub-agent của phiên đó. |
| **Tôi đang làm dở ở đâu?** | `⌘E` rồi Enter. |
| **Mở thêm phiên nữa được không?** | `⌘K`, gõ vài chữ tên dự án, Enter. Bấm Tab để đổi agent. Trời nổi mây giông là máy đã tới giới hạn, rê chuột lên mây để xem chương trình nào đang chiếm máy. |
| **Hôm nay xong những gì?** | Mỗi phiên đã trả lời bạn là một chiếc đèn trên ao sen. |

Chấm xanh là phiên vừa xong mà bạn chưa xem.
Diều nhỏ, nhạt màu là phiên đang nghỉ, còn đàn cò là các phiên không ai đụng tới hơn 24 giờ.
Bấm vào diều để tới phiên đó, bấm vào mặt trời hoặc mặt trăng để đổi nền sáng, tối.

![Cũng cửa sổ đó vào buổi sáng](preview-light.png)

## Cài

Cần máy Mac dùng chip Apple, ứng dụng Herdr đã mở ít nhất một lần, và ít nhất một trong ba: Claude Code, Codex, Antigravity (`agy`).
Giao diện này làm trên macOS 27 với Herdr 0.1.21, Claude Code 2.1, Codex 0.177 và agy 1.6.

Nhờ agent của bạn cài:

```text
Read ~/.config/herdr-app/AGENTS.md, then add this layout: github.com/namht1st/kite-herder
```

Hoặc chạy lệnh cài:

```sh
git clone https://github.com/namht1st/kite-herder.git ~/kite-herder
~/kite-herder/install.sh
```

Sau đó bấm `⇧⌘L` trong Herdr cho tới khi hiện Kite Herder.
Giao diện cũ vẫn còn nguyên, bấm `⇧⌘L` để quay lại.

Để cập nhật, chạy `cd ~/kite-herder && git pull && ./install.sh`.
Lệnh cài giữ nguyên theme và phím tắt bạn đã chọn.
Nó thay các tệp của mod này, nên muốn sửa thì sửa trong thư mục vừa clone rồi chạy lại.

[Read this in English](README.md)

## Phím tắt

| Phím | Việc |
|---|---|
| `⌘K` | Mở phiên mới hoặc nối lại phiên cũ |
| `Tab` trong `⌘K` | Đổi agent cho phiên mới, agent dùng gần đây đứng trước |
| `⇧⌘N` | Tạo workspace từ một thư mục |
| `⌘E` | Các phiên gần đây |
| `⌘J` | Tới phiên tiếp theo đang cần bạn |
| `⌥⌘B` | Hiện hoặc ẩn cột Files |
| `⌥⇧⌘[` `⌥⇧⌘]` | Dời workspace lên, xuống |

Các phím này chỉ có tác dụng trong giao diện này.

## Tuỳ chọn

Vào Settings > Look để tắt riêng từng thứ: tranh, gió, giờ thật, giông, tiếng sáo.
Bật "Light by day, dark by night" ở đó thì giao diện tự sáng lúc mặt trời mọc và tự tối lúc mặt trời lặn.
Nếu bạn tự đổi ở giữa chừng, lựa chọn đó giữ tới lần mọc hoặc lặn kế tiếp.

Khi có gió và một phiên đang chạy, Herdr dùng khoảng 38% một nhân CPU lúc ở phía trước, và 2 đến 3% khi nằm sau ứng dụng khác.
Máy yếu thì nên tắt gió.

Phiên mới luôn hỏi quyền như agent đó vẫn hỏi.
Nếu bật "Skip permission prompts", phiên mới sẽ bỏ qua bước hỏi khi hầu hết phiên đang mở của cùng agent cũng vậy.
Khi đó Claude Code và Antigravity chạy với `--dangerously-skip-permissions`.
Codex chạy với `--dangerously-bypass-approvals-and-sandbox`, tức là mất luôn lớp sandbox.

## Giao diện này đụng tới gì

- **Đọc** trong `~/.claude`, `~/.codex` và `~/.gemini/antigravity-cli`: các phiên đang chạy, phần cuối cuộc trò chuyện, số quota lưu ở đó, và lịch sử prompt để gợi ý thư mục trong `⌘K`. Nó cũng liệt kê các thư mục nằm cạnh dự án của bạn, và hỏi macOS xem Codex và Antigravity đang mở tệp nào.
- **Chạy** `python3`, `git status`, `ps`, `netstat`, và agent của bạn khi bạn mở phiên.
- **Ghi** trạng thái riêng của nó trong Herdr, và nền sáng, tối: khi bạn bấm vào mặt trời hoặc mặt trăng, và lúc mặt trời mọc, lặn nếu bạn đã bật mục đó.
- **Mạng:** không dùng.

Lệnh cài thêm một mục vào `keys.json` của Herdr và giữ bản cũ ở `keys.json.before-kite-herder`.
Từ lúc đó Herdr coi tệp này là của bạn và không tự thêm phím tắt mặc định mới vào nữa.

## Giới hạn

- Chỉ phiên Claude Code, Codex và Antigravity trên máy này mới có câu trả lời, sub-agent và độ dài context để hiện. Agent khác mà Herdr nhận ra thì có diều và trạng thái, không có chữ.
- Phần chữ lấy từ các tệp mà agent tự lưu. Nếu một bản cập nhật đổi các tệp đó, chữ của agent ấy có thể mất cho tới khi Kite Herder theo kịp. Diều vẫn còn.
- Nếu bạn tự gõ `codex` trong terminal, chữ chỉ hiện khi tên và thư mục khớp đúng một phiên. Codex mở bằng `⌘K` thì không vướng chuyện này.
- Mặt trời và mặt trăng đi theo đồng hồ của máy, nhưng mọc và lặn như ở Hà Nội.
- Vòng quota là của agent có phiên đang ở phía trước. Codex tự lưu số của nó, Claude Code thì cần một mod tên `usage`, còn Antigravity không lưu. Khi agent phía trước không có số, vòng của agent khác vẫn hiện, kèm icon của agent đó. Không có số nào thì phần này tự ẩn.

## Gỡ

Bấm `⇧⌘L` để chuyển sang giao diện khác, rồi chạy:

```sh
cd ~/.config/herdr-app &&
  rm -r mods/kite-herder \
    layouts/kite-herder.json layouts/kite-herder.png \
    themes/kite-herder-light.json themes/kite-herder-dark.json
```

Mục `layout:kite-herder` trong `keys.json` không còn tác dụng khi thiếu giao diện, nên có thể để nguyên.

## Bức tranh

Trong tranh dân gian Việt Nam có cảnh em bé chăn trâu ngồi trên lưng trâu thả diều.
Diều miền Bắc gắn sáo trúc, gặp gió thì kêu.
Người thả diều không cần nhìn cũng biết diều ra sao, vì cảm được qua sợi dây.

Nền sáng vẽ như tranh lụa, nền tối như sơn mài rắc vàng.

## Sửa

Code trong `mods/kite-herder/tools` vẽ mọi bức tranh và tạo tiếng sáo.
[RECIPE.md](RECIPE.md) tả toàn bộ giao diện, để một agent khác dựng lại hoặc sửa tiếp.
Muốn đọc thêm một agent nữa thì thêm một tệp vào `mods/kite-herder/readers`; `__init__.py` ở đó ghi tệp ấy phải trả lời những gì.
Trước khi gửi pull request, chạy `bun test`, `python3 test_peek.py`, `python3 test_readers.py` và `python3 test_vitals.py` trong `mods/kite-herder`.

## Giấy phép

[MIT](LICENSE).
Font, icon và tệp layout gốc của Herdr giữ giấy phép riêng, ghi trong [NOTICE](NOTICE).
