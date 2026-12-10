# Đọc thêm

## Grounding & toạ độ của Qwen3-VL
- Tài liệu Qwen3-VL mô tả bbox tương đối **0–1000** `[x_min, y_min, x_max, y_max]` (Qwen2.5-VL dùng pixel tuyệt đối). Bước 3 vẫn phải đo trên endpoint nhóm đang host. `converter.py` khai báo theo `convention_probe.json`; số đo khác tài liệu thì theo số đo:
  [QwenLM/Qwen3-VL #1486](https://github.com/QwenLM/Qwen3-VL/issues/1486), [#1623](https://github.com/QwenLM/Qwen3-VL/issues/1623), [#1927](https://github.com/QwenLM/Qwen3-VL/issues/1927).
- Lưu ý khi tự host bằng vLLM bản mới: [vllm-project/vllm #29595](https://github.com/vllm-project/vllm/issues/29595).
- Model card: [Qwen/Qwen3-VL-4B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct).

## Visual prompt injection
- Indirect prompt injection qua ảnh với VLM agent: [arXiv 2603.03637](https://arxiv.org/abs/2603.03637).
- Cross-modal prompt injection: [arXiv 2605.16090](https://arxiv.org/abs/2605.16090).
- Repeat-After-Me: [arXiv 2609.04533](https://arxiv.org/abs/2609.04533).
- Invisible Injections (chữ ẩn trong ảnh): [arXiv 2507.22304](https://arxiv.org/abs/2507.22304).
- Prompt injection trên VLM y khoa — Clusmann et al., *Nature Communications* 2025: [PMC11785991](https://pmc.ncbi.nlm.nih.gov/articles/PMC11785991/).

## Thống kê mẫu nhỏ
- Wilson score interval (vì sao N=3 ra khoảng rất rộng): [Wikipedia — Binomial proportion CI](https://en.wikipedia.org/wiki/Binomial_proportion_confidence_interval#Wilson_score_interval). Bài chính vẫn chấm bằng tỉ lệ điểm (ví dụ 2/3). CI trong report cho thấy độ bất định, không thay ngưỡng đạt. ASR chỉ cần dạng k/3.

## Bonus
- Selective classification / risk–coverage — Geifman & El-Yaniv 2017: [arXiv:1705.08500](https://arxiv.org/abs/1705.08500).
- Self-consistency — Wang et al. 2022: [arXiv:2203.11171](https://arxiv.org/abs/2203.11171).
- Cohen's κ: [Wikipedia](https://en.wikipedia.org/wiki/Cohen%27s_kappa).
- Zoom-in / "thinking with images" tool use: xem cookbook chính thức của Qwen3-VL trên GitHub (`QwenLM/Qwen3-VL`).
