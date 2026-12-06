from pathlib import Path
import subprocess


# ========================================
# 設定
# ========================================

# プログラムが保存されているフォルダ
BASE_DIR = Path(__file__).resolve().parent

# 入力フォルダと出力フォルダ
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"

# MP3のビットレート
BITRATE = "192k"


# ========================================
# MP4からMP3への変換処理
# ========================================

def convert_mp4_to_mp3(input_file: Path, output_file: Path):
    """MP4形式の音声ファイルをMP3に変換する。"""

    command = [
        "ffmpeg",
        "-nostdin",
        "-hide_banner",
        "-i", str(input_file),
        "-map", "0:a:0",
        "-vn",
        "-c:a", "libmp3lame",
        "-b:a", BITRATE,
        "-map_metadata", "0",
        "-n",
        str(output_file),
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        if result.returncode == 0:
            print(f"変換成功: {input_file.name}")
            return True

        print(f"変換失敗: {input_file}")
        print(result.stderr[-1000:])
        return False

    except FileNotFoundError:
        print("エラー: FFmpegが見つかりません。")
        print("FFmpegのインストールとPATHの設定を確認してください。")
        return False

    except Exception as e:
        print(f"予期しないエラー: {input_file}")
        print(e)
        return False


# ========================================
# メイン処理
# ========================================

def main():

    # 入力フォルダと出力フォルダを作成
    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # inputフォルダ内のすべてのサブフォルダからMP4を検索
    mp4_files = sorted(
        [
            file
            for file in INPUT_DIR.rglob("*")
            if file.is_file() and file.suffix.lower() == ".mp4"
        ],
        key=lambda file: str(file).lower(),
    )

    if not mp4_files:
        print("変換対象のMP4ファイルがありません。")
        print(f"入力フォルダ: {INPUT_DIR}")
        return

    success_count = 0
    skipped_count = 0
    failed_count = 0

    print(f"変換対象: {len(mp4_files)} ファイル")
    print("-" * 40)

    for input_file in mp4_files:

        # inputフォルダからの相対パスを取得
        relative_path = input_file.relative_to(INPUT_DIR)

        # 出力先でも元のフォルダ構成を維持
        output_file = (
            OUTPUT_DIR
            / relative_path.parent
            / f"{input_file.stem}_mp3.mp3"
        )

        # 出力先のサブフォルダを作成
        output_file.parent.mkdir(parents=True, exist_ok=True)

        # 出力先にファイルが存在する場合はスキップ
        if output_file.exists():
            print(f"スキップ（出力先にファイルあり）: {input_file}")
            skipped_count += 1
            continue

        # 変換実行
        if convert_mp4_to_mp3(input_file, output_file):
            success_count += 1
        else:
            failed_count += 1

    # 処理結果を表示
    print("-" * 40)
    print("すべての処理が終了しました。")
    print(f"成功: {success_count}")
    print(f"スキップ: {skipped_count}")
    print(f"失敗: {failed_count}")


# ========================================
# プログラムの実行
# ========================================

if __name__ == "__main__":
    main()