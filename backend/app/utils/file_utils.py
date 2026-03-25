import os
import shutil

UPLOAD_DIR = "uploads/products"

def rename_and_save_variants(main_sku, files):

    saved_files = []

    base_number = int(main_sku.split("SKU-WM19TMI")[-1])

    counter = base_number + 1

    for file in files:

        ext = file.filename.split(".")[-1]

        new_sku = f"SKU-WM19TMI{counter}"

        new_filename = f"{new_sku}.{ext}"

        file_path = os.path.join(UPLOAD_DIR, new_filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        saved_files.append({
            "sku": new_sku,
            "image": new_filename
        })

        counter += 1

    return saved_files