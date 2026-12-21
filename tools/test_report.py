"""실제 테스트와 예제 명령을 실행하고 결과를 창에 표시한다."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tkinter as tk
from tkinter import ttk

ROOT = Path(__file__).resolve().parents[1]


def run(*args, input_text=None):
    executable = Path(sys.executable).with_name("python.exe") if sys.executable.lower().endswith("pythonw.exe") else Path(sys.executable)
    return subprocess.run([str(executable), *args], cwd=ROOT, input=input_text,
                          capture_output=True, text=True, encoding="utf-8",
                          env={**os.environ, "PYTHONUTF8": "1"})


def main():
    root = tk.Tk()
    root.title("용돈 기입장 실행 검증")
    root.geometry("920x650")
    root.configure(bg="#14243a")
    tk.Label(root, text="용돈 기입장 실행 검증", font=("Malgun Gothic", 20, "bold"),
             bg="#14243a", fg="white").pack(anchor="w", padx=22, pady=(18, 2))
    tk.Label(root, text="임시 데이터로 실행한 결과", font=("Malgun Gothic", 11),
             bg="#14243a", fg="#bcd1e8").pack(anchor="w", padx=22, pady=(0, 14))
    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True, padx=20, pady=(0, 18))
    panes = []
    for title in ("자동 테스트", "명령 실행"):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text=title)
        output = tk.Text(frame, bg="#101b2b", fg="#e5efff", insertbackground="white",
                         font=("Consolas", 12), wrap="word", padx=14, pady=14)
        output.pack(fill="both", expand=True)
        panes.append(output)
    tests = run("-m", "unittest", "discover", "-s", "tests", "-v")
    panes[0].insert("end", f"py -m unittest discover -s tests -v\n종료 코드 {tests.returncode}\n\n"
                    + tests.stdout + tests.stderr)
    with tempfile.TemporaryDirectory() as directory:
        base = ("-m", "budget_app", "-data-dir", directory)
        examples = [
            (("add",), "2026-12-01\nincome\nsalary\n100000\n급여\n\n"),
            (("add",), "2026-12-15\nexpense\nfood\n15000\n점심\nmeal\n"),
            (("budget", "set", "-month", "2026-12", "-amount", "10000"), None),
            (("summary", "-month", "2026-12", "-time"), None),
            (("search", "-category", "food", "-limit", "1"), None),
        ]
        for args, input_text in examples:
            result = run(*base, *args, input_text=input_text)
            output = result.stdout
            if args[0] == "add":
                output = next((line for line in output.splitlines() if "[저장 완료]" in line), output)
            panes[1].insert("end", "py -m budget_app " + " ".join(args) + "\n"
                            + output + result.stderr + f"종료 코드 {result.returncode}\n\n")
    for pane in panes:
        pane.configure(state="disabled")
    root.mainloop()


if __name__ == "__main__":
    main()
