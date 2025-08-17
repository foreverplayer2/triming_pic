import cv2
import os
import csv
import pathlib

# 入力ディレクトリの設定
input_dir = "20250726"

input_list = sorted(list(pathlib.Path(input_dir).glob('*.jpg')))
file_names = [os.path.splitext(os.path.basename(i))[0] for i in input_list]

# 出力ディレクトリの設定
output_dir = f"{input_dir}_Trimming"
os.makedirs(output_dir, exist_ok=True) # 上書きok

# OFD(MFD)を取得してCSVファイル作製
ofd_csv_path = os.path.join(output_dir,"OFD_list.csv")
with open(ofd_csv_path, 'w') as f:
    writer = csv.writer(f)
    writer.writerow(["","OFD(H)","OFD(V)"])

# 各画像ファイルに対する処理
for file_name in file_names:
  img_path = os.path.join(input_dir, f"{file_name}.jpg") 
  img = cv2.imread(img_path)
  csv_path = os.path.join(input_dir, f"{file_name}.csv")
  with open(csv_path) as f:
    reader = csv.reader(f)
    l = [row for row in reader]
    OFD_h = l[6][1]
    OFD_v = l[17][1]
  h, w = img.shape[:2]

  with open(ofd_csv_path, 'a') as f:
     writer = csv.writer(f)
     writer.writerow([file_name,OFD_h,OFD_v])
  
  #トリミングの中心座標指定
  center_x = 400 # +で左に動く
  center_y = 330 # +で下に動く
  haba = round(1.658 * h/6.72) #なんとなく決めてる

  top = round(center_y - haba)
  bottom = round(center_y + haba)
  left = round(center_x - haba)
  right = round(center_x + haba)
  after = img[top:bottom, left:right]

  trimmed_img_path = os.path.join(output_dir, f"{file_name}_trimming.jpg")
  cv2.imwrite(trimmed_img_path,after)
