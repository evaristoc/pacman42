from pathlib import Path

# ============================================================
# PROJECT CONFIGURATION
# ============================================================

# Resolve the project root from this spec file's location.
# This avoids depending on the current working directory.
ROOT = Path(__name__).resolve().parent
PACKAGE_NAME = 'PacMan'

# Main application entry point.
ENTRY_POINT = ROOT / "pac-man.py"

# Directories containing non-Python resources that must
# accompany the application in the final distribution.
RESOURCE_DIRS = [
    "configs",
	"src/PacMan/assets"
]


# ============================================================
# RESOURCE COLLECTION
# ============================================================

# Convert resource directories into PyInstaller data entries.
#
# Each tuple contains:
#   1. Source directory on the development machine.
#   2. Destination directory inside the distribution.
#
# Directories that don't exist are skipped.
datas = [
	(str(ROOT / "configs"), "configs"),
	(str(ROOT / "src" / "PacMan" / "assets"), "src/PacMan/assets")
]

# ============================================================
# STAGE 1: ANALYSIS
# ============================================================

# Analyze the application and discover its dependencies.
a = Analysis(
    # Main Python entry point.
    [str(ENTRY_POINT)],
	
    # Additional locations where Python modules can be found.
    pathex=[str(ROOT)],

    # Additional binary dependencies (DLL, SO, DYLIB, etc.).
    # Most dependencies are discovered automatically.
    binaries=[],

    # External resources such as images, templates and configs.
    datas=datas,

    # Modules imported dynamically that PyInstaller cannot
    # discover automatically.
    hiddenimports=["numpy._core._exceptions"],

    # Directories containing custom PyInstaller hooks.
    hookspath=[],

    # Configuration passed to supported PyInstaller hooks.
    hooksconfig={},

    # Python scripts executed before the application starts.
    runtime_hooks=[],

    # Modules explicitly excluded from the distribution.
    excludes=[],

    # Store pure Python modules in a PYZ archive.
    # False is the recommended default.
    noarchive=False,
)

# ============================================================
# STAGE 2: PYTHON MODULE ARCHIVE
# ============================================================

# Package pure Python modules discovered during Analysis
# into a compressed Python archive.
pyz = PYZ(a.pure)

# ============================================================
# STAGE 3: EXECUTABLE GENERATION
# ============================================================

exe = EXE(
    # Python module archive.
    pyz,

    # Application scripts discovered during Analysis.
    a.scripts,

    # Additional binaries embedded directly into the executable.
    # Empty because binaries are collected separately below.
    [],

    # Keep binary dependencies outside the executable.
    # This enables the onedir distribution structure.
    exclude_binaries=True,

    # Use the project directory name as the executable name.
    name=PACKAGE_NAME,

    # Display a console window.
    # Set to False for GUI applications that shouldn't
    # display a console window.
    console=True,
)

# ============================================================
# STAGE 4: DISTRIBUTION ASSEMBLY
# ============================================================

# Collect the executable, binary dependencies and external
# resources into the final distribution directory.
coll = COLLECT(
    # Generated application executable.
    exe,

    # Binary dependencies discovered during Analysis.
    a.binaries,

    # Additional data files and resource directories.
    a.datas,

    # Don't strip debugging information from binaries.
    strip=False,

    # Don't apply UPX compression.
    upx=False,

    # Name of the final distribution directory.
    name=PACKAGE_NAME,
)