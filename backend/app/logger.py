import logging
import os
from datetime import datetime

# 로그 디렉토리 설정
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
ERROR_LOG_PATH = os.path.join(LOG_DIR, "error.log")

if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# 로거 설정
logger = logging.getLogger("stock_prediction")
logger.setLevel(logging.INFO)

# 기본 포맷
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# 에러 로그 파일 핸들러 (Rule #7 준수)
error_handler = logging.FileHandler(ERROR_LOG_PATH)
error_handler.setLevel(logging.ERROR)
error_handler.setFormatter(formatter)

# 콘솔 핸들러
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

logger.addHandler(error_handler)
logger.addHandler(console_handler)

def log_error(message: str, exc: Exception = None):
    """에러 로그 기록"""
    if exc:
        logger.error(f"{message}: {str(exc)}", exc_info=True)
    else:
        logger.error(message)

def log_info(message: str):
    """일반 정보 로그 기록"""
    logger.info(message)
