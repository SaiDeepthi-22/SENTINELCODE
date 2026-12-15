"""
Central configuration for the Intelligent Code Security Analysis Framework.
"""
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- Database -------------------------------------------------------------
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR}/codesec.db")

# ---- Auth / JWT ------------------------------------------------------------
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "CHANGE_ME_super_secret_dev_key_please_rotate")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 12  # 12 hours

# ---- Hardcoded Admin credentials (per project requirement) ----------------
# NOTE: These are intentionally constant as requested. For production use,
# move these to environment variables / a secrets manager instead.
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "Admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

# ---- Uploads ---------------------------------------------------------------
MAX_FILE_SIZE = 1_000_000  # 1 MB, mirrors the research notebook's limit
MAX_CODE_CHARS = 500_000

# ---- CORS -------------------------------------------------------------------
FRONTEND_ORIGINS = os.getenv(
    "FRONTEND_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173"
).split(",")
