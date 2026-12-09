# improvement-harness — jo-harness2

Lesson persisten lintas tugas. Hanya lesson berstatus **diterima**
yang menjadi bagian harness awal ronde berikutnya.

Aturan adopsi (mengikat): lesson diterima HANYA bila didukung
bukti perilaku dari probe kontrastif. Teori/tebakan tanpa bukti
DITOLAK — dicatat sebagai ditolak, bukan dihapus.

Total lesson: 1 (diterima: 1, diusulkan: 0, ditolak: 0).

## Lesson diterima

### #1 — probe guardrail auto+max_tokens di probe-router.py (free-model-radar) (2026-12-09)

- **Apa yang diubah:** Guardrail probe-router.py: pesan gagal auto+max_tokens<512 dicetak ke stderr, bukan stdout (satu baris, file=sys.stderr).
- **Bukti perilaku:** 2 run A: exit 2,2; wall 148/143ms; stdout 213B, stderr 0B. 2 run B: exit 2,2; wall 149/161ms; stdout 0B, stderr 213B; pesan identik (diff kosong). Konfirmasi file asli pasca-compose: exit 2, stdout 0B, stderr 213B. B menang ukuran 2 (alat/stream) dan 3 (kesalahan salah-parse), seri di 1/4/5, biaya tidak kalah mencolok.
- **Tugas asal:** probe guardrail auto+max_tokens di probe-router.py (free-model-radar)
- **Tanggal:** 2026-12-09

## Lesson diusulkan

_(belum ada)_

## Lesson ditolak

_(belum ada)_

<!-- Ditulis otomatis oleh bin/harness2-lesson.py dari lessons.json. Jangan edit manual — pakai helper. -->
