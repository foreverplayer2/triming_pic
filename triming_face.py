import cv2
import os
from pathlib import Path

def crop_faces(image_path, output_dir):
    try:
        haar_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        print("使用するカスケード:", haar_path)
        face_cascade = cv2.CascadeClassifier(haar_path)
        if face_cascade.empty():
            print("ERROR: カスケードの読み込みに失敗しました。パスを確認してください。")
            return

        # 画像読み込み（失敗チェック）
        print("読み込み対象:", image_path)
        print("ファイルサイズ(bytes):", os.path.getsize(image_path))
        img = cv2.imread(str(image_path))
        if img is None:
            print("ERROR: cv2.imread が None を返しました（画像を読み込めません）。")
            return

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30,30))
        if len(faces) == 0:
            print("顔が見つかりませんでした。")
            return

        print(f"検出された顔数: {len(faces)}")
        base_name = image_path.stem
        for i, (x,y,w,h) in enumerate(faces, start=1):
            cropped = img[y:y+h, x:x+w]
            if cropped.size == 0:
                print(f"切り抜きが空になりました（{base_name} face{i}）")
                continue
            out_path = (output_dir / f"{base_name}_face_{i}.jpg").resolve()
            ok = cv2.imwrite(str(out_path), cropped)
            print("保存先:", out_path, "成功:", ok)

    except Exception as e:
        print("例外発生:", e)

# ---- バッチ処理 ----
input_dir = Path('sample_faces')
output_dir = Path.cwd() / 'cropped_faces'   # カレントディレクトリに作る（絶対パスで表示）
output_dir.mkdir(parents=True, exist_ok=True)
print("現在の作業ディレクトリ:", Path.cwd())
print("出力ディレクトリ:", output_dir.resolve())

# 画像ファイルを大文字小文字問わず拾う（拡張子を小文字で比較）
found = []
for p in input_dir.rglob('*'):
    if p.is_file() and p.suffix.lower() in {'.jpg', '.jpeg', '.png'}:
        found.append(p)

print("見つかった画像ファイル数:", len(found))
for p in found:
    print(" -", p)

if not found:
    print("注意: 画像ファイルが見つかりません。iCloudのプレースホルダや拡張子の違いを確認してください。")

for p in found:
    # ファイルサイズが0に近ければ未ダウンロードの可能性
    try:
        if os.path.getsize(p) < 100:   # 小さいファイルは要確認
            print("注意: ファイルサイズが非常に小さいため未ダウンロードの可能性があります:", p)
        crop_faces(p, output_dir)
    except Exception as e:
        print("ファイル処理で例外:", p, e)

print("バッチ処理完了。出力フォルダを確認してください:", output_dir.resolve())
