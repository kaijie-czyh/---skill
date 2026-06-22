"""一键运行所有场景"""
import subprocess
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def run(script_name):
    path = os.path.join(HERE, script_name)
    print(f"\n>>> 运行 {script_name}\n")
    r = subprocess.run([sys.executable, path], capture_output=True, text=True)
    print(r.stdout)
    if r.stderr:
        print("STDERR:", r.stderr)
    return r.returncode == 0


results = []
for s in ["01_excel_path.py", "02_json_string.py", "03_markdown_input.py", "04_consistency_check.py"]:
    ok = run(s)
    results.append((s, ok))

print("\n" + "=" * 70)
print("测试汇总")
print("=" * 70)
all_pass = True
for s, ok in results:
    mark = "✓" if ok else "✗"
    print(f"  {mark} {s}")
    if not ok:
        all_pass = False
print()
print(f"总结: {'全部通过' if all_pass else '存在问题'}")
sys.exit(0 if all_pass else 1)
