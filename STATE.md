# STATE

## Now
2026-12-25: PitchNet xong 72/72. NoteSep và SpanSynth-Edit đang chạy trên Colab (T4), tệp về `colab/out`.
Phim dùng số PitchNet: `active/content-pipeline/content/vot-mot-not`.

## Running jobs
- Colab job `note-edit-screen`, bản ghi ở `colab/runs`.

## Next steps
1. `RAMGATE_OK=1 .venv/bin/python bench/run_remote.py`, rồi `bench/table.py > results/table.txt`, sửa bảng trong README.
2. Thêm giọng hát và bài từ Suno, Udio (cần Minh tạo vài bài).
3. Cho 10 người nghe chấm trước và sau.
4. Chỉ nghĩ phương pháp mới khi thấy lỗi lặp lại: ứng viên hiện tại là nốt có bạn quãng tám và bản phối có trống.

## Decisions ledger
- 2026-12-25: Minh đồng ý làm benchmark mở và demo từ công cụ có sẵn, chưa làm phương pháp mới.

## Manual steps for Minh
- Repo chưa có trên GitHub. Nếu muốn công khai thì nói tên repo.
