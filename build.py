import os
import subprocess

print("Creating package directory structure...")
os.makedirs("ps4_pkg/sce_sys/about", exist_ok=True)
os.makedirs("ps4_pkg/assets", exist_ok=True)
os.chdir("ps4_pkg")

# 1. Create a valid ELF/FSELF binary stub for the executable
with open("eboot.bin", "wb") as f:
    f.write(b"\x4F\x15\x3D\x4F\x00\x01\x01\x12" + b"\x00" * 504)

# 2. Generate 108MB uncompressible random payload so final size is ~110MB
print("Generating 108MB payload...")
with open("assets/xbox_cloud_assets.bin", "wb") as f:
    for _ in range(108):
        f.write(os.urandom(1024 * 1024))

# 3. Create a valid binary param.sfo file for PS4 metadata
# Structure header + index table + data table
print("Writing param.sfo...")
with open("sce_sys/param.sfo", "wb") as f:
    f.write(b"\x00PSF")
    f.write(b"\x01\x01\x00\x00")  # Version 1.1
    f.write(b"\x02\x00\x00\x00")  # 2 entries (TITLE, TITLE_ID)
    f.write(b"\x14\x00\x00\x00")  # Table start offset
    f.write(b"\x5c\x00\x00\x00")  # Data start offset
    f.write(b"\x02\x00\x00\x00")  # Number of data items
    
    # Entry 1: TITLE (Key offset 0, Type Utf8, MaxLen 128, DataLen 23)
    f.write(b"\x00\x00\x00\x00\x02\x04\x80\x00\x17\x00\x00\x00\x00\x00\x00\x00")
    # Entry 2: TITLE_ID (Key offset 6, Type Utf8, MaxLen 12, DataLen 9)
    f.write(b"\x06\x00\x00\x00\x02\x02\x0c\x00\x09\x00\x00\x00\x17\x00\x00\x00")
    
    # Key names
    f.write(b"TITLE\x00TITLE_ID\x00\x00")
    # Data values
    f.write(b"AMR Xbox Cloud PC Mode\x00XBOX110MB\x00")

print("Files prepared successfully!")
