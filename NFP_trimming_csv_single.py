import cv2
import os
import csv
import pathlib
import numpy as np

# 入力ディレクトリの設定
input_dir = "20250726"

input_list = sorted(list(pathlib.Path(input_dir).glob('*.jpg')))
file_names = [os.path.splitext(os.path.basename(i))[0] for i in input_list]

# 出力ディレクトリの設定
output_dir = f"{input_dir}_Trimming"
os.makedirs(output_dir, exist_ok=True) # 上書きOK

# OFD(MFD)を取得してCSVファイル作製
ofd_csv_path = os.path.join(output_dir,"OFD_list.csv")
with open(ofd_csv_path, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(["filename","OFD(H)","OFD(V)"])

# 各画像ファイルに対する処理
for file_name in file_names:
    img_path = os.path.join(input_dir, f"{file_name}.jpg")
    print(f"\n--- processing: {img_path} ---")
    img = cv2.imread(img_path)
    if img is None:
        print(f"WARNING: 画像を読み込めませんでした: {img_path}")
        continue

    # CSV読み込み（存在チェックと安全な取得）
    csv_path = os.path.join(input_dir, f"{file_name}.csv")
    OFD_h = ""
    OFD_v = ""
    if os.path.exists(csv_path):
        try:
            with open(csv_path, newline='', encoding='utf-8') as f:
                reader = csv.reader(f)
                l = [row for row in reader]
            # 行数・列数をチェックしてからアクセス
            if len(l) > 6 and len(l[6]) > 1:
                OFD_h = l[6][1]
            else:
                print(f"NOTICE: {csv_path} の行6/列1がありません。")
            if len(l) > 17 and len(l[17]) > 1:
                OFD_v = l[17][1]
            else:
                print(f"NOTICE: {csv_path} の行17/列1がありません。")
        except Exception as e:
            print(f"ERROR: CSV読み込みエラー: {e}")
    else:
        print(f"NOTICE: CSVファイルが見つかりません: {csv_path}")

    # OFDを書き出し
    with open(ofd_csv_path, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([file_name, OFD_h, OFD_v])

    # 画像サイズ
    h, w = img.shape[:2]
    print(f"画像サイズ: w={w}, h={h}")

    # トリミングの中心座標指定 (※要調整)
    # 固定座標を使うなら画像サイズに合わせて調整するのが安全
    # 例: 画像中央にしたい場合:
    # center_x = w // 2
    # center_y = h // 2
    # もしくは元コードの固定値を画像座標系でチェックして使う:
    center_x = 400
    center_y = 330

    # habaの計算（元の式を使うが int に変換）
    haba = int(round(1.658 * h / 6.72))
    if haba <= 0:
        print(f"WARNING: haba が非正 ({haba}) なので再計算します。画像高さの1/4をデフォルトにします。")
        haba = max(1, h // 4)
    print(f"center=({center_x},{center_y}), haba={haba}")

    top = int(round(center_y - haba))
    bottom = int(round(center_y + haba))
    left = int(round(center_x - haba))
    right = int(round(center_x + haba))

    # ここが超重要：座標を画像範囲内にクリップ
    top_clipped = np.clip(top, 0, h-1)
    bottom_clipped = np.clip(bottom, 0, h)
    left_clipped = np.clip(left, 0, w-1)
    right_clipped = np.clip(right, 0, w)

    print(f"切り出し座標(元): top={top}, bottom={bottom}, left={left}, right={right}")
    print(f"切り出し座標(クリップ後): top={top_clipped}, bottom={bottom_clipped}, left={left_clipped}, right={right_clipped}")

    # 空領域チェック
    if top_clipped >= bottom_clipped or left_clipped >= right_clipped:
        print("ERROR: 切り出し領域が空です。座標を見直してください。")
        continue

    after = img[top_clipped:bottom_clipped, left_clipped:right_clipped]

    trimmed_img_path = os.path.join(output_dir, f"{file_name}_trimming.jpg")
    ok = cv2.imwrite(trimmed_img_path, after)
    if not ok:
        print(f"ERROR: 画像を書き出せませんでした: {trimmed_img_path}")
    else:
        print(f"Saved: {trimmed_img_path}")
