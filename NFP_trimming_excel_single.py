import os
import sys
import cv2
import csv
import pathlib
import traceback
import re
from datetime import datetime
from openpyxl import Workbook

def now_iso():
    return datetime.now().isoformat()

def log(message, logfile_path):
    line = f"{now_iso()} - {message}"
    print(line)
    try:
        with open(logfile_path, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception as e:
        print(f"{now_iso()} - Failed to write log file: {e}")

def sanitize_sheet_title(name: str) -> str:
    # Excelで使えない文字 [: \ / ? * [ ] ] を _ に置換。最大31文字に切り詰める。
    cleaned = re.sub(r'[:\\\/\?\*\[\]]', '_', name)
    cleaned = cleaned.strip()
    return cleaned[:31] if cleaned else "Sheet1"

def unique_sheet_title(wb, base_name: str) -> str:
    base = sanitize_sheet_title(base_name)
    title = base
    i = 1
    while title in wb.sheetnames:
        suffix = f"_{i}"
        title = base[:31 - len(suffix)] + suffix
        i += 1
    return title

def main():
    # ===== 設定（ここを変更） =====
    # 相対パスでも絶対パスでもOK。例: "20250726" または "/Users/you/Desktop/20250726"
    input_dir = "20250726"
    # ==============================

    # 出力先は input_dir を基に自動生成（絶対パスでもOK）
    output_dir = f"{input_dir}_Trimming"
    os.makedirs(output_dir, exist_ok=True)

    logfile = os.path.join(output_dir, "debug_log.txt")

    log(f"Script start. cwd={os.getcwd()}", logfile)
    log(f"Script argv: {sys.argv}", logfile)
    log(f"Input dir (as given): {input_dir}", logfile)
    log(f"Input dir (abs): {os.path.abspath(input_dir)}", logfile)
    log(f"Output dir (abs): {os.path.abspath(output_dir)}", logfile)

    if not os.path.exists(input_dir):
        log(f"[ERROR] input_dir does not exist: {os.path.abspath(input_dir)}", logfile)
        return

    # 画像拡張子パターン（必要なら追加）
    patterns = ['*.jpg', '*.jpeg', '*.JPG', '*.JPEG', '*.png', '*.PNG', '*.tif', '*.tiff', '*.TIF', '*.TIFF']
    input_list = []
    for p in patterns:
        input_list.extend(list(pathlib.Path(input_dir).glob(p)))
    # remove duplicates and sort
    input_list = sorted(set(input_list))
    file_names = [os.path.splitext(os.path.basename(p))[0] for p in input_list]
    log(f"Found {len(file_names)} image files: {[str(p) for p in input_list]}", logfile)

    try:
        dir_listing = os.listdir(input_dir)
        log(f"Directory listing sample (first 60): {dir_listing[:60]}", logfile)
    except Exception as e:
        log(f"[ERROR] Could not list input_dir: {e}", logfile)
        return

    # OFD CSV 初期化
    ofd_csv_path = os.path.join(output_dir, "OFD_list.csv")
    try:
        with open(ofd_csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["filename", "OFD(H)", "OFD(V)"])
        log(f"Initialized OFD CSV at {ofd_csv_path}", logfile)
    except Exception as e:
        log(f"[ERROR] Failed to initialize CSV: {e}", logfile)
        return

    # Excel 初期化
    ofd_excel_path = os.path.join(output_dir, "OFD_list.xlsx")
    wb = Workbook()
    # シート名は入力ディレクトリのベース名を元にサニタイズして作成
    base_name = pathlib.Path(input_dir).name
    safe_title = unique_sheet_title(wb, base_name)
    ws = wb.active
    ws.title = safe_title
    ws.append(["filename", "OFD(H)", "OFD(V)"])
    log(f"Excel sheet title set to: {safe_title}", logfile)

    # ファイル毎処理
    for idx, file_name in enumerate(file_names, start=1):
        log(f"--- Processing {idx}/{len(file_names)}: {file_name} ---", logfile)

        # 可能な拡張子を優先して探す（実際に見つかったパスを使う）
        possible_exts = ['.jpg', '.JPG', '.jpeg', '.JPEG', '.png', '.PNG', '.tif', '.tiff', '.TIF', '.TIFF']
        img_path = None
        for ext in possible_exts:
            cand = os.path.join(input_dir, file_name + ext)
            if os.path.exists(cand):
                img_path = cand
                break
        if img_path is None:
            log(f"[WARN] No image file found for base name '{file_name}'. Skipping.", logfile)
            continue

        img = cv2.imread(img_path)
        if img is None:
            log(f"[WARN] cv2.imread returned None for {img_path}. File may be corrupted or unsupported. Skipping.", logfile)
            continue

        h, w = img.shape[:2]
        log(f"Image path: {img_path} size: {w}x{h}", logfile)

        # CSV 読み取り（OFD）
        csv_path = None
        # possible csv ext
        for ext in ['.csv']:
            cand = os.path.join(input_dir, file_name + ext)
            if os.path.exists(cand):
                csv_path = cand
                break

        OFD_h = ""
        OFD_v = ""
        if csv_path is None:
            log(f"[WARN] CSV not found for {file_name}", logfile)
        else:
            try:
                with open(csv_path, newline='', encoding='utf-8') as f:
                    reader = list(csv.reader(f))
                    log(f"CSV {csv_path} rows: {len(reader)}", logfile)
                    if len(reader) > 6 and len(reader[6]) > 1:
                        OFD_h = reader[6][1]
                    else:
                        log(f"[WARN] CSV {csv_path} missing expected row/col for OFD_h (row index 6).", logfile)
                    if len(reader) > 17 and len(reader[17]) > 1:
                        OFD_v = reader[17][1]
                    else:
                        log(f"[WARN] CSV {csv_path} missing expected row/col for OFD_v (row index 17).", logfile)
            except Exception as e:
                log(f"[ERROR] Failed to read CSV {csv_path}: {e}", logfile)

        # OFD を CSV/Excel に追記
        try:
            with open(ofd_csv_path, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([file_name, OFD_h, OFD_v])
        except Exception as e:
            log(f"[ERROR] Failed to append to OFD CSV: {e}", logfile)

        ws.append([file_name, OFD_h, OFD_v])

        # トリミング設定（中心はデフォルト値、画像外なら中央にフォールバック）
        center_x = 400
        center_y = 330
        if center_x > w or center_y > h:
            log(f"[INFO] given center ({center_x},{center_y}) out of image bounds, using image center.", logfile)
            center_x = w // 2
            center_y = h // 2

        # 元式を安全に適用
        haba = max(1, round(1.658 * h / 6.72))
        # 上限を画像サイズの半分未満に制限
        max_haba = min(w, h) // 2 - 1
        if haba > max_haba:
            log(f"[INFO] haba ({haba}) too large, clamping to {max_haba}", logfile)
            haba = max(1, max_haba)

        top = max(0, round(center_y - haba))
        bottom = min(h, round(center_y + haba))
        left = max(0, round(center_x - haba))
        right = min(w, round(center_x + haba))
        log(f"Crop coords: top={top} bottom={bottom} left={left} right={right}", logfile)

        if top >= bottom or left >= right:
            log(f"[WARN] Invalid crop region for {file_name}. Skipping trimming.", logfile)
            continue

        after = img[top:bottom, left:right]
        log(f"Cropped image shape: {after.shape}", logfile)

        trimmed_img_path = os.path.join(output_dir, f"{file_name}_trimming.jpg")
        try:
            ok = cv2.imwrite(trimmed_img_path, after)
            if not ok:
                log(f"[ERROR] cv2.imwrite returned False for {trimmed_img_path}", logfile)
            else:
                exists = os.path.exists(trimmed_img_path)
                log(f"[OK] Wrote trimmed image: {trimmed_img_path} (exists: {exists})", logfile)
        except Exception as e:
            log(f"[ERROR] Exception during cv2.imwrite for {trimmed_img_path}: {e}", logfile)

    # トランスポーズして Excel に保存（シート名は安全化）
    try:
        after_base = f"{pathlib.Path(input_dir).name}_2"
        after_title = unique_sheet_title(wb, after_base)
        after_ws = wb.create_sheet(after_title)

        data = list(ws.iter_rows(values_only=True))
        if data:
            transposed = list(zip(*data))
            for r_idx, row in enumerate(transposed, start=1):
                for c_idx, val in enumerate(row, start=1):
                    after_ws.cell(row=r_idx, column=c_idx, value=val)

        wb.save(ofd_excel_path)
        log(f"[OK] Saved Excel: {ofd_excel_path}", logfile)
    except Exception as e:
        log(f"[ERROR] Failed to save Excel: {e}\n{traceback.format_exc()}", logfile)

    # 最終的な出力ディレクトリの一覧をログ
    try:
        out_list = os.listdir(output_dir)
        log(f"Output dir contents ({len(out_list)} items): {out_list[:200]}", logfile)
    except Exception as e:
        log(f"[ERROR] Could not list output_dir: {e}", logfile)

    log("Script finished.", logfile)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        print("Exception occurred, check traceback above.")




