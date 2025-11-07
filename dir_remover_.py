import ctypes
import sys
import subprocess
import pathlib
import logging
from datetime import datetime

# Configure logging
def setup_logging(log_enabled=False):
    if log_enabled:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = f'dir_removal_{timestamp}.log'
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        return log_file
    return None

#checks for admin rights
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False

# Parse command line arguments
import argparse
parser = argparse.ArgumentParser(description='Directory removal tool with logging option')
parser.add_argument('path', nargs='?', default=r'>Your default path here<', help='Path to remove')
parser.add_argument('--log', action='store_true', help='Enable logging to file')
args = parser.parse_args()

# Setup logging if enabled
log_file = setup_logging(args.log)
if args.log:
    print(f"Logging enabled. Log file: {log_file}")

#check and elevate if not admin
if not is_admin():
    params = ' '.join(f'"{arg}"' for arg in sys.argv)
    ret = ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 1)
    if int(ret) <= 32:
        logging.error("Elevation failed or was cancelled.") if args.log else print("Elevation failed or was cancelled.")
        sys.exit(1)
    sys.exit(0)

file_path = args.path
p = pathlib.Path(file_path)
if args.log:
    logging.info(f"Target: {p}")
else:
    print("Target:", p)

#if folder doesn't exist, exit
if not p.exists():
    msg = "The file/folder does not exist!"
    logging.error(msg) if args.log else print(msg)
    sys.exit(1)

# Use only rd (rmdir) via cmd /c rd /S /Q "path"
try:
    cp = subprocess.run(["cmd", "/c", "rd", "/S", "/Q", str(p)], check=False)
    if cp.returncode == 0 or not p.exists():
        msg = "Successfully deleted (rd)."
        logging.info(msg) if args.log else print(msg)
        sys.exit(0)
    else:
        msg = f"rd failed (return code {cp.returncode})."
        logging.error(msg) if args.log else print(msg)
        sys.exit(2)
except Exception as e:
    msg = f"rd invocation failed: {e}"
    logging.error(msg) if args.log else print(msg)
    sys.exit(3)