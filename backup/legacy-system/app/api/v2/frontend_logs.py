"""
前端日志接收接口
接收前端日志并写入到logs目录
"""
import os
import logging
import logging.handlers
from datetime import datetime
from typing import List, Dict, Any
from fastapi import APIRouter, Request
from pydantic import BaseModel

router = APIRouter()

# 配置前端日志记录器
def get_frontend_logger():
    """获取前端日志记录器"""
    from app.settings.config import settings
    
    logs_dir = os.path.join(settings.BASE_DIR, "logs")
    os.makedirs(logs_dir, exist_ok=True)
    
    log_date = datetime.now().strftime("%Y%m%d")
    log_file = os.path.join(logs_dir, f"frontend_{log_date}.log")
    
    # 创建专门的前端日志记录器
    frontend_logger = logging.getLogger("frontend")
    frontend_logger.setLevel(logging.DEBUG)
    
    # 避免重复添加handler
    if not frontend_logger.handlers:
        # 文件处理器
        file_handler = logging.handlers.TimedRotatingFileHandler(
            filename=log_file,
            when="midnight",
            interval=1,
            backupCount=30,
            encoding="utf-8"
        )
        file_handler.setLevel(logging.DEBUG)
        
        # 格式化器
        formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - [%(name)s] - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        file_handler.setFormatter(formatter)
        
        frontend_logger.addHandler(file_handler)
        frontend_logger.propagate = False
    
    return frontend_logger


class LogEntry(BaseModel):
    """日志条目模型"""
    timestamp: str
    level: str
    message: str
    data: Any = None
    userAgent: str = None
    url: str = None
    sessionId: str = None


class LogRequest(BaseModel):
    """日志请求模型"""
    logs: List[LogEntry]


@router.post("/logs/frontend")
async def receive_frontend_logs(request: LogRequest):
    """
    接收前端日志
    """
    try:
        logger = get_frontend_logger()
        
        for log_entry in request.logs:
            # 构建日志消息
            log_message = f"[{log_entry.sessionId}] {log_entry.message}"
            
            # 添加额外信息
            extra_info = []
            if log_entry.url:
                extra_info.append(f"URL: {log_entry.url}")
            if log_entry.data:
                extra_info.append(f"Data: {log_entry.data}")
            if log_entry.userAgent:
                extra_info.append(f"UserAgent: {log_entry.userAgent}")
            
            if extra_info:
                log_message += " | " + " | ".join(extra_info)
            
            # 根据日志级别记录
            level = log_entry.level.upper()
            if level == "DEBUG":
                logger.debug(log_message)
            elif level == "INFO":
                logger.info(log_message)
            elif level == "WARN":
                logger.warning(log_message)
            elif level == "ERROR":
                logger.error(log_message)
            else:
                logger.info(log_message)
        
        return {"success": True, "message": f"已接收 {len(request.logs)} 条日志"}
    
    except Exception as e:
        logging.error(f"接收前端日志失败: {str(e)}")
        return {"success": False, "message": str(e)}
