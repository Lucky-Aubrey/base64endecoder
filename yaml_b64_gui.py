import base64
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import yaml

def encode_b64_utf8(s: str) -> str:
    return base64.b64encode(s.encode("utf-8")).decode("ascii")

def decode_b64_utf8(s: str) -> str:
    return base64.b64decode(s.encode("ascii")).decode("utf-8")

def is_probably_base64(s: str) -> bool:
    s = s.strip()
    if not s or len(s) % 4 != 0:
        return False
    # Only b64 chars + =
    for ch in s:
        if not (ch.isalnum() or ch in "+/="):
            return False
    try:
        return encode_b64_utf8(decode_b64_utf8(s)) == s
    except Exception:
        return False

def transform_values(x, mode: str):
    if isinstance(x, list):
        return [transform_values(i, mode) for i in x]
    if isinstance(x, dict):
        # keys untouched by construction; only values transformed
        return {k: transform_values(v, mode) for k, v in x.items()}
    # scalars
    if mode == "encode":
        return encode_b64_utf8(str(x))
    else:
        if isinstance(x, str) and is_probably_base64(x):
            try:
                return decode_b64_utf8(x)
            except Exception:
                return x
        return x

def do_transform(mode: str):
    src = input_txt.get("1.0", "end-1c")
    try:
        obj = yaml.safe_load(src if src.strip() else "{}")
    except Exception as e:
        messagebox.showerror("YAML Parse Error", str(e))
        return
    out = transform_values(obj, mode)
    result = yaml.safe_dump(out, sort_keys=False, width=100)
    output_txt.delete("1.0", "end")
    output_txt.insert("1.0", result)

def swap_io():
    src = output_txt.get("1.0", "end-1c")
    input_txt.delete("1.0", "end")
    input_txt.insert("1.0", src)
    output_txt.delete("1.0", "end")

def clear_all():
    input_txt.delete("1.0", "end")
    output_txt.delete("1.0", "end")

def copy_output():
    text = output_txt.get("1.0", "end-1c")
    root.clipboard_clear()
    root.clipboard_append(text)

def load_file():
    path = filedialog.askopenfilename(filetypes=[("YAML files", "*.yml *.yaml"), ("All files", "*.*")])
    if not path: return
    with open(path, "r", encoding="utf-8") as f:
        input_txt.delete("1.0", "end")
        input_txt.insert("1.0", f.read())

def save_output():
    path = filedialog.asksaveasfilename(defaultextension=".yaml", filetypes=[("YAML files", "*.yml *.yaml")])
    if not path: return
    with open(path, "w", encoding="utf-8") as f:
        f.write(output_txt.get("1.0", "end-1c"))

root = tk.Tk()
root.title("YAML Base64 Encoder / Decoder")
root.geometry("1000x650")

style = ttk.Style()
try:
    style.theme_use("clam")
except Exception:
    pass

topbar = ttk.Frame(root, padding=8)
topbar.pack(fill="x")

ttk.Button(topbar, text="Load YAML", command=load_file).pack(side="left", padx=4)
ttk.Button(topbar, text="Save Output", command=save_output).pack(side="left", padx=4)
ttk.Button(topbar, text="Encode Values", command=lambda: do_transform("encode")).pack(side="left", padx=8)
ttk.Button(topbar, text="Decode Values", command=lambda: do_transform("decode")).pack(side="left", padx=4)
ttk.Button(topbar, text="Swap", command=swap_io).pack(side="left", padx=8)
ttk.Button(topbar, text="Copy Output", command=copy_output).pack(side="left", padx=4)
ttk.Button(topbar, text="Clear", command=clear_all).pack(side="left", padx=4)

paned = ttk.Panedwindow(root, orient=tk.HORIZONTAL)
paned.pack(fill="both", expand=True, padx=8, pady=8)

left = ttk.Frame(paned)
right = ttk.Frame(paned)
paned.add(left, weight=1)
paned.add(right, weight=1)

ttk.Label(left, text="Input YAML").pack(anchor="w")
input_txt = tk.Text(left, wrap="none", font=("Consolas", 11))
input_txt.pack(fill="both", expand=True)

ttk.Label(right, text="Output YAML").pack(anchor="w")
output_txt = tk.Text(right, wrap="none", font=("Consolas", 11))
output_txt.pack(fill="both", expand=True)

sample = """# Paste your YAML here
name: Alice
role: engineer
notes: |
  multi-line is fine
count: 42
features:
  - search
  - export
"""
input_txt.insert("1.0", sample)

root.mainloop()
