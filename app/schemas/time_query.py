"""
时间查询参数相关的Pydantic Schema
用于数据视图时间范围查询和时间维度聚合功能的数据验证
"""

from typing import Optional, Literal, Tuple
from pydantic import BaseModel, Field, validator
from datetime import datetime, timedelta


# 时间范围快捷方式类型
TimeRangeShortcut = Literal["1m", "5m", "15m", "1h", "6h", "24h", "7d", "30d"]

# 时间聚合间隔类型
TimeInterval = Literal["1m", "5m", "15m", "1h", "6h", "1d"]

# 填充策略类型
FillMethod = Literal["null", "previous", "linear", "zero"]


# 时间范围快捷方式到 timedelta 的映射
TIME_RANGE_MAP = {
    "1m": timedelta(minutes=1),
    "5m": timedelta(minutes=5),
    "15m": timedelta(minutes=15),
    "1h": timedelta(hours=1),
    "6h": timedelta(hours=6),
    "24h": timedelta(hours=24),
    "7d": timedelta(days=7),
    "30d": timedelta(days=30),
}


class TimeQueryParams(BaseModel):
    """
    时间查询参数模型
    
    支持两种时间范围指定方式：
    1. 快捷方式：通过 time_range 指定预定义的时间范围（如 "1h", "24h", "7d"）
    2. 精确范围：通过 start_time 和 end_time 指定具体的时间范围
    
    当同时指定时，精确范围优先于快捷方式。
    
    Attributes:
        time_range: 时间范围快捷方式 (1m/5m/15m/1h/6h/24h/7d/30d)
        start_time: 开始时间（ISO 8601 格式）
        end_time: 结束时间（ISO 8601 格式）
        interval: 时间聚合间隔 (1m/5m/15m/1h/6h/1d)
        fill_method: 数据填充策略 (null/previous/linear/zero)
    
    Validates: Requirements 1.1, 1.2, 1.4, 1.5
    """
    
    # 时间范围快捷方式
    time_range: Optional[TimeRangeShortcut] = Field(
        default=None,
        description="时间范围快捷方式: 1m/5m/15m/1h/6h/24h/7d/30d"
    )
    
    # 精确时间范围
    start_time: Optional[datetime] = Field(
        default=None,
        description="开始时间（ISO 8601 格式）"
    )
    end_time: Optional[datetime] = Field(
        default=None,
        description="结束时间（ISO 8601 格式）"
    )
    
    # 时间聚合间隔
    interval: Optional[TimeInterval] = Field(
        default=None,
        description="时间聚合间隔: 1m/5m/15m/1h/6h/1d"
    )
    
    # 填充策略
    fill_method: Optional[FillMethod] = Field(
        default="null",
        description="数据填充策略: null/previous/linear/zero"
    )
    
    @validator('end_time')
    def validate_time_range(cls, v: Optional[datetime], values: dict) -> Optional[datetime]:
        """
        验证时间范围有效性
        
        确保 end_time 大于 start_time，否则抛出 ValueError。
        
        Validates: Requirement 1.4
        """
        if v is not None and values.get('start_time') is not None:
            if v <= values['start_time']:
                raise ValueError('end_time must be greater than start_time')
        return v
    
    def resolve_time_range(self) -> Tuple[Optional[datetime], Optional[datetime]]:
        """
        解析时间范围为具体的开始和结束时间
        
        优先级：
        1. 如果同时指定了 start_time 和 end_time，直接返回
        2. 如果指定了 time_range 快捷方式，计算对应的时间范围
        3. 如果都没有指定，返回 (None, None)
        
        Returns:
            Tuple[Optional[datetime], Optional[datetime]]: (start_time, end_time) 元组
        
        Validates: Requirements 1.1, 1.2
        """
        # 优先使用精确时间范围
        if self.start_time is not None and self.end_time is not None:
            return self.start_time, self.end_time
        
        # 使用时间范围快捷方式
        if self.time_range is not None:
            end = datetime.now()
            delta = TIME_RANGE_MAP[self.time_range]
            start = end - delta
            return start, end
        
        # 没有指定时间范围
        return None, None
    
    def has_time_params(self) -> bool:
        """
        检查是否指定了任何时间参数
        
        Returns:
            bool: 如果指定了 time_range 或 start_time/end_time，返回 True
        """
        return (
            self.time_range is not None or 
            (self.start_time is not None and self.end_time is not None)
        )
    
    def has_aggregation(self) -> bool:
        """
        检查是否需要时间聚合
        
        Returns:
            bool: 如果指定了 interval，返回 True
        """
        return self.interval is not None
    
    class Config:
        """Pydantic 配置"""
        json_schema_extra = {
            "example": {
                "time_range": "24h",
                "interval": "1h",
                "fill_method": "null"
            }
        }


class TimeSeriesDataPoint(BaseModel):
    """
    时间序列数据点模型
    
    用于表示时间聚合查询返回的单个数据点。
    
    Attributes:
        time: 时间戳（时间桶的开始时间）
        其他字段根据查询动态添加
    """
    time: datetime = Field(..., description="时间戳（时间桶开始时间）")
    
    class Config:
        """Pydantic 配置"""
        extra = "allow"  # 允许动态字段


class TimeSeriesResponse(BaseModel):
    """
    时间序列查询响应模型
    
    当查询包含时间参数时，返回此格式的响应。
    
    Attributes:
        time_series: 时间序列数据点数组
        from_cache: 是否来自缓存
        execution_time_ms: 执行时间（毫秒）
        view_info: 数据视图信息
    """
    time_series: list = Field(
        default_factory=list,
        description="时间序列数据点数组"
    )
    from_cache: bool = Field(
        default=False,
        description="是否来自缓存"
    )
    execution_time_ms: Optional[int] = Field(
        default=None,
        description="执行时间（毫秒）"
    )
    view_info: Optional[dict] = Field(
        default=None,
        description="数据视图信息"
    )
    
    class Config:
        """Pydantic 配置"""
        json_schema_extra = {
            "example": {
                "time_series": [
                    {"time": "2026-02-10T00:00:00", "temperature": 25.5, "humidity": 60},
                    {"time": "2026-02-10T01:00:00", "temperature": 26.0, "humidity": 58}
                ],
                "from_cache": False,
                "execution_time_ms": 120,
                "view_info": {"view_code": "device_monitor", "view_name": "设备监控视图"}
            }
        }
