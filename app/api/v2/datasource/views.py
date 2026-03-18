"""
数据源管理 API 视图
"""

import uuid
import time
from datetime import datetime
from typing import Optional, List
import httpx
from fastapi import APIRouter, Query, Request, HTTPException

from app.models.datasource import Datasource
from app.core.response_formatter_v2 import create_formatter
from .schemas import (
    DatasourceCreate,
    DatasourceUpdate,
    DatasourceResponse,
    TableInfo,
    TreeNodeInfo,
    TestConnectionResult,
)

router = APIRouter(prefix="/datasources", tags=["数据源管理"])


class TDengineRESTClient:
    """TDengine REST API 客户端（纯 HTTP 实现，无需 taosrest 依赖）"""

    def __init__(self, host: str, port: int, username: str, password: str, database: str = None, timeout: int = 10):
        self.base_url = f"http://{host}:{port}"
        self.auth = (username, password)
        self.database = database
        self.timeout = timeout

    def execute(self, sql: str, database: str = None) -> dict:
        """执行 SQL 并返回结果"""
        db = database or self.database
        url = f"{self.base_url}/rest/sql"
        if db:
            url = f"{self.base_url}/rest/sql/{db}"

        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(url, content=sql, auth=self.auth)
            response.raise_for_status()
            return response.json()

    def fetchall(self, sql: str, database: str = None) -> List[list]:
        """执行查询并返回所有行"""
        result = self.execute(sql, database)
        return result.get("data", [])


def generate_datasource_code() -> str:
    """生成数据源编码"""
    return f"ds_{uuid.uuid4().hex[:16]}"


@router.get("", summary="获取数据源列表")
async def get_datasources(
    request: Request,
    datasource_type: Optional[str] = Query(None, description="数据源类型"),
    is_active: Optional[bool] = Query(None, description="是否激活"),
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
):
    """获取数据源列表"""
    formatter = create_formatter(request)

    try:
        query = Datasource.all()

        if datasource_type:
            query = query.filter(datasource_type=datasource_type)
        if is_active is not None:
            query = query.filter(is_active=is_active)
        if keyword:
            query = query.filter(name__icontains=keyword)

        total = await query.count()
        items = await query.order_by("order_num", "id").offset((page - 1) * page_size).limit(page_size)

        data = []
        for item in items:
            # 隐藏密码
            config = dict(item.connection_config) if item.connection_config else {}
            if "password" in config:
                config["password"] = "******" if config["password"] else ""

            data.append(
                {
                    "id": item.id,
                    "datasource_code": item.datasource_code,
                    "name": item.name,
                    "datasource_type": item.datasource_type,
                    "connection_config": config,
                    "status": item.status,
                    "last_connected_at": item.last_connected_at.isoformat() if item.last_connected_at else None,
                    "last_error": item.last_error,
                    "description": item.description,
                    "is_active": item.is_active,
                    "order_num": item.order_num,
                    "created_at": item.created_at.isoformat() if item.created_at else None,
                    "updated_at": item.updated_at.isoformat() if item.updated_at else None,
                }
            )

        return formatter.paginated_success(data, total, page, page_size)
    except Exception as e:
        import traceback

        traceback.print_exc()
        return formatter.error(str(e), code=500)


@router.get("/{datasource_code}", summary="获取数据源详情")
async def get_datasource(request: Request, datasource_code: str):
    """获取数据源详情"""
    formatter = create_formatter(request)

    try:
        item = await Datasource.filter(datasource_code=datasource_code).first()
        if not item:
            return formatter.not_found("数据源不存在")

        config = dict(item.connection_config) if item.connection_config else {}
        if "password" in config:
            config["password"] = "******" if config["password"] else ""

        data = {
            "id": item.id,
            "datasource_code": item.datasource_code,
            "name": item.name,
            "datasource_type": item.datasource_type,
            "connection_config": config,
            "status": item.status,
            "last_connected_at": item.last_connected_at.isoformat() if item.last_connected_at else None,
            "last_error": item.last_error,
            "description": item.description,
            "is_active": item.is_active,
            "order_num": item.order_num,
            "created_at": item.created_at.isoformat() if item.created_at else None,
            "updated_at": item.updated_at.isoformat() if item.updated_at else None,
        }

        return formatter.success(data)
    except Exception as e:
        import traceback

        traceback.print_exc()
        return formatter.error(str(e), code=500)


@router.post("", summary="创建数据源")
async def create_datasource(request: Request, data: DatasourceCreate):
    """创建数据源"""
    formatter = create_formatter(request)

    try:
        # 生成数据源编码
        datasource_code = generate_datasource_code()

        # 兼容 Pydantic v1 和 v2
        if hasattr(data.connection_config, "model_dump"):
            config_dict = data.connection_config.model_dump()
        else:
            config_dict = data.connection_config.dict()

        item = await Datasource.create(
            datasource_code=datasource_code,
            name=data.name,
            datasource_type=data.datasource_type,
            connection_config=config_dict,
            description=data.description,
            is_active=data.is_active,
            order_num=data.order_num,
        )

        return formatter.created(
            {
                "id": item.id,
                "datasource_code": item.datasource_code,
                "name": item.name,
            },
            message="创建成功",
        )
    except Exception as e:
        import traceback

        traceback.print_exc()
        return formatter.error(str(e), code=500)


@router.put("/{datasource_code}", summary="更新数据源")
async def update_datasource(request: Request, datasource_code: str, data: DatasourceUpdate):
    """更新数据源"""
    formatter = create_formatter(request)

    try:
        item = await Datasource.filter(datasource_code=datasource_code).first()
        if not item:
            return formatter.not_found("数据源不存在")

        # 兼容 Pydantic v1 和 v2
        if hasattr(data, "model_dump"):
            update_data = data.model_dump(exclude_unset=True)
        else:
            update_data = data.dict(exclude_unset=True)

        if "connection_config" in update_data and update_data["connection_config"]:
            # 如果密码是 ****** 则保留原密码
            new_config = update_data["connection_config"]
            # 如果是 Pydantic 模型，转换为字典
            if hasattr(new_config, "model_dump"):
                new_config = new_config.model_dump()
            elif hasattr(new_config, "dict"):
                new_config = new_config.dict()

            if isinstance(new_config, dict) and new_config.get("password") == "******":
                old_config = item.connection_config or {}
                new_config["password"] = old_config.get("password", "")
            update_data["connection_config"] = new_config

        await Datasource.filter(datasource_code=datasource_code).update(**update_data)

        return formatter.success({"datasource_code": datasource_code}, message="更新成功")
    except Exception as e:
        import traceback

        traceback.print_exc()
        return formatter.error(str(e), code=500)


@router.delete("/{datasource_code}", summary="删除数据源")
async def delete_datasource(request: Request, datasource_code: str):
    """删除数据源"""
    formatter = create_formatter(request)

    try:
        item = await Datasource.filter(datasource_code=datasource_code).first()
        if not item:
            return formatter.not_found("数据源不存在")

        await item.delete()

        return formatter.success(None, message="删除成功")
    except Exception as e:
        return formatter.error(str(e), code=500)


@router.post("/{datasource_code}/test", summary="测试数据源连接")
async def test_connection(request: Request, datasource_code: str):
    """测试数据源连接"""
    formatter = create_formatter(request)

    try:
        item = await Datasource.filter(datasource_code=datasource_code).first()
        if not item:
            return formatter.not_found("数据源不存在")

        config = item.connection_config or {}
        ds_type = item.datasource_type

        start_time = time.time()
        success = False
        message = ""

        try:
            if ds_type == "postgresql":
                import asyncpg

                conn = await asyncpg.connect(
                    host=config.get("host", "localhost"),
                    port=config.get("port", 5432),
                    user=config.get("username", "postgres"),
                    password=config.get("password", ""),
                    database=config.get("database", "postgres"),
                    timeout=10,
                )
                await conn.execute("SELECT 1")
                await conn.close()
                success = True
                message = "连接成功"

            elif ds_type == "tdengine":
                client = TDengineRESTClient(
                    host=config.get("host", "localhost"),
                    port=config.get("port", 6041),
                    username=config.get("username", "root"),
                    password=config.get("password", "taosdata"),
                    database=config.get("database"),
                    timeout=10,
                )
                client.execute("SELECT SERVER_VERSION()")
                success = True
                message = "连接成功"

            elif ds_type == "redis":
                import redis

                r = redis.Redis(
                    host=config.get("host", "localhost"),
                    port=config.get("port", 6379),
                    db=int(config.get("database", 0)),
                    password=config.get("password") or None,
                    socket_timeout=10,
                )
                r.ping()
                r.close()
                success = True
                message = "连接成功"

            elif ds_type == "mysql":
                import aiomysql

                conn = await aiomysql.connect(
                    host=config.get("host", "localhost"),
                    port=config.get("port", 3306),
                    user=config.get("username", "root"),
                    password=config.get("password", ""),
                    db=config.get("database", ""),
                    connect_timeout=10,
                )
                async with conn.cursor() as cursor:
                    await cursor.execute("SELECT 1")
                conn.close()
                success = True
                message = "连接成功"

            else:
                message = f"暂不支持测试 {ds_type} 类型的数据源"

        except Exception as e:
            message = f"连接失败: {str(e)}"

        latency_ms = (time.time() - start_time) * 1000

        # 更新数据源状态
        update_data = {
            "status": "connected" if success else "error",
            "last_error": None if success else message,
        }
        if success:
            update_data["last_connected_at"] = datetime.now()

        await Datasource.filter(datasource_code=datasource_code).update(**update_data)

        return formatter.success({"success": success, "message": message, "latency_ms": round(latency_ms, 2)})
    except Exception as e:
        return formatter.error(str(e), code=500)


@router.get("/{datasource_code}/tree", summary="获取数据源树结构")
async def get_datasource_tree(
    request: Request,
    datasource_code: str,
    parent_key: Optional[str] = Query(None, description="父节点key，用于懒加载"),
    parent_type: Optional[str] = Query(None, description="父节点类型"),
):
    """
    获取数据源的树结构（支持懒加载）

    - TDengine: 数据源 -> 超级表 -> 子表
    - PostgreSQL/MySQL: 数据源 -> Schema -> 表
    - Redis: 数据源 -> 数据库 -> Keys
    """
    formatter = create_formatter(request)

    try:
        item = await Datasource.filter(datasource_code=datasource_code).first()
        if not item:
            return formatter.not_found("数据源不存在")

        config = item.connection_config or {}
        ds_type = item.datasource_type
        children = []

        try:
            if ds_type == "tdengine":
                children = await _get_tdengine_tree(config, parent_key, parent_type)
            elif ds_type == "postgresql":
                children = await _get_postgresql_tree(config, parent_key, parent_type)
            elif ds_type == "mysql":
                children = await _get_mysql_tree(config, parent_key, parent_type)
            else:
                children = []
        except Exception as e:
            import traceback

            traceback.print_exc()
            # 连接失败时返回空数组，而不是报错
            # 更新数据源状态为错误
            await Datasource.filter(datasource_code=datasource_code).update(
                status="error", last_error=f"获取树结构失败: {str(e)}"
            )
            return formatter.success([])  # 返回空数组而不是错误

        return formatter.success(children)
    except Exception as e:
        import traceback

        traceback.print_exc()
        return formatter.error(str(e), code=500)


async def _get_tdengine_tree(config: dict, parent_key: Optional[str], parent_type: Optional[str]) -> List[dict]:
    """获取 TDengine 树结构"""
    client = TDengineRESTClient(
        host=config.get("host", "localhost"),
        port=config.get("port", 6041),
        username=config.get("username", "root"),
        password=config.get("password", "taosdata"),
        database=config.get("database"),
        timeout=10,
    )

    if not parent_key or parent_type == "datasource":
        # 获取所有超级表
        rows = client.fetchall("SHOW STABLES")
        children = []
        for row in rows:
            stable_name = row[0]
            children.append(
                {
                    "key": f"stable_{stable_name}",
                    "label": stable_name,
                    "type": "stable",
                    "is_leaf": False,
                    "extra": {"table_name": stable_name},
                }
            )
        return children

    elif parent_type == "stable":
        # 获取超级表下的子表
        stable_name = parent_key.replace("stable_", "")
        rows = client.fetchall(f"SELECT TBNAME FROM `{stable_name}` LIMIT 1000")
        children = []
        for row in rows:
            table_name = row[0]
            children.append(
                {
                    "key": f"table_{table_name}",
                    "label": table_name,
                    "type": "table",
                    "is_leaf": True,
                    "extra": {"table_name": table_name, "stable_name": stable_name},
                }
            )
        return children

    return []


async def _get_postgresql_tree(config: dict, parent_key: Optional[str], parent_type: Optional[str]) -> List[dict]:
    """获取 PostgreSQL 树结构"""
    import asyncpg

    conn = await asyncpg.connect(
        host=config.get("host", "localhost"),
        port=config.get("port", 5432),
        user=config.get("username", "postgres"),
        password=config.get("password", ""),
        database=config.get("database", "postgres"),
        timeout=10,
    )

    try:
        if not parent_key or parent_type == "datasource":
            # 获取所有 schema
            rows = await conn.fetch("""
                SELECT schema_name FROM information_schema.schemata 
                WHERE schema_name NOT IN ('pg_catalog', 'information_schema', 'pg_toast')
                ORDER BY schema_name
            """)
            children = []
            for row in rows:
                schema_name = row["schema_name"]
                children.append(
                    {
                        "key": f"schema_{schema_name}",
                        "label": schema_name,
                        "type": "schema",
                        "is_leaf": False,
                        "extra": {"schema_name": schema_name},
                    }
                )
            return children

        elif parent_type == "schema":
            # 获取 schema 下的表
            schema_name = parent_key.replace("schema_", "")
            rows = await conn.fetch(
                """
                SELECT table_name, table_type 
                FROM information_schema.tables 
                WHERE table_schema = $1
                ORDER BY table_name
            """,
                schema_name,
            )
            children = []
            for row in rows:
                table_name = row["table_name"]
                table_type = row["table_type"]
                children.append(
                    {
                        "key": f"table_{schema_name}.{table_name}",
                        "label": table_name,
                        "type": "table",
                        "is_leaf": True,
                        "extra": {"schema_name": schema_name, "table_name": table_name, "table_type": table_type},
                    }
                )
            return children

        return []
    finally:
        await conn.close()


async def _get_mysql_tree(config: dict, parent_key: Optional[str], parent_type: Optional[str]) -> List[dict]:
    """获取 MySQL 树结构"""
    import aiomysql

    conn = await aiomysql.connect(
        host=config.get("host", "localhost"),
        port=config.get("port", 3306),
        user=config.get("username", "root"),
        password=config.get("password", ""),
        db=config.get("database", ""),
        connect_timeout=10,
    )

    try:
        async with conn.cursor() as cursor:
            if not parent_key or parent_type == "datasource":
                # 获取所有表
                await cursor.execute("SHOW TABLES")
                rows = await cursor.fetchall()
                children = []
                for row in rows:
                    table_name = row[0]
                    children.append(
                        {
                            "key": f"table_{table_name}",
                            "label": table_name,
                            "type": "table",
                            "is_leaf": True,
                            "extra": {"table_name": table_name},
                        }
                    )
                return children

        return []
    finally:
        conn.close()


@router.get("/{datasource_code}/tables", summary="获取数据源表列表")
async def get_tables(
    request: Request,
    datasource_code: str,
    schema_name: Optional[str] = Query(None, description="Schema名称"),
):
    """获取数据源的表列表"""
    formatter = create_formatter(request)

    try:
        item = await Datasource.filter(datasource_code=datasource_code).first()
        if not item:
            return formatter.not_found("数据源不存在")

        config = item.connection_config or {}
        ds_type = item.datasource_type
        tables = []

        try:
            if ds_type == "postgresql":
                import asyncpg

                conn = await asyncpg.connect(
                    host=config.get("host", "localhost"),
                    port=config.get("port", 5432),
                    user=config.get("username", "postgres"),
                    password=config.get("password", ""),
                    database=config.get("database", "postgres"),
                    timeout=10,
                )

                schema = schema_name or "public"
                rows = await conn.fetch(
                    """
                    SELECT 
                        t.table_name,
                        t.table_type,
                        pg_catalog.obj_description(c.oid, 'pg_class') as comment,
                        (SELECT reltuples::bigint FROM pg_class WHERE relname = t.table_name) as rows
                    FROM information_schema.tables t
                    LEFT JOIN pg_class c ON c.relname = t.table_name
                    WHERE t.table_schema = $1
                    ORDER BY t.table_name
                """,
                    schema,
                )

                for row in rows:
                    tables.append(
                        {
                            "name": row["table_name"],
                            "type": row["table_type"],
                            "rows": row["rows"] or 0,
                            "comment": row["comment"] or "",
                        }
                    )

                await conn.close()

            elif ds_type == "tdengine":
                client = TDengineRESTClient(
                    host=config.get("host", "localhost"),
                    port=config.get("port", 6041),
                    username=config.get("username", "root"),
                    password=config.get("password", "taosdata"),
                    database=config.get("database"),
                    timeout=10,
                )

                # 获取超级表
                rows = client.fetchall("SHOW STABLES")
                for row in rows:
                    tables.append(
                        {"name": row[0], "type": "STABLE", "rows": row[4] if len(row) > 4 else 0, "comment": ""}
                    )

        except Exception as e:
            import traceback

            traceback.print_exc()
            # 连接失败时更新数据源状态，但返回空数组而不是报错
            await Datasource.filter(datasource_code=datasource_code).update(
                status="error", last_error=f"获取表列表失败: {str(e)}"
            )
            # 返回空数组，让前端显示"暂无数据"
            return formatter.success([])

        return formatter.success(tables)
    except Exception as e:
        import traceback

        traceback.print_exc()
        return formatter.error(str(e), code=500)


@router.get("/{datasource_code}/tables/{table_name}/columns", summary="获取表结构")
async def get_table_columns(
    request: Request,
    datasource_code: str,
    table_name: str,
    schema_name: Optional[str] = Query("public", description="Schema名称"),
):
    """获取表的列信息"""
    formatter = create_formatter(request)

    try:
        item = await Datasource.filter(datasource_code=datasource_code).first()
        if not item:
            return formatter.not_found("数据源不存在")

        config = item.connection_config or {}
        ds_type = item.datasource_type
        columns = []

        try:
            if ds_type == "postgresql":
                import asyncpg

                conn = await asyncpg.connect(
                    host=config.get("host", "localhost"),
                    port=config.get("port", 5432),
                    user=config.get("username", "postgres"),
                    password=config.get("password", ""),
                    database=config.get("database", "postgres"),
                    timeout=10,
                )

                rows = await conn.fetch(
                    """
                    SELECT 
                        c.column_name,
                        c.data_type,
                        c.character_maximum_length,
                        c.numeric_precision,
                        c.numeric_scale,
                        c.is_nullable,
                        c.column_default,
                        pgd.description as comment
                    FROM information_schema.columns c
                    LEFT JOIN pg_catalog.pg_statio_all_tables st 
                        ON st.schemaname = c.table_schema AND st.relname = c.table_name
                    LEFT JOIN pg_catalog.pg_description pgd 
                        ON pgd.objoid = st.relid AND pgd.objsubid = c.ordinal_position
                    WHERE c.table_schema = $1 AND c.table_name = $2
                    ORDER BY c.ordinal_position
                """,
                    schema_name,
                    table_name,
                )

                for row in rows:
                    data_type = row["data_type"]
                    if row["character_maximum_length"]:
                        data_type = f"{data_type}({row['character_maximum_length']})"
                    elif row["numeric_precision"]:
                        if row["numeric_scale"]:
                            data_type = f"{data_type}({row['numeric_precision']},{row['numeric_scale']})"
                        else:
                            data_type = f"{data_type}({row['numeric_precision']})"

                    columns.append(
                        {
                            "name": row["column_name"],
                            "type": data_type,
                            "nullable": row["is_nullable"] == "YES",
                            "default": row["column_default"],
                            "comment": row["comment"] or "",
                            "is_tag": False,
                        }
                    )

                await conn.close()

            elif ds_type == "tdengine":
                client = TDengineRESTClient(
                    host=config.get("host", "localhost"),
                    port=config.get("port", 6041),
                    username=config.get("username", "root"),
                    password=config.get("password", "taosdata"),
                    database=config.get("database"),
                    timeout=10,
                )

                # 获取表结构
                rows = client.fetchall(f"DESCRIBE `{table_name}`")
                for row in rows:
                    columns.append(
                        {
                            "name": row[0],
                            "type": row[1],
                            "length": row[2] if len(row) > 2 else None,
                            "nullable": True,
                            "default": None,
                            "comment": row[3] if len(row) > 3 else "",
                            "is_tag": row[3] == "TAG" if len(row) > 3 else False,
                        }
                    )

            elif ds_type == "mysql":
                import aiomysql

                conn = await aiomysql.connect(
                    host=config.get("host", "localhost"),
                    port=config.get("port", 3306),
                    user=config.get("username", "root"),
                    password=config.get("password", ""),
                    db=config.get("database", ""),
                    connect_timeout=10,
                )

                async with conn.cursor() as cursor:
                    await cursor.execute(f"DESCRIBE `{table_name}`")
                    rows = await cursor.fetchall()
                    for row in rows:
                        columns.append(
                            {
                                "name": row[0],
                                "type": row[1],
                                "nullable": row[2] == "YES",
                                "default": row[4],
                                "comment": "",
                                "is_tag": False,
                            }
                        )

                conn.close()

        except Exception as e:
            import traceback

            traceback.print_exc()
            return formatter.error(f"获取表结构失败: {str(e)}", code=500)

        return formatter.success(columns)
    except Exception as e:
        import traceback

        traceback.print_exc()
        return formatter.error(str(e), code=500)


@router.get("/{datasource_code}/stables/{stable_name}/subtables", summary="获取超级表的子表列表")
async def get_subtables(
    request: Request,
    datasource_code: str,
    stable_name: str,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
):
    """获取 TDengine 超级表的子表列表"""
    formatter = create_formatter(request)

    try:
        item = await Datasource.filter(datasource_code=datasource_code).first()
        if not item:
            return formatter.not_found("数据源不存在")

        if item.datasource_type != "tdengine":
            return formatter.error("此接口仅支持 TDengine 数据源", code=400)

        config = item.connection_config or {}
        subtables = []
        total = 0

        try:
            client = TDengineRESTClient(
                host=config.get("host", "localhost"),
                port=config.get("port", 6041),
                username=config.get("username", "root"),
                password=config.get("password", "taosdata"),
                database=config.get("database"),
                timeout=10,
            )

            # 获取子表总数
            count_result = client.fetchall(f"SELECT COUNT(*) FROM (SELECT DISTINCT TBNAME FROM `{stable_name}`)")
            total = count_result[0][0] if count_result else 0

            # 获取子表列表（分页）
            offset = (page - 1) * page_size
            rows = client.fetchall(f"SELECT DISTINCT TBNAME FROM `{stable_name}` LIMIT {page_size} OFFSET {offset}")

            for row in rows:
                subtables.append({"name": row[0], "stable_name": stable_name})

        except Exception as e:
            import traceback

            traceback.print_exc()
            return formatter.error(f"获取子表列表失败: {str(e)}", code=500)

        return formatter.paginated_success(subtables, total, page, page_size)
    except Exception as e:
        import traceback

        traceback.print_exc()
        return formatter.error(str(e), code=500)


@router.get("/{datasource_code}/stables/{stable_name}/schema", summary="获取超级表结构")
async def get_stable_schema(
    request: Request,
    datasource_code: str,
    stable_name: str,
):
    """获取 TDengine 超级表的列和 TAG 信息"""
    formatter = create_formatter(request)

    try:
        item = await Datasource.filter(datasource_code=datasource_code).first()
        if not item:
            return formatter.not_found("数据源不存在")

        if item.datasource_type != "tdengine":
            return formatter.error("此接口仅支持 TDengine 数据源", code=400)

        config = item.connection_config or {}
        columns = []
        tags = []

        try:
            client = TDengineRESTClient(
                host=config.get("host", "localhost"),
                port=config.get("port", 6041),
                username=config.get("username", "root"),
                password=config.get("password", "taosdata"),
                database=config.get("database"),
                timeout=10,
            )

            # 获取超级表结构
            rows = client.fetchall(f"DESCRIBE `{stable_name}`")

            for row in rows:
                col_info = {
                    "name": row[0],
                    "type": row[1],
                    "length": row[2] if len(row) > 2 else None,
                    "note": row[3] if len(row) > 3 else "",
                }

                # 判断是否为 TAG
                if len(row) > 3 and row[3] == "TAG":
                    tags.append(col_info)
                else:
                    columns.append(col_info)

        except Exception as e:
            import traceback

            traceback.print_exc()
            return formatter.error(f"获取超级表结构失败: {str(e)}", code=500)

        return formatter.success({"stable_name": stable_name, "columns": columns, "tags": tags})
    except Exception as e:
        import traceback

        traceback.print_exc()
        return formatter.error(str(e), code=500)


def update_env_file(updates: dict) -> bool:
    """更新.env文件"""
    import os
    from pathlib import Path

    # 获取当前环境的.env文件路径
    env = os.getenv("APP_ENV", "dev")
    base_dir = Path(__file__).parent.parent.parent.parent  # app目录

    if env == "dev":
        env_file = base_dir / ".env.dev"
    else:
        env_file = base_dir / ".env.prod"

    # 如果指定的环境文件不存在，回退到默认的.env文件
    if not env_file.exists():
        env_file = base_dir / ".env"

    try:
        # 读取现有内容
        lines = []
        existing_keys = set()

        if env_file.exists():
            with open(env_file, "r", encoding="utf-8") as f:
                lines = f.readlines()

        # 处理每一行，更新存在的key
        updated_lines = []
        for line in lines:
            stripped = line.strip()

            # 保留注释和空行
            if not stripped or stripped.startswith("#") or stripped.startswith("//"):
                updated_lines.append(line)
                continue

            # 检查是否是我们要更新的key
            if "=" in stripped:
                key = stripped.split("=", 1)[0].strip()
                if key in updates:
                    new_value = updates[key]
                    updated_lines.append(f"{key}={new_value}\n")
                    existing_keys.add(key)
                    continue

            updated_lines.append(line)

        # 添加新的配置项（如果不存在）
        for key, value in updates.items():
            if key not in existing_keys:
                updated_lines.append(f"{key}={value}\n")

        # 写回文件
        with open(env_file, "w", encoding="utf-8") as f:
            f.writelines(updated_lines)

        return True

    except Exception as e:
        import traceback

        traceback.print_exc()
        return False


@router.post("/{datasource_code}/sync-to-env", summary="同步数据源配置到环境变量")
async def sync_datasource_to_env(
    request: Request,
    datasource_code: str,
):
    """将数据源配置同步到.env文件（仅支持TDengine和Redis）"""
    formatter = create_formatter(request)

    try:
        item = await Datasource.filter(datasource_code=datasource_code).first()
        if not item:
            return formatter.not_found("数据源不存在")

        if item.datasource_type not in ["tdengine", "redis"]:
            return formatter.error("仅支持同步TDengine和Redis数据源", code=400)

        config = item.connection_config or {}

        # 构建环境变量更新
        updates = {}
        if item.datasource_type == "tdengine":
            updates["TDENGINE_HOST"] = config.get("host", "localhost")
            updates["TDENGINE_PORT"] = str(config.get("port", 6041))
            updates["TDENGINE_USER"] = config.get("username", "root")
            if config.get("password"):
                updates["TDENGINE_PASSWORD"] = config["password"]
            updates["TDENGINE_DATABASE"] = config.get("database", "test_db")
        elif item.datasource_type == "redis":
            updates["REDIS_HOST"] = config.get("host", "localhost")
            updates["REDIS_PORT"] = str(config.get("port", 6379))
            if config.get("password"):
                updates["REDIS_PASSWORD"] = config["password"]
            updates["REDIS_DB"] = str(config.get("database", 0))

        # 更新.env文件
        success = update_env_file(updates)

        if success:
            # 同步更新当前进程的环境变量
            import os

            for key, value in updates.items():
                os.environ[key] = value

            return formatter.success(
                data={"updated_keys": list(updates.keys())},
                message="配置已同步到环境变量文件。注意：部分配置需要重启服务才能生效。",
            )
        else:
            return formatter.error("同步配置文件失败", code=500)

    except Exception as e:
        import traceback

        traceback.print_exc()
        return formatter.error(f"同步失败: {str(e)}", code=500)
