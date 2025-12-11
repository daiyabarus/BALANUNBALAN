"""
Simple build script for Balancing using PyInstaller only.
"""

import os
import subprocess
import sys
from pathlib import Path


def find_main_script():
    """Find the main script file."""
    possible_files = [
        "src/main.py",
        "src/main_fixed.py",
        "src/main_gui.py",
        "main.py",
        "main_fixed.py",
        "main_gui.py",
    ]
    for filename in possible_files:
        if os.path.exists(filename):
            return filename
    return None


def find_icon():
    """Find icon file."""
    icon_files = ["assets/images/icon.ico", "icon.ico"]
    for icon in icon_files:
        if os.path.exists(icon):
            return icon
    return None


def build_with_pyinstaller_simple():
    """Simple PyInstaller build."""
    main_script = find_main_script()
    if not main_script:
        print("Error: No main script found!")
        return False

    print(f"Building {main_script} with PyInstaller...")

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--onefile",   # hasil di dist/Balancing(.exe) [web:6]
        "--windowed",  # tanpa console window di GUI app [web:1]
        "--name",
        "Balancing",
    ]

    # Add icon if exists
    icon_file = find_icon()
    if icon_file:
        cmd.extend(["--icon", icon_file])  # pakai .ico sebagai icon exe [web:6]

    # Tambah main script di akhir
    cmd.append(main_script)

    print("Command:", " ".join(cmd))

    try:
        result = subprocess.run(cmd, check=True)
        print("✅ PyInstaller build successful!")
        if sys.platform == "win32":
            print("📁 Executable: dist/Balancing.exe")
        else:
            print("📁 Executable: dist/Balancing")
        return True

    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed with exit code: {e.returncode}")
        return False
    except Exception as e:
        print(f"❌ Build error: {e}")
        return False


def main():
    """Main build function."""
    print("Balancing - Simple PyInstaller Builder")
    print("=" * 40)

    # Check for main script
    main_script = find_main_script()
    if not main_script:
        print("❌ Error: No main script found!")
        print("Please ensure one of these files exists:")
        print("  - main.py")
        print("  - main_fixed.py")
        print("  - main_gui.py")
        return 1

    print(f"📄 Main script: {main_script}")

    # Check for icon
    icon_file = find_icon()
    if icon_file:
        print(f"🎨 Icon file: {icon_file}")
    else:
        print("⚠️  No icon file found (optional)")

    # Langsung build dengan PyInstaller
    success = build_with_pyinstaller_simple()

    if success:
        print("\n" + "=" * 40)
        print("🎉 Build completed successfully!")
        print("\nNext steps:")
        print("1. Test the executable")
        print("2. Check that the icon appears")
        print("3. Verify no console window opens")
        return 0
    else:
        print("\n" + "=" * 40)
        print("❌ Build failed!")
        print("\nTroubleshooting:")
        print("1. Install build tools: pip install pyinstaller")  # perintah instalasi [web:12]
        print("2. Install dependencies: pip install -r requirements.txt")
        print("3. Check error messages above")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
