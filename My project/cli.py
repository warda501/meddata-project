# cli.py
from pathlib import Path
from validator import process_file
from ftp_client import FTPClient
from generate_samples import (
    create_valid_file,
    make_zero_byte,
    create_duplicate_ids,
)

SAMPLES_PATH = Path("sample_data")
DOWNLOAD_PATH = Path("tmp_downloads")


def build_sample_files():
    SAMPLES_PATH.mkdir(exist_ok=True)

    create_valid_file(SAMPLES_PATH / "MED_DATA_20230603140104.csv")
    make_zero_byte(SAMPLES_PATH / "MED_DATA_20230603140105.csv")
    create_duplicate_ids(SAMPLES_PATH / "MED_DATA_20230603140106.csv")

    print("✅ Sample CSV files generated successfully.")


def validate_samples():
    if not SAMPLES_PATH.exists():
        print("❌ sample_data folder was not found.")
        return

    print("🔍 Checking CSV files...\n")

    csv_files = SAMPLES_PATH.glob("*.csv")

    for csv_file in csv_files:
        validation_errors = process_file(csv_file)

        if validation_errors:
            print(f"❌ {csv_file.name} contains errors:")
            for error in validation_errors:
                print(f"   - {error}")
        else:
            print(f"✅ {csv_file.name} passed validation.")

    print("\n✔ Validation finished.")


def fetch_files_from_ftp():
    print("\n=== FTP DOWNLOAD ===")

    ftp_host = input("FTP Host: ")
    ftp_user = input("FTP Username: ")
    ftp_password = input("FTP Password: ")

    ftp_client = FTPClient(
        host=ftp_host,
        user=ftp_user,
        passwd=ftp_password,
        remote_dir="/",
    )

    print("🔌 Connecting to FTP server...")

    try:
        ftp_client.connect()
        print("✅ Connection established.")
    except Exception as err:
        print("❌ Unable to connect:", err)
        return

    print("📄 Searching for MED_DATA files...")
    ftp_files = ftp_client.get_med_files()

    if not ftp_files:
        print("⚠ No MED_DATA_*.csv files were found.")
        ftp_client.disconnect()
        return

    print(f"📥 {len(ftp_files)} file(s) found. Starting download...\n")

    DOWNLOAD_PATH.mkdir(exist_ok=True)

    for filename in ftp_files:
        downloaded_file = ftp_client.download_file(filename, DOWNLOAD_PATH)
        print(f"✔ Downloaded: {downloaded_file}")

    ftp_client.disconnect()
    print("\n🎉 FTP download completed successfully.")


def run_menu():
    while True:
        print("\n==== MEDDATA PIPELINE ====")
        print("1. Generate Sample Files")
        print("2. Validate sample_data Folder")
        print("3. Download MED_DATA files from FTP")
        print("4. Exit")

        selected_option = input("\nChoose an option: ").strip()

        if selected_option == "1":
            build_sample_files()
        elif selected_option == "2":
            validate_samples()
        elif selected_option == "3":
            fetch_files_from_ftp()
        elif selected_option == "4":
            print("👋 Exiting application...")
            break
        else:
            print("❌ Invalid option. Please try again.")


if __name__ == "__main__":
    run_menu()