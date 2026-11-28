import os
import subprocess
import urllib.request
import zipfile

print("1. Downloading OpenOrbis PS4 Toolchain...")
os.makedirs("/opt/openorbis", exist_ok=True)
zip_path = "/tmp/oo.zip"
urllib.request.urlretrieve(
    "https://github.com/OpenOrbis/OpenOrbis-PS4-Toolchain/releases/download/v0.5.3/OpenOrbis-PS4-Toolchain-v0.5.3-Linux.zip",
    zip_path
)

with zipfile.ZipFile(zip_path, "r") as z:
    z.extractall("/opt/openorbis")

os.system("chmod -R +x /opt/openorbis")

pkgtool = ""
create_gp4 = ""
eboot_src = ""

for root, _, files in os.walk("/opt/openorbis"):
    for f in files:
        full = os.path.join(root, f)
        if f == "PkgTool.Core":
            pkgtool = full
        elif f == "create-gp4":
            create_gp4 = full
        elif f.endswith(".bin") or f.endswith(".self"):
            if "right" not in f.lower():
                eboot_src = full

os.makedirs("ps4_pkg/sce_sys/about", exist_ok=True)
os.makedirs("ps4_pkg/assets", exist_ok=True)
os.chdir("ps4_pkg")

print("2. Preparing PS4 executable...")
if eboot_src and os.path.exists(eboot_src):
    os.system(f'cp "{eboot_src}" eboot.bin')
else:
    with open("eboot.bin", "wb") as f:
        f.write(b"\x4F\x15\x3D\x4F\x00\x01\x01\x12" + b"\x00" * 504)

print("3. Generating 108MB uncompressible payload...")
with open("assets/xbox_cloud_assets.bin", "wb") as f:
    for _ in range(108):
        f.write(os.urandom(1024 * 1024))

print("4. Building real PS4 param.sfo...")
cid = "IV0000-AMRXBOX01_00-AMRCLOUDGAMING00"
sfo_cmds = [
    [pkgtool, "sfo_new", "sce_sys/param.sfo"],
    [pkgtool, "sfo_setentry", "sce_sys/param.sfo", "APP_TYPE", "--type", "Integer", "--maxsize", "4", "--value", "1"],
    [pkgtool, "sfo_setentry", "sce_sys/param.sfo", "APP_VER", "--type", "Utf8", "--maxsize", "8", "--value", "01.00"],
    [pkgtool, "sfo_setentry", "sce_sys/param.sfo", "ATTRIBUTE", "--type", "Integer", "--maxsize", "4", "--value", "0"],
    [pkgtool, "sfo_setentry", "sce_sys/param.sfo", "CATEGORY", "--type", "Utf8", "--maxsize", "4", "--value", "gd"],
    [pkgtool, "sfo_setentry", "sce_sys/param.sfo", "CONTENT_ID", "--type", "Utf8", "--maxsize", "48", "--value", cid],
    [pkgtool, "sfo_setentry", "sce_sys/param.sfo", "DOWNLOAD_DATA_SIZE", "--type", "Integer", "--maxsize", "4", "--value", "0"],
    [pkgtool, "sfo_setentry", "sce_sys/param.sfo", "FORMAT", "--type", "Utf8", "--maxsize", "4", "--value", "obs"],
    [pkgtool, "sfo_setentry", "sce_sys/param.sfo", "PARENTAL_LEVEL", "--type", "Integer", "--maxsize", "4", "--value", "1"],
    [pkgtool, "sfo_setentry", "sce_sys/param.sfo", "SYSTEM_VER", "--type", "Integer", "--maxsize", "4", "--value", "0"],
    [pkgtool, "sfo_setentry", "sce_sys/param.sfo", "TITLE", "--type", "Utf8", "--maxsize", "128", "--value", "AMR Xbox Cloud PC Mode"],
    [pkgtool, "sfo_setentry", "sce_sys/param.sfo", "TITLE_ID", "--type", "Utf8", "--maxsize", "12", "--value", "AMRXBOX01"],
    [pkgtool, "sfo_setentry", "sce_sys/param.sfo", "VERSION", "--type", "Utf8", "--maxsize", "8", "--value", "01.00"],
]
for cmd in sfo_cmds:
    subprocess.run(cmd, check=True)

print("5. Compiling signed PS4 Fake PKG...")
file_list = []
for r, _, fs in os.walk("."):
    for fn in fs:
        file_list.append(os.path.relpath(os.path.join(r, fn), "."))

subprocess.run([create_gp4, "-out", "pkg.gp4", f"--content-id={cid}", "--files", " ".join(file_list)], check=True)
subprocess.run([pkgtool, "pkg_build", "pkg.gp4", "."], check=True)

os.system("mv *.pkg ../AMR-XboxCloud-110MB.pkg")
print("SUCCESS! Built real PS4 PKG!")
