# pre-prep
import sys
from pathlib import Path
try:
    from PIL import Image
    import numpy as np
except ImportError:
    print("installing dependencies...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "Pillow", "numpy"])
    from PIL import Image
    import numpy as np


# alpha-blend two warped images at param t, then save output to ./out
def blend_images(w0_path: str, w1_path: str, t: float, out_path: str) -> None:
    w0 = np.array(Image.open(w0_path).convert("RGB"), dtype=np.float64)
    w1 = np.array(Image.open(w1_path).convert("RGB"), dtype=np.float64)

    if w0.shape != w1.shape:
        w1_img = Image.fromarray(w1.astype(np.uint8)).resize(
            (w0.shape[1], w0.shape[0]), Image.LANCZOS
        )
        w1 = np.array(w1_img, dtype=np.float64)

    blended = (1.0 - t) * w0 + t * w1
    blended = np.clip(blended, 0, 255).astype(np.uint8)
    Image.fromarray(blended).save(out_path)
    print(f"> Saved {out_path} (t={t:.4f})")


# copy end frames t0 and t9 then just blend the 8 intermediate warped image pairs
def main():
    img_dir = Path("./img")
    out_dir = Path("./out")

    out_dir.mkdir(parents=True, exist_ok=True)

    n_steps = 8
    timesteps = [(k / (n_steps + 1)) for k in range(1, n_steps + 1)]

    print(f"Timesteps: {[f'{t:.4f}' for t in timesteps]}")
    print()

    for src_name, dst_name in [("I0.jpg", "B.t0.jpg"), ("I1.jpg", "B.t9.jpg")]:
        src = img_dir / src_name
        dst = out_dir / dst_name
        if src.exists():
            import shutil
            shutil.copy2(src, dst)
            print(f"copied {src_name} -> {dst_name} (t={'0.0000' if 't0' in dst_name else '1.0000'})")
        else:
            print(f"[SKIP] {src} not found")
    print()

    for k, t in enumerate(timesteps, start=1):
        tag = f"t{k}"
        w0_path = img_dir / f"W0.{tag}.jpg"
        w1_path = img_dir / f"W1.{tag}.jpg"
        out_path = out_dir / f"B.{tag}.jpg"

        if not w0_path.exists():
            print(f"[SKIP] {w0_path} not found")
            continue
        if not w1_path.exists():
            print(f"[SKIP] {w1_path} not found")
            continue

        blend_images(str(w0_path), str(w1_path), t, str(out_path))

    print("\nblended images written to", out_dir.resolve())



if __name__ == "__main__":
    main()