# STATE

## Now
2026-12-25: PitchNet, NoteSep và SpanSynth-Edit đều xong 72/72. PitchNet và NoteSep gần bằng nhau; SpanSynth-Edit làm lại cả đoạn nên chấm bằng phổ, trong README.
Phim dùng số PitchNet: `active/content-pipeline/content/vot-mot-not`.

2026-12-26: PitchNet trên giọng hát 4,0 dB khi có cả ban và trống; 13/30 lượt kéo nốt trong bài Suno, Udio cũ đạt.

## Running jobs
- Lệnh nền chờ Colab rảnh để chạy NoteSep trên giọng hát (tối đa 20 lần thử).

## Next steps
1. NoteSep trên giọng hát: chạy lại `colab/main_voice.py` khi Colab rảnh, rồi `bench/run_remote.py _voice` và `bench/table.py _voice`.
2. Gửi `listen/nghe-thu.html` cho khoảng 10 người, gom dòng NGHE1.
3. Suno đời mới: cần gói Pro mới tải được bài. Melodyne: Minh cài bản thử 30 ngày, tệp thử ở `listen/melodyne/`.

## Decisions ledger
- 2026-12-25: Minh đồng ý làm benchmark mở và demo từ công cụ có sẵn, chưa làm phương pháp mới.

## Manual steps for Minh
- Repo chưa có trên GitHub. Nếu muốn công khai thì nói tên repo.
