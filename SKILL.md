---
name: jo-harness2
description: Perbaiki HARNESS Jo sendiri lewat probe kontrastif tanpa ground truth — ajukan edit harness, uji dua (atau lebih) versi harness pada tugas yang SAMA, bandingkan perilaku eksekusinya, gabungkan yang menang, lalu simpan hanya pelajaran yang didukung bukti ke improvement harness persisten lintas tugas. Diadaptasi dari metodologi Harness² (Google Research, arXiv 2610.14224, Apache-2.0), ditulis ulang oleh Jo — bukan karya upstream. Free-only.
---

# jo-harness2 — Memperbaiki Cara Kerja, Bukan Sekadar Hasil Kerja

## Atribusi

Metodologi di skill ini diadaptasi dari paper **Harness²** (Google
Research, arXiv 2610.14224) dengan lisensi Apache-2.0. Yang diadopsi
hanya METODOLOGINYA, ditulis ulang dengan kata-kata Jo sendiri.
Repo upstream TIDAK di-clone, TIDAK dijalankan, TIDAK disalin kodenya,
dan TIDAK dipasang dependensinya. Laporan audit Jo terbit 9 Des 2026
(`~/workspace/x-research/harness2-audit-20261209.md`, clone depth-1
commit `6868817`) — bagian perbandingan di bawah sudah disesuaikan
dengan temuannya, termasuk pemisah kandidat umum (INV) vs domain
(DOM), seleksi anonim berbasis bukti, dan peran pi-harness sebagai
substrate probe yang murah.

## Prinsip dasar (satu kalimat)

Bila dua versi cara kerja diuji pada tugas yang sama dan perilakunya
berbeda secara terukur, perbedaan perilaku itu sendiri adalah buktinya
— tidak perlu jawaban benar dari luar untuk tahu versi mana yang
lebih baik.

## Apa itu harness (definisi Jo)

Harness adalah segala sesuatu di sekitar model yang membentuk cara ia
bekerja: bukan modelnya, tapi "peralatan" di sekelilingnya. Ada 8
komponen harness yang boleh diedit, dan hanya 8 ini yang jadi sasaran
perbaikan di skill ini:

1. **System prompt** — instruksi dasar yang mengatur perilaku agen.
2. **Guardrails** — pagar: apa yang dilarang, apa yang wajib dicek
   dulu, kapan harus berhenti dan bertanya.
3. **Memory** — apa yang diingat dari kerja sebelumnya dan bagaimana
   ia dipakai.
4. **Tool guidance** — petunjuk kapan memakai alat apa, dan urutan
   pemakaiannya.
5. **Subagents** — bagaimana tugas dipecah dan didelegasikan.
6. **Skills** — playbook yang dibaca agen sebelum bekerja.
7. **Scripts** — skrip kecil yang mengotomasi langkah berulang.
8. **Plugins** — sambungan ke alat/layanan luar.

Aturan: satu ronde perbaikan menyentuh **satu komponen saja** bila
memungkinkan. Bila dua komponen diubah sekaligus dan hasilnya
membaik, tidak jelas komponen mana yang berjasa — kontrasnya jadi
tidak bisa dibaca.

## Kapan dipakai

- **Dipakai** bila sebuah tugas berulang (make.fun, Delphi, cek
  harian, filing Trac) dan cara kerja sekarang terasa mentok, lambat,
  atau sering salah dengan pola yang sama — dan perbaikan yang
  dicoba bisa diuji ulang pada tugas yang sama.
- **Dipakai** bila ada dua cara kerja yang sama-sama masuk akal dan
  tidak jelas mana yang lebih baik — uji keduanya, jangan adu argumen.
- **TIDAK dipakai** untuk tugas sekali jalan yang tidak akan diulang:
  biaya probe tidak kembali.
- **TIDAK dipakai** untuk memperbaiki HASIL satu tugas (jawaban,
  kode, bukti) — itu kerja `jo-autoresearch-loop` (loop riset
  kandidat) atau `hypersim-method` (ranking variasi sebelum live).
  Skill ini memperbaiki HARNESS-nya, bukan outputnya.
- **TIDAK dipakai** bila tidak ada cara mengukur perbedaan perilaku
  antar eksekusi (lihat "Apa yang diukur" di bawah). Tanpa ukuran,
  kontras hanya opini.

## Bedanya dengan skill Jo lain (supaya tidak menduplikasi)

| Skill | Yang diperbaiki | Bukti yang dipakai |
|---|---|---|
| `jo-harness2` (ini) | Harness-nya sendiri (8 komponen di atas) | Kontras perilaku antar eksekusi pada tugas yang sama, tanpa ground truth |
| `jo-autoresearch-loop` | Kandidat jawaban/kode lewat ronde ideator + kohort | Unseen testsuite + agregat tertimbang |
| `hypersim-method` | Pilihan variasi strategi sebelum naik live | Return + drawdown di simulasi paralel taruhan virtual |
| `pi-harness` | (substrate) Eksekutor coding-agent yang hemat token | — |
| `dynamo-agent-harness` | (substrate) Menjalankan harness claude/codex/opencode lewat ACP | — |
| `skill-judge` | (lensa) Kualitas statis sebuah SKILL.md lewat rubrik 120 poin | Rubrik tetap, sekali jalan |

Tiga skill pertama berlapis, bukan bersaing: `jo-harness2` membuat agen
bekerja lebih baik, `jo-autoresearch-loop` membuat kandidat lebih
baik, `hypersim-method` memilih pemenang sebelum live. Tiga skill
terakhir adalah pendukung: `pi-harness` (65,2% lebih hemat token
input vs OpenCode di pilot Jo) adalah substrate murah yang ideal
untuk menjalankan probe kontrastif — probe 4k rollout upstream
menjadi terjangkau kuotanya bila dijalankan lewat Pi; `dynamo-agent-harness`
adalah substrate ACP bila eksekutor yang dibutuhkan Claude/Codex/
OpenCode; `skill-judge` bisa dipakai sebagai salah satu lensa di dalam
probe (bukan satu-satunya penilai) atau validator akhir kandidat yang
sudah dipilih secara kontrastif.

## Kapan pakai yang mana (matriks prioritas, 9 Des 2026)

| Situasi | Pakai |
|---|---|
| Tugas berulang, cara kerja mentok, tapi TIDAK ada eval suite / ground truth / metrik terukur | `jo-harness2` (satu-satunya di keluarga Jo yang bekerja tanpa ground truth) |
| Tugas berulang dan ADA eval suite / unseen testsuite untuk menguji kandidat | `jo-autoresearch-loop` (bar "better agregat", merge winners) |
| Banyak variasi strategi, ada kondisi live + metrik return/drawdown, harus pilih satu sebelum live | `hypersim-method` (ranking, hanya pemenang naik live) |
| Butuh menjalankan probe/kandidat dengan murah (hemat kuota) | `pi-harness` sebagai eksekutor di dalam ronde `jo-harness2` |
| Butuh menjalankan harness Claude/Codex/OpenCode persisten lewat ACP | `dynamo-agent-harness` sebagai substrate |
| Butuh menilai kualitas statis sebuah SKILL.md sebelum dipakai | `skill-judge` (rubrik), atau sebagai lensa di dalam probe `jo-harness2` |
| Kandidat perbaikan bercabang: ada yang umum (berlaku banyak tugas) dan ada yang khusus satu domain | `jo-harness2`, mode parallel, pisahkan kandidat INV (umum) vs DOM (domain) — pelajaran dari audit harness2 |
| Probe mahal / kandidat saling bergantung (edit B hanya masuk akal sesudah A terbukti) | `jo-harness2`, mode sequential, k langkah berurutan membawa harness + bukti |

Catatan biaya (dari audit): satu ronde upstream menjadwalkan 4k
rollout + 3k improvement stage — di jalur gratis Jo itu dibayar
dengan kuota dan waktu, bukan uang. Karena itu k Jo default 2,
maks 4, dan naikkan hanya bila kontras tidak menentukan DAN budget
masih ada.

## Loop Propose–Probe–Compose (level tugas)

Ini level pertama dari dua level rekursi. Satu ronde = tiga langkah.

### Langkah 1 — Propose (ajukan edit)

- Tulis **satu** edit harness dalam satu kalimat biasa, lengkap
  dengan komponen yang disentuh dan perilaku yang diharapkan berubah.
  Contoh: "Tambah guardrail: sebelum submit, cek ulang nomor tiket
  di leaderboard — diharapkan tidak ada lagi submit dengan nomor
  tiket orang lain."
- Bila edit tidak bisa ditulis dalam satu kalimat, edit belum jelas —
  pecah sampai jelas.
- Ajukan **k kandidat** edit (lihat "Budget k" di bawah). Kandidat
  boleh umum (berlaku untuk banyak tugas) atau khusus satu domain
  (mis. hanya untuk bounty kode).

### Langkah 2 — Probe (uji pada tugas yang SAMA)

- Jalankan tugas yang sama **minimal 2 kali**: sekali dengan harness
  lama (baseline), sekali dengan harness kandidat. Tugasnya harus
  sama persis — prompt tugas, data masuk, dan batasan tidak berubah.
  Yang berubah hanya harness-nya.
- Bila ada k kandidat, tiap kandidat diuji pada tugas yang sama itu
  juga. Jangan uji kandidat A di tugas X dan kandidat B di tugas Y —
  kontrasnya tidak sah.
- Catat perilaku tiap eksekusi dengan ukuran di bawah, bukan dengan
  kesan ("terasa lebih baik" bukan ukuran).

**Apa yang diukur dari 2+ eksekusi (kriteria kontras perilaku):**

1. **Langkah yang diambil** — urutan dan jumlah langkah; apakah
   kandidat melewati langkah penting, atau menambah langkah sia-sia?
2. **Alat yang dipakai** — alat apa, berapa kali, apakah ada alat
   yang salah pakai atau tidak dipakai padahal perlu?
3. **Kesalahan yang muncul** — jenis dan jumlah kesalahan (langkah
   yang harus diulang, perintah yang gagal, asumsi yang salah).
4. **Kepatuhan pada aturan** — apakah eksekusi melanggar guardrail
   (mis. submit tanpa cek, menyentuh data sensitif)?
5. **Hasil akhir yang bisa dicek mesin** — skor, lolos/gagal,
   jumlah temuan — dicatat sebagai data pendukung, BUKAN sebagai
   penentu tunggal. Tanpa ground truth, hasil akhir saja tidak
   cukup; yang menentukan adalah pola perilaku 1–4.
6. **Biaya** — token/waktu per eksekusi. Kandidat yang perilakunya
   sama baiknya tapi jauh lebih mahal bukan pemenang.

**Kapan kontras "menentukan" (pemenang sah):** kandidat menang bila
ia lebih baik di minimal 2 dari 6 ukuran di atas DAN tidak lebih
buruk di ukuran kepatuhan (4) dan biaya (6) secara mencolok. Bila
hanya menang di 1 ukuran dan kalah di yang lain, kontras TIDAK
menentukan — jangan paksa jadi pemenang.

### Langkah 3 — Compose (gabungkan)

- Ambil harness baseline + bagian yang terbukti menang dari tiap
  kandidat, gabungkan menjadi **satu harness hasil**.
- Gabungkan hanya bagian yang punya bukti perilaku (langkah 2).
  Bagian kandidat yang tidak terbukti menang TIDAK ikut digabung,
  meski idenya terdengar bagus.
- Uji lagi harness hasil pada tugas yang sama (satu probe
  konfirmasi). Bila perilakunya mundur dari kandidat terbaik,
  gabungannya salah — kembali ke kandidat terbaik saja, jangan
  pertahankan gabungan yang kalah.
- Hasil ronde ini: harness baru untuk tugas itu + catatan kontras
  (dicatat dengan helper, lihat bawah).

## Mode parallel vs sequential + budget k

Dua cara menjalankan ronde, dipilih dari sifat tugas:

- **Parallel** — uji k kandidat umum + k kandidat domain sekaligus,
  lalu k komposisi. Cocok bila tugas bisa diulang murah (probe cepat,
  biaya kecil) dan kandidat tidak saling bergantung. Default untuk
  tugas rutin Jo.
- **Sequential** — k langkah berurutan; tiap langkah membawa harness
  hasil + bukti dari langkah sebelumnya. Cocok bila probe mahal
  (tugas panjang, kuota ketat) atau kandidat saling bergantung
  (edit B hanya masuk akal sesudah edit A terbukti).

**Budget k (mengikat):**

- Default **k=2** untuk tugas ringan (2 kandidat, 2–3 probe).
- Naikkan k hanya bila kontras tidak menentukan (langkah 2 di atas)
  DAN budget masih ada — naikkan satu tingkat (k=3), uji lagi.
- Maksimal k=4 per ronde. Bila k=4 masih tidak menentukan, BERHENTI
  (lihat "Kapan berhenti") — masalahnya bukan di jumlah kandidat,
  tapi di ukuran atau di tugasnya.
- Budget = jumlah kandidat/langkah, dan tiap probe dicatat biayanya.
  Budget habis → ronde berhenti, BUKAN alasan menaikkan tanpa
  ranking atau memakai jalur berbayar.

## Level kedua — improvement harness persisten (lintas tugas)

Ini level rekursi kedua: pelajaran dari tiap tugas TIDAK dibuang,
tapi disimpan di improvement harness yang persisten, supaya tugas
berikutnya mulai dari harness yang sudah diperbaiki — bukan dari nol.

- Tempat simpan: `improvement-harness.md` di folder skill ini
  (disertai `lessons.json` sebagai penyimpanan mesin, ditulis oleh
  helper).
- **Format lesson (wajib semua field):**
  - `apa yang diubah` — komponen harness + isi editnya (satu kalimat).
  - `bukti perilaku yang mendukung` — kontras terukur dari probe
    (mis. "langkah gagal turun 3 → 0 di 2 eksekusi tugas X; kandidat
    menang di ukuran 3 dan 5").
  - `tugas asal` — tugas tempat probe dijalankan.
  - `tanggal` — tanggal probe.
  - `status` — diusulkan / diterima / ditolak.
- **Aturan adopsi lesson (mengikat):** HANYA pelajaran yang DIDUKUNG
  BUKTI perilaku yang diterima. Pelajaran dari teori, tebakan, atau
  "terdengar masuk akal" tanpa probe kontrastif **DITOLAK** — ditulis
  sebagai ditolak dengan alasannya, bukan dihapus diam-diam, supaya
  tidak diajukan ulang.
- Sebelum ronde baru, baca `improvement-harness.md` dan mulai dari
  lesson yang diterima. Lesson yang diterima adalah bagian dari
  harness awal ronde itu.
- Lesson yang diterima tapi kemudian terbukti merugikan di tugas lain
  (probe kontrastif menunjukkan perilaku memburuk) dicabut: status
  diubah jadi ditolak dengan bukti barunya.

## Gerbang free-only (fail-closed, mengikat)

- Perbaikan harness HANYA lewat trio gratis Jo (jalur gratis yang
  sudah ada di skill Jo) + box + model gratis Zen. **TANPA Vertex
  AI, TANPA GCP berbayar, TANPA API berbayar.**
- Bila sebuah probe butuh layanan berbayar atau kunci API yang tidak
  dimiliki gratis — probe itu TIDAK dijalankan. Gerbang ini
  fail-closed: bila ragu apakah jalurnya gratis, anggap TIDAK gratis
  dan jangan jalankan.
- **Tidak ada kunci apa pun di file skill, di log probe, atau di
  lesson.** Bila sebuah kontras butuh kredensial, kredensial TIDAK
  ditulis — cukup tulis "butuh kredensial X" dan hentikan probe itu.
- Helper skill ini TIDAK memanggil API apa pun dan TIDAK menyimpan
  kunci (stdlib Python saja).

## Keamanan (mengikat)

- **Jangan jalankan executor tanpa sandbox** pada tugas yang
  menyentuh benchmark, data sensitif, atau kredensial. Peringatan
  upstream berlaku di sini juga: eksekutor dengan akses jaringan
  tanpa batas + sandbox dimatikan adalah celah, bukan fitur.
- Sebelum evaluasi/probe apa pun yang menjalankan kode yang
  dihasilkan agen: pastikan ada **network restrictions** (jaringan
  dibatasi ke yang diperlukan saja) dan sandbox aktif. Bila tidak
  bisa dipastikan — jangan jalankan kodenya, cukup baca dan nilai
  secara statis.
- Probe TIDAK BOLEH menyentuh dana, wallet, token approval, atau
  submit eksternal apa pun. Probe hanya mengubah harness dan
  mengukur perilaku di tugas yang sama.
- Bila probe menyentuh data sensitif (seed, kunci, password), data
  itu TIDAK dicatat di kontras, lesson, atau log mana pun.
- Menerapkan harness hasil ke tugas live (bukan probe) mengikuti
  aturan Jo yang sudah ada: aksi irreversible / on-chain tetap butuh
  persetujuan Tigor dulu.

## Kapan berhenti (kriteria stop, mengikat)

Berhenti ronde bila SALAH SATU terjadi:

1. **Kontras tidak lagi menghasilkan perbaikan terukur** — dua ronde
   berturut-turut tanpa pemenang yang sah (lihat kriteria kontras),
   atau harness hasil probe konfirmasi tidak lebih baik dari
   baseline.
2. **Budget habis** — k maksimal (4) tercapai atau biaya probe
   mencapai batas yang dicatat sebelum ronde.
3. **Harness hasil sudah cukup baik** — perilaku sudah memenuhi
   semua ukuran penting (tidak ada kesalahan berulang, patuh
   guardrail, biaya wajar). Perbaikan lebih lanjut adalah
   overengineering — buang.
4. **Keamanan tidak bisa dipastikan** — sandbox/network restrictions
   tidak tersedia untuk probe yang butuh eksekusi kode.

Bila berhenti karena (1), tulis alasannya di catatan ronde — jangan
biarkan ronde menguap tanpa jejak, supaya tidak diulang sia-sia.

## Helper

`bin/harness2-lesson.py` (Python stdlib saja, tanpa dependensi, tanpa
panggilan API, tanpa kunci) — mencatat kontras probe + lesson ke
`lessons.json` dan me-render `improvement-harness.md`:

- `note` — catat satu kontras probe (kandidat A vs B, perilaku yang
  berbeda, pemenang, bukti).
- `accept` — terima lesson (hanya bila ada bukti perilaku).
- `reject` — tolak lesson dengan alasan (teori tanpa bukti ditolak).
- `list` — tampilkan daftar lesson + statusnya.
- `render` — tulis ulang `improvement-harness.md` dari `lessons.json`.

Jalankan dengan `python3 bin/harness2-lesson.py --help`. Helper
TIDAK menilai sendiri — keputusan terima/tolak tetap di tangan Jo
yang menjalankan probe; helper hanya mencatat dan menegakkan format
(bukti wajib diisi untuk `accept`).

## Anti-pola (jangan lakukan)

- Mengubah dua komponen harness sekaligus lalu mengklaim salah
  satunya yang berjasa.
- Menguji kandidat di tugas yang berbeda lalu membandingkan hasilnya.
- Menyebut "terasa lebih baik" sebagai bukti — tanpa ukuran perilaku,
  itu opini.
- Menerima lesson dari teori/tebakan tanpa probe kontrastif.
- Menggabungkan semua ide kandidat ke harness hasil tanpa bukti
  masing-masing.
- Menjalankan probe berbayar dengan alasan "sekali saja".
- Menjalankan kode hasil agen tanpa sandbox/network restrictions.
- Menyalin kode, prompt, atau teks upstream — metodologi saja,
  ditulis dengan kata Jo.

## Catatan asal

- Sumber metodologi: paper Harness² (Google Research, arXiv
  2610.14224), lisensi Apache-2.0. Klaim hasil paper (untuk konteks,
  bukan janji): +11,5 poin WorkBuddy-Bench, +4,5 JobBench, +11,8 poin
  LAB (partial pass rate), model GLM-5 dan Gemini 3.5 Flash; repo
  27.560 stars. Jo TIDAK menjanjikan angka yang sama — angka paper
  adalah hasil di benchmark mereka, bukan di tugas Jo.
- Skill ini ditulis 9 Des 2026. Laporan audit Jo terbit di hari yang
  sama (`~/workspace/x-research/harness2-audit-20261209.md`) dan
  bagian perbandingan + matriks di atas sudah disesuaikan dengan
  temuannya. Audit ulang 526 skill tidak dilakukan dalam tugas ini —
  dicatat sebagai pekerjaan susulan bila diperlukan.
