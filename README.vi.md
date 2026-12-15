# Skill for PPTX — hướng dẫn thiết kế và đồ nghề PowerPoint cho AI agent

[English](README.md) · **Tiếng Việt**

Skill cho AI coding agent (Claude Code, OpenCode, Codex, Cursor, …) làm việc PowerPoint thật: đưa bộ slide
có sẵn vào theme, dựng lại bố cục một slide, viết chuyển động theo lời nói, và **kiểm kết quả trong chính
PowerPoint**. Skill là lời hướng dẫn; `scripts/pptx_tools.py` là đồ nghề.

Repo khởi đầu là lab nghiên cứu thiết kế đa lĩnh vực (PowerPoint, Word, Excel, vector); nhánh PowerPoint
là nhánh trưởng thành. Các skill PPTX cũ (Motion Director, Morph Studio, Slide Forge, Deck Director) đã gỡ
ngày 2026-11-12; mã của chúng vẫn nằm trong `scripts/` làm đồ nghề và trong lịch sử git.

## Dự án muốn đi đến đâu?

Khi một con số thay đổi, AI có nhận ra kết luận nào vừa sai, sửa đúng hình ảnh đang dẫn người
xem đến kết luận ấy và giữ được phần người thuyết trình đã sửa tối qua? Chúng ta muốn làm
PowerPoint đủ tốt để cách AI kiểm chứng, ra quyết định và tự sửa trở thành bài học cho nhiều
lĩnh vực.

- [Định hướng và đề bài đầu tiên cho bot phát triển](docs/PPTX_VISION.md) đặt ra đích đến.
- [Cách tự nghiên cứu](docs/PPTX_RESEARCH.md) đi từ nguồn gốc đến thử nghiệm trong PowerPoint.
- [Sổ đóng góp](research/ideas/README.md) giữ công của từng người và AI, cả khi ý tưởng bị bác.

## Bắt đầu nhanh

```powershell
git clone https://github.com/togcoder/skill-for-pptx.git
cd skill-for-pptx
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python scripts/pptx_tools.py inventory "duong/dan/deck.pptx"
```

- Cần **Python 3.12+**. Các lệnh mở PowerPoint (`look`, `glance`, `watch`, `compare`) cần **Windows + PowerPoint 16**;
  các lệnh còn lại chạy được trên Linux/macOS.
- Cài đặt, kiểm tra, lỗi thường gặp: [docs/QUICKSTART.md](docs/QUICKSTART.md).
- Bản này không phải pip package; việc tách package ở [issue #96](https://github.com/togcoder/skill-for-pptx/issues/96).

## Một cửa chính

Mọi lệnh trên deck đi qua `python scripts/pptx_tools.py …`. Các file khác trong `scripts/` là thư viện,
bridge hoặc writer nghiên cứu đã đóng băng; skill không gọi trực tiếp. Danh sách đủ 23 lệnh, kèm lệnh nào
cần PowerPoint, ở [docs/CLI.md](docs/CLI.md); bản đồ `scripts/` ở [scripts/README.md](scripts/README.md).

Skill: **[`skills/pptx/SKILL.md`](skills/pptx/SKILL.md)** (tiếng Anh). Model nhỏ đọc
[`skills/pptx/CARD.md`](skills/pptx/CARD.md) (một trang) trước. Việc skill làm tốt nhất hiện nay: **đưa bộ
có sẵn vào theme**, dựng lại bố cục một slide, dựng lại cả bộ, và kiểm từng slide bằng ảnh (guide 13, 14,
11 và 8).

## Bằng chứng, không tự khen

Mọi tuyên bố ghi rõ bậc theo [docs/VERIFICATION.md](docs/VERIFICATION.md): cấu trúc → mô phỏng → LibreOffice
→ PowerPoint đọc → PowerPoint render (`CreateVideo`) → trình chiếu tương tác.

Một phần hệ thống đã được PowerPoint 16.0 mở và render. **Chưa có deck nào được trình chiếu click-by-click
trong PowerPoint như một audit bậc 6**; GIF và storyboard là mô phỏng. Điểm của công cụ bắt lỗi, không
chứng minh deck đẹp — người dùng mở file là thước đo duy nhất.

## Cài như plugin Claude Code

```text
/plugin marketplace add togcoder/skill-for-pptx
/plugin install pptx-motion@togcoder-pptx
```

Repo công khai; không cần quyền GitHub đặc biệt. Các agent khác (OpenCode, Codex, Cursor, shell) xem
[docs/AGENT_SETUP.md](docs/AGENT_SETUP.md).

## An toàn và quyền tự chủ

Agent làm việc cục bộ với quyền tự chủ **có giới hạn**: được dùng virtualenv của dự án và cài đúng bộ
dependency đã pin, nhưng không được đụng Python hệ thống, không tải font thương mại/mô hình không rõ
nguồn, không đưa deck/bản vẽ mật lên dịch vụ web. Quy tắc, ranh giới quyền và checklist supply-chain ở
[docs/SECURITY.md](docs/SECURITY.md).

## Tài liệu

| Tài liệu | Nội dung |
|---|---|
| [AGENTS.md](AGENTS.md) | Quy tắc cho mọi agent làm việc trong repo |
| [docs/QUICKSTART.md](docs/QUICKSTART.md) | Cài đặt, kiểm tra, lệnh đầu tiên, lỗi thường gặp |
| [docs/CLI.md](docs/CLI.md) | Đủ 23 lệnh của đồ nghề, theo nhóm, kèm yêu cầu |
| [docs/AGENT_SETUP.md](docs/AGENT_SETUP.md) | Cài theo từng agent: Claude Code, OpenCode, Codex, Cursor |
| [docs/SECURITY.md](docs/SECURITY.md) | Tự chủ có giới hạn, supply chain, font, bảo mật |
| [docs/RELEASING.md](docs/RELEASING.md) | SemVer, tag, release, breaking changes |
| [CHANGELOG.md](CHANGELOG.md) | Release notes; [docs/CHANGELOG.md](docs/CHANGELOG.md) là nhật ký nghiên cứu |
| [HANDOFF.md](HANDOFF.md) | Lab đang ở đâu, việc tiếp theo, prompt giao việc |
| [domains/pptx/DOMAIN.md](domains/pptx/DOMAIN.md) | Trạng thái hiện tại của domain PowerPoint |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Sơ đồ module, kế hoạch package, luồng dữ liệu |
| [docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md) | Hệ thiết kế: token, luật, bằng chứng, critic |
| [docs/VERIFICATION.md](docs/VERIFICATION.md) | Thang bằng chứng và quy trình native |
| [docs/CLICK_BEAT_CHOREOGRAPHY.md](docs/CLICK_BEAT_CHOREOGRAPHY.md), [docs/MOTION_PACKING.md](docs/MOTION_PACKING.md) | Nhịp click và đóng gói chuyển động |
| [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md) | Phần nào chạy ở đâu |
| [docs/COLLABORATION.md](docs/COLLABORATION.md), [research/tasks/INDEX.md](research/tasks/INDEX.md) | Cộng tác, sổ đăng ký task |
| [docs/SOURCES.md](docs/SOURCES.md), [knowledge/README.md](knowledge/README.md) | Nguồn và tri thức dẫn xuất |
| [knowledge/case_studies/qcc-2026.md](knowledge/case_studies/qcc-2026.md) | Bài học hiện trường từ bộ QCC song ngữ đã giao (sanitized) |
| [LICENSE](LICENSE), [NOTICE](NOTICE) | Apache-2.0 và ghi công bên thứ ba |

Các thí nghiệm cũ (E001–T018, đường dựng ChatGPT Work, writer patch v0.2–v0.5) được đóng băng để tái lập;
xem [docs/CHANGELOG.md](docs/CHANGELOG.md). Demo dùng dữ liệu tổng hợp. Tài sản tham khảo bên ngoài chỉ giữ
cục bộ và giữ giấy phép riêng ([NOTICE](NOTICE)). Repo công khai, giấy phép
[Apache License 2.0](LICENSE).

## Ngôn ngữ

Tiếng Anh là cửa chính (`README`, `SKILL.md`, `CARD.md`). Các guide chi tiết trong `skills/pptx/guides/`
vẫn là tiếng Việt; bản dịch tiếng Anh đang ở [issue #99](https://github.com/togcoder/skill-for-pptx/issues/99).
Bản tiếng Việt của các cửa chính nằm ở [README.vi.md](README.vi.md), [SKILL.vi.md](skills/pptx/SKILL.vi.md)
và [CARD.vi.md](skills/pptx/CARD.vi.md).
