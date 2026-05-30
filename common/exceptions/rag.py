"""common.exceptions.rag — RAG检索异常类。

用于表示检索增强生成（RAG）过程中的错误，如向量检索失败、文档嵌入异常等。
"""

from common.exceptions.base import QualityPlatformException


class RAGException(QualityPlatformException):
    """RAG检索异常类。

    用于表示检索增强生成过程中产生的错误，如向量数据库查询失败、嵌入生成异常等。
    """
    pass
