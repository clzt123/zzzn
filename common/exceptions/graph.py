"""common.exceptions.graph — 图谱查询异常类。

用于表示Neo4j或其它图数据库查询过程中的错误，如Cypher语法错误、查询超时等。
"""

from common.exceptions.base import QualityPlatformException


class GraphQueryException(QualityPlatformException):
    """图谱查询异常类。

    用于表示图数据库（Neo4j）查询过程中产生的错误，如语法错误、连接超时等。
    """
    pass
