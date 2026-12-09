#!/usr/bin/env python3
"""harness2-lesson.py — pencatat kontras probe + lesson jo-harness2.

Stdlib saja. Tidak memanggil API apa pun, tidak menyimpan kunci.
Menyimpan lesson di lessons.json (folder skill) dan me-render
improvement-harness.md dari file itu.

Perintah:
  note    --task T --a A --b B --beda D --pemenang P --bukti E
          Catat satu kontras probe sebagai lesson berstatus 'diusulkan'.
  accept  --id N --bukti E
          Terima lesson N. Bukti perilaku WAJIB — tanpa bukti, ditolak.
  reject  --id N --alasan R
          Tolak lesson N dengan alasan tertulis.
  list    [--status S]
          Tampilkan semua lesson (atau yang berstatus S).
  render
          Tulis ulang improvement-harness.md dari lessons.json.

Opsi umum: --store PATH (default: lessons.json di folder skill).
"""

import argparse
import json
import sys
from datetime import date
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_STORE = SKILL_DIR / "lessons.json"

STATUS_ORDER = ["diterima", "diusulkan", "ditolak"]


def load_store(store: Path) -> list:
    if not store.exists():
        return []
    try:
        data = json.loads(store.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: {store} rusak (JSON tidak valid): {exc}", file=sys.stderr)
        sys.exit(2)
    if not isinstance(data, list):
        print(f"ERROR: {store} harus berisi list JSON.", file=sys.stderr)
        sys.exit(2)
    return data


def save_store(store: Path, lessons: list) -> None:
    store.write_text(json.dumps(lessons, ensure_ascii=False, indent=2) + "\n",
                     encoding="utf-8")


def next_id(lessons: list) -> int:
    return max((l.get("id", 0) for l in lessons), default=0) + 1


def find(lessons: list, lesson_id: int) -> dict:
    for lesson in lessons:
        if lesson.get("id") == lesson_id:
            return lesson
    print(f"ERROR: lesson id {lesson_id} tidak ditemukan.", file=sys.stderr)
    sys.exit(2)


def cmd_note(args) -> int:
    lessons = load_store(args.store)
    lesson = {
        "id": next_id(lessons),
        "tanggal": date.today().isoformat(),
        "tugas": args.task,
        "perubahan": args.perubahan or f"{args.a} vs {args.b}",
        "kandidat_a": args.a,
        "kandidat_b": args.b,
        "perilaku_berbeda": args.beda,
        "pemenang": args.pemenang,
        "bukti_perilaku": args.bukti,
        "status": "diusulkan",
        "alasan": "",
    }
    lessons.append(lesson)
    save_store(args.store, lessons)
    render_md(args.store, lessons)
    print(f"Kontras dicatat sebagai lesson #{lesson['id']} (diusulkan).")
    print("Jalankan 'accept' hanya bila bukti perilaku di atas cukup,")
    print("atau 'reject' bila lesson ini ternyata teori tanpa bukti.")
    return 0


def cmd_accept(args) -> int:
    if not args.bukti.strip():
        print("ERROR: accept butuh --bukti yang tidak kosong.", file=sys.stderr)
        print("Lesson tanpa bukti perilaku DITOLAK, bukan diterima.", file=sys.stderr)
        return 2
    lessons = load_store(args.store)
    lesson = find(lessons, args.id)
    lesson["status"] = "diterima"
    lesson["bukti_perilaku"] = args.bukti
    lesson["alasan"] = ""
    save_store(args.store, lessons)
    render_md(args.store, lessons)
    print(f"Lesson #{args.id} DITERIMA.")
    return 0


def cmd_reject(args) -> int:
    if not args.alasan.strip():
        print("ERROR: reject butuh --alasan yang tidak kosong.", file=sys.stderr)
        return 2
    lessons = load_store(args.store)
    lesson = find(lessons, args.id)
    lesson["status"] = "ditolak"
    lesson["alasan"] = args.alasan
    save_store(args.store, lessons)
    render_md(args.store, lessons)
    print(f"Lesson #{args.id} DITOLAK ({args.alasan}).")
    return 0


def cmd_list(args) -> int:
    lessons = load_store(args.store)
    if args.status:
        lessons = [l for l in lessons if l["status"] == args.status]
    if not lessons:
        print("Belum ada lesson." if not args.status
              else f"Tidak ada lesson berstatus '{args.status}'.")
        return 0
    lessons.sort(key=lambda l: (STATUS_ORDER.index(l["status"])
                                if l["status"] in STATUS_ORDER else 99,
                                l["id"]))
    for lesson in lessons:
        print(f"#{lesson['id']} [{lesson['status']}] {lesson['tanggal']} — "
              f"{lesson['tugas']}")
        print(f"   Ubah: {lesson['perubahan']}")
        print(f"   Bukti: {lesson['bukti_perilaku']}")
        if lesson.get("alasan"):
            print(f"   Alasan: {lesson['alasan']}")
    return 0


def render_md(store: Path, lessons: list) -> None:
    md_file = store.parent / "improvement-harness.md"
    lines = [
        "# improvement-harness — jo-harness2",
        "",
        "Lesson persisten lintas tugas. Hanya lesson berstatus **diterima**",
        "yang menjadi bagian harness awal ronde berikutnya.",
        "",
        "Aturan adopsi (mengikat): lesson diterima HANYA bila didukung",
        "bukti perilaku dari probe kontrastif. Teori/tebakan tanpa bukti",
        "DITOLAK — dicatat sebagai ditolak, bukan dihapus.",
        "",
        f"Total lesson: {len(lessons)} "
        f"(diterima: {sum(1 for l in lessons if l['status'] == 'diterima')}, "
        f"diusulkan: {sum(1 for l in lessons if l['status'] == 'diusulkan')}, "
        f"ditolak: {sum(1 for l in lessons if l['status'] == 'ditolak')}).",
        "",
    ]
    accepted = [l for l in lessons if l["status"] == "diterima"]
    lines.append("## Lesson diterima")
    lines.append("")
    if not accepted:
        lines.append("_(belum ada)_")
        lines.append("")
    for lesson in accepted:
        lines.extend(format_lesson(lesson))
    lines.append("## Lesson diusulkan")
    lines.append("")
    proposed = [l for l in lessons if l["status"] == "diusulkan"]
    if not proposed:
        lines.append("_(belum ada)_")
        lines.append("")
    for lesson in proposed:
        lines.extend(format_lesson(lesson))
    lines.append("## Lesson ditolak")
    lines.append("")
    rejected = [l for l in lessons if l["status"] == "ditolak"]
    if not rejected:
        lines.append("_(belum ada)_")
        lines.append("")
    for lesson in rejected:
        lines.extend(format_lesson(lesson))
    lines.append("<!-- Ditulis otomatis oleh bin/harness2-lesson.py dari "
                 "lessons.json. Jangan edit manual — pakai helper. -->")
    lines.append("")
    md_file.write_text("\n".join(lines), encoding="utf-8")


def format_lesson(lesson: dict) -> list:
    out = [
        f"### #{lesson['id']} — {lesson['tugas']} ({lesson['tanggal']})",
        "",
        f"- **Apa yang diubah:** {lesson['perubahan']}",
        f"- **Bukti perilaku:** {lesson['bukti_perilaku']}",
        f"- **Tugas asal:** {lesson['tugas']}",
        f"- **Tanggal:** {lesson['tanggal']}",
    ]
    if lesson.get("alasan"):
        out.append(f"- **Alasan:** {lesson['alasan']}")
    out.append("")
    return out


def cmd_render(args) -> int:
    lessons = load_store(args.store)
    render_md(args.store, lessons)
    print(f"improvement-harness.md ditulis ulang ({len(lessons)} lesson).")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Pencatat kontras probe + lesson jo-harness2 (stdlib saja).")
    parser.add_argument("--store", type=Path, default=DEFAULT_STORE,
                        help="file lessons.json (default: folder skill)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("note", help="catat satu kontras probe")
    p.add_argument("--task", required=True, help="tugas tempat probe dijalankan")
    p.add_argument("--a", required=True, help="kandidat A (mis. baseline)")
    p.add_argument("--b", required=True, help="kandidat B")
    p.add_argument("--beda", required=True,
                   help="perilaku yang berbeda antar eksekusi")
    p.add_argument("--pemenang", required=True, help="pemenang kontras (A/B/seri)")
    p.add_argument("--bukti", required=True,
                   help="bukti perilaku terukur yang mendukung pemenang")
    p.add_argument("--perubahan", default="",
                   help="isi edit harness (satu kalimat); default: 'A vs B'")
    p.set_defaults(func=cmd_note)

    p = sub.add_parser("accept", help="terima lesson (bukti wajib)")
    p.add_argument("--id", type=int, required=True)
    p.add_argument("--bukti", required=True, help="bukti perilaku pendukung")
    p.set_defaults(func=cmd_accept)

    p = sub.add_parser("reject", help="tolak lesson dengan alasan")
    p.add_argument("--id", type=int, required=True)
    p.add_argument("--alasan", required=True)
    p.set_defaults(func=cmd_reject)

    p = sub.add_parser("list", help="tampilkan daftar lesson")
    p.add_argument("--status", choices=["diterima", "diusulkan", "ditolak"])
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("render", help="tulis ulang improvement-harness.md")
    p.set_defaults(func=cmd_render)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
