import os
import hashlib
from pathlib import Path


def calculate_md5(file_path):
    """Calculates the MD5 hash of a file to check if it has been modified."""
    hasher = hashlib.md5()
    try:
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
    except Exception:
        return None


def verify_pipeline():
    # Anchor paths strictly relative to the current working directory
    base_dir = Path.cwd()
    src_source = base_dir / "src_source"
    src_final = base_dir / "src_final"

    # Validate that the core source folder exists before doing anything
    if not src_source.exists():
        print(f"Error: 'src_source' directory not found in {base_dir}")
        return

    print(f"Scanning workspace relative to: {base_dir}\n")

    # 1. Gather all Python files in src_source recursively using relative paths
    source_files = {}
    for path in src_source.rglob("*.py"):
        rel_path = path.relative_to(src_source)
        source_files[rel_path] = calculate_md5(path)

    if not source_files:
        print("No Python files found in 'src_source'.")
        return

    print(f"Found {len(source_files)} files in 'src_source'. Cross-referencing stages...\n")
    print(f"{'Relative File Path':<40} | {'In Final?':<12} | {'Status'}")
    print("-" * 90)

    # 2. Check tracking status for each file sequentially
    for rel_path, source_hash in source_files.items():
        final_path = src_final / rel_path

        in_final = final_path.exists()

        # Determine if modifications occurred by comparing MD5 hashes
        f_status = "Missing"
        if in_final:
            f_hash = calculate_md5(final_path)
            f_status = "Modified" if f_hash != source_hash else "Identical Copy"

        # Overall tracking summary for this row
        if in_final and f_status == "Modified":
            overall = "Complete & Processed"
        elif in_final and f_status == "Identical Copy":
            overall = "Complete & Processed"
        else:
            overall = "Unprocessed"

        print(f"{str(rel_path):<40} | {f_status:<12} | {overall}")


if __name__ == "__main__":
    verify_pipeline()