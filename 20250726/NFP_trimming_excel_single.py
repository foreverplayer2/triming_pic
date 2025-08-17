# import cv2
# import os
# import csv
# import pathlib
# import openpyxl 
# from openpyxl import Workbook

# # 入力ディレクトリの設定
# input_dir = "20250726"

# input_list = sorted(list(pathlib.Path(input_dir).glob('*.jpg')))
# file_names = [os.path.splitext(os.path.basename(i))[0] for i in input_list]

# # 出力ディレクトリの設定
# output_dir = f"{input_dir}_Trimming"
# os.makedirs(output_dir, exist_ok=True) # 上書きok

# # OFD(MFD)取得してCSVファイル作製
# ofd_csv_path = os.path.join(output_dir,"OFD_list.csv")
# with open(ofd_csv_path, 'w') as f:
#     writer = csv.writer(f)
#     writer.writerow(["","OFD(H)","OFD(V)"])

# # OFD(MFD)取得してexcelファイル作製
# ofd_excel_path = os.path.join(output_dir,"OFD_list.xlsx")
# wb = Workbook()
# ws = wb.active
# ws.title = f"{input_dir}"
# ws.append(["","OFD(H)","OFD(V)"])

# # 各画像ファイルに対する処理
# for file_name in file_names:
#   img_path = os.path.join(input_dir, f"{file_name}.jpg") 
#   img = cv2.imread(img_path)
#   csv_path = os.path.join(input_dir, f"{file_name}.csv")
#   with open(csv_path) as f:
#     reader = csv.reader(f)
#     l = [row for row in reader]
#     OFD_h = l[6][1]
#     OFD_v = l[17][1]
#   h, w = img.shape[:2]

#   with open(ofd_csv_path, 'a') as f:
#      writer = csv.writer(f)
#      writer.writerow([file_name,OFD_h,OFD_v])
  
#   ws.append([file_name,OFD_h,OFD_v])
#   #トリミングの中心座標指定
#   center_x = 400 # +で左に動く
#   center_y = 330 # +で下に動く
#   haba = round(1.658 * h/6.72) 

#   top = round(center_y - haba)
#   bottom = round(center_y + haba)
#   left = round(center_x - haba)
#   right = round(center_x + haba)
#   after = img[top:bottom, left:right]

#   trimmed_img_path = os.path.join(output_dir, f"{file_name}_trimming.jpg")
#   cv2.imwrite(trimmed_img_path,after)

# def transpose_excel_sheet(ws,after_ws):
#     data = list(ws.iter_rows(values_only=True))
#     transposed_data = list(zip(*data))

#     for row_idx, row_data in enumerate(transposed_data, start=1):
#         for col_idx, value in enumerate(row_data, start=1):
#             after_ws.cell(row=row_idx, column=col_idx, value=value)

# after_ws = wb.create_sheet(f'{input_dir}_2')
# transpose_excel_sheet(ws,after_ws)
# wb.save(ofd_excel_path)

import cv2
import os
import csv
import pathlib
from openpyxl import Workbook

# 入力ディレクトリの設定（例: "20250726"）
input_dir = "20250726"

# 画像一覧（拡張子は小文字jpgに限定、必要なら('*.JPG','*.png')等を追加）
input_list = sorted(list(pathlib.Path(input_dir).glob('*.jpg')))
file_names = [os.path.splitext(os.path.basename(p))[0] for p in input_list]

# 出力ディレクトリ
output_dir = f"{input_dir}_Trimming"
os.makedirs(output_dir, exist_ok=True)

# OFD CSV 初期化（newline='' を指定）
ofd_csv_path = os.path.join(output_dir, "OFD_list.csv")
with open(ofd_csv_path, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(["filename", "OFD(H)", "OFD(V)"])

# Excel 初期化
ofd_excel_path = os.path.join(output_dir, "OFD_list.xlsx")
wb = Workbook()
ws = wb.active
ws.title = f"{input_dir}"
ws.append(["filename", "OFD(H)", "OFD(V)"])

# 処理開始ログ
print(f"Found {len(file_names)} images in '{input_dir}'. Output dir: '{output_dir}'")

for file_name in file_names:
    img_path = os.path.join(input_dir, f"{file_name}.jpg")
    img = cv2.imread(img_path)
    if img is None:
        print(f"[WARN] Could not read image: {img_path}. Skipping.")
        continue

    csv_path = os.path.join(input_dir, f"{file_name}.csv")
    OFD_h = ""
    OFD_v = ""
    if not os.path.exists(csv_path):
        print(f"[WARN] CSV not found for {file_name}: {csv_path}. OFD values left blank.")
    else:
        # CSV 読み取りを堅牢化（行数不足チェック）
        with open(csv_path, newline='', encoding='utf-8') as f:
            reader = list(csv.reader(f))
            # 安全にインデックス参照
            if len(reader) > 6 and len(reader[6]) > 1:
                OFD_h = reader[6][1]
            else:
                print(f"[WARN] CSV {csv_path} missing expected row/col for OFD_h.")
            if len(reader) > 17 and len(reader[17]) > 1:
                OFD_v = reader[17][1]
            else:
                print(f"[WARN] CSV {csv_path} missing expected row/col for OFD_v.")

    # 画像サイズ
    h, w = img.shape[:2]

    # OFD 書き出し（CSV に追記）
    with open(ofd_csv_path, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([file_name, OFD_h, OFD_v])

    ws.append([file_name, OFD_h, OFD_v])

    # トリミング中心とサイズ（元の式を残しつつ安全化）
    center_x = 400  # ユーザ指定（必要に応じて調整）
    center_y = 330

    # 元の haba 式（必要なら見直す）
    haba = max(1, round(1.658 * h / 6.72))

    # 画像境界内にクリップ
    top = max(0, round(center_y - haba))
    bottom = min(h, round(center_y + haba))
    left = max(0, round(center_x - haba))
    right = min(w, round(center_x + haba))

    # もう一度有効性チェック
    if top >= bottom or left >= right:
        print(f"[WARN] Invalid crop region for {file_name}. top={top},bottom={bottom},left={left},right={right}. Skipping trim.")
        continue

    after = img[top:bottom, left:right]

    if after.size == 0:
        print(f"[WARN] Crop produced empty image for {file_name}. Skipping write.")
        continue

    trimmed_img_path = os.path.join(output_dir, f"{file_name}_trimming.jpg")
    ok = cv2.imwrite(trimmed_img_path, after)
    if not ok:
        print(f"[ERROR] cv2.imwrite failed for {trimmed_img_path}.")
    else:
        print(f"[OK] Wrote trimmed image: {trimmed_img_path}")

# Excel トランスポーズ関数（安全）
def transpose_excel_sheet(ws_from, ws_to):
    data = list(ws_from.iter_rows(values_only=True))
    if not data:
        return
    transposed = list(zip(*data))
    for r_idx, row in enumerate(transposed, start=1):
        for c_idx, val in enumerate(row, start=1):
            ws_to.cell(row=r_idx, column=c_idx, value=val)

after_ws = wb.create_sheet(f'{input_dir}_2')
transpose_excel_sheet(ws, after_ws)

# 保存
wb.save(ofd_excel_path)
print(f"[OK] Saved Excel: {ofd_excel_path}")
print(f"[OK] Saved CSV: {ofd_csv_path}")
print("Done.")
