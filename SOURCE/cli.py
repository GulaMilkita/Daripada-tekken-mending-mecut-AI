from SOURCE.db import init_db
from SOURCE.tools import (
    list_workspace_files,
    read_workspace_file,
    recall_notes,
    remember_note,
    search_workspace_notes,
)

ASSISTANT_NAME = "NOVA"
PROMPT_PREFIX = f"{ASSISTANT_NAME.lower()}> "

HELP_TEXT = f"""
Perintah MVP {ASSISTANT_NAME}:
  files                 -> daftar file di WORKSPACE
  read <nama_file>      -> baca isi file aman di WORKSPACE
  find <kata_kunci>     -> cari teks di catatan WORKSPACE
  note <isi_catatan>    -> simpan memori ke SQLite
  notes                 -> tampilkan memori tersimpan
  help                  -> bantuan
  exit                  -> keluar
""".strip()


def main() -> None:
    init_db()
    print(f"{ASSISTANT_NAME} MVP siap. Ketik 'help' untuk melihat perintah.")

    while True:
        try:
            raw = input(f"\n{PROMPT_PREFIX}").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nKeluar.")
            break

        if not raw:
            continue

        cmd, *rest = raw.split(" ", 1)
        arg = rest[0].strip() if rest else ""
        cmd = cmd.lower()

        try:
            if cmd in {"exit", "quit"}:
                print("Sampai jumpa.")
                break
            elif cmd == "help":
                print(HELP_TEXT)
            elif cmd == "files":
                print(list_workspace_files())
            elif cmd == "read":
                if not arg:
                    print("Format: read <nama_file>")
                    continue
                print(read_workspace_file(arg))
            elif cmd == "find":
                if not arg:
                    print("Format: find <kata_kunci>")
                    continue
                print(search_workspace_notes(arg))
            elif cmd == "note":
                if not arg:
                    print("Format: note <isi_catatan>")
                    continue
                mem_id = remember_note("cli", arg)
                print(f"Tersimpan (id={mem_id}).")
            elif cmd == "notes":
                for row in recall_notes(limit=10):
                    print(f"[{row['id']}] ({row['category']}) {row['content']}")
            else:
                print("Perintah tidak dikenal. Ketik 'help'.")
        except Exception as exc:
            print(f"[ERROR] {exc}")


if __name__ == "__main__":
    main()