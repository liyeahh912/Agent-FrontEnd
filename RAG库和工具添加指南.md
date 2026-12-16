# RAG库和工具添加指南

## 概述
本文档详细介绍了如何在PowerMind 300系统中添加新的知识库（RAG库）和工具函数。系统采用模块化设计，使得扩展功能变得简单直观。

## 目录
1. [知识库系统架构](#知识库系统架构)
2. [添加新的知识库](#添加新的知识库)
3. [知识库文件格式](#知识库文件格式)
4. [工具系统架构](#工具系统架构)
5. [添加新的工具](#添加新的工具)
6. [工具注册与使用](#工具注册与使用)
7. [配置意图检测](#配置意图检测)
8. [测试新功能](#测试新功能)
9. [最佳实践](#最佳实践)
10. [故障排除](#故障排除)

## 知识库系统架构

### 知识库管理器 (KnowledgePoolManager)
位于 `session_rag_agent/modules/knowledge_pool_manager.py`，负责：
- 加载和管理所有知识库文件
- 提供知识库查询接口
- 支持智能关键词匹配

### 知识库目录结构
```
session_rag_agent/知识池/
├── finance.json                    # 财务知识库
├── hr.json                         # 人力资源知识库
├── market_data.json                # 市场数据知识库
├── tech.json                       # 技术文档知识库
├── trading_strategy.json           # 交易策略知识库
├── settlement.json                 # 结算知识库
└── data_collection_preprocessing.json # 数据采集知识库
```

### 知识库加载流程
1. 系统启动时自动加载 `知识池/` 目录下所有JSON文件
2. 每个文件作为一个独立的知识库
3. 文件名（不含扩展名）作为知识库标识符

## 添加新的知识库

### 步骤1：创建知识库文件
1. 在 `session_rag_agent/知识池/` 目录下创建新的JSON文件
2. 文件名使用英文小写，使用下划线分隔，如：`customer_service.json`

### 步骤2：定义知识库内容
知识库文件采用JSON数组格式，每个元素是一条知识条目：

```json
[
  {
    "content": "客户服务响应时间标准：普通咨询24小时内回复，紧急问题2小时内响应。",
    "metadata": {
      "category": "服务标准",
      "importance": "高",
      "last_updated": "2024-01-15"
    }
  },
  {
    "content": "客户投诉处理流程：1. 接收投诉 2. 分类登记 3. 调查核实 4. 制定方案 5. 执行解决 6. 反馈客户 7. 归档总结。",
    "metadata": {
      "category": "处理流程",
      "importance": "中",
      "last_updated": "2024-01-10"
    }
  },
  {
    "content": "VIP客户专属服务热线：400-888-9999，提供7x24小时专属客服支持。",
    "metadata": {
      "category": "联系方式",
      "importance": "高",
      "last_updated": "2024-01-20"
    }
  }
]
```

### 步骤3：添加知识库描述（可选）
在 `knowledge_pool_manager.py` 的 `_kb_descriptions` 字典中添加描述：

```python
_kb_descriptions = {
    "finance": "财务数据和财务分析知识",
    "hr": "人力资源政策和员工福利",
    "tech": "技术文档和系统使用指南",
    "market_data": "电力市场数据和价格信息",
    "trading_strategy": "交易策略和风险管理",
    "settlement": "结算流程和清算规则",
    "data_collection_preprocessing": "数据采集与预处理方法",
    "customer_service": "客户服务政策和流程"  # 新增
}
```

### 步骤4：配置意图检测关键词
在 `session_rag_agent.py` 的 `_query_knowledge_base` 方法中添加关键词规则：

```python
kb_specific_rules = {
    # ... 现有规则 ...
    "customer_service": {
        "keywords": ["客户", "服务", "投诉", "咨询", "热线", "支持", "客服"],
        "boost_score": 2
    }
}
```

## 知识库文件格式

### 完整示例
```json
[
  {
    "content": "知识条目内容文本，支持中文和英文。",
    "metadata": {
      "category": "分类名称",
      "importance": "高/中/低",
      "last_updated": "YYYY-MM-DD",
      "source": "数据来源",
      "tags": ["标签1", "标签2"],
      "author": "作者或部门"
    }
  },
  {
    "content": "另一条知识内容...",
    "metadata": {
      "category": "另一个分类",
      "importance": "中",
      "last_updated": "2024-01-25"
    }
  }
]
```

### 字段说明
- **content** (必需): 知识内容文本，建议50-500字
- **metadata** (可选): 元数据对象
  - **category**: 知识分类
  - **importance**: 重要性等级（高/中/低）
  - **last_updated**: 最后更新日期
  - **source**: 数据来源
  - **tags**: 标签数组
  - **author**: 作者信息

### 最佳实践
1. **内容质量**: 确保知识准确、完整、清晰
2. **分类合理**: 使用一致的分类体系
3. **更新及时**: 定期更新过时知识
4. **适度拆分**: 复杂知识拆分为多个条目
5. **关键词丰富**: 包含常见查询关键词

## 工具系统架构

### 工具管理器 (ToolManager)
位于 `session_rag_agent/modules/tool_manager.py`，负责：
- 注册和管理所有工具函数
- 提供工具调用接口
- 支持工具描述和参数验证

### 工具池目录结构
```
session_rag_agent/工具池/
├── database_tools.py           # 数据库操作工具
├── visualize_price_trend.py    # 价格趋势可视化
├── visualize_volume_trend.py   # 成交量可视化
└── generate_market_report.py   # 市场报告生成
```

### 工具加载流程
1. 系统启动时扫描 `工具池/` 目录
2. 导入所有Python文件
3. 自动注册使用 `@tool` 装饰器的函数

## 添加新的工具

### 步骤1：创建工具文件
1. 在 `session_rag_agent/工具池/` 目录下创建Python文件
2. 文件名使用英文小写，如：`customer_analysis.py`

### 步骤2：定义工具函数
使用 `@tool` 装饰器注册工具函数：

```python
#!/usr/bin/env python3
"""
客户分析工具模块
提供客户数据分析和报告生成功能
"""

from typing import Dict, Any, List
import json
from datetime import datetime, timedelta

# 导入工具装饰器
try:
    from modules.tool_manager import tool
except ImportError:
    # 回退导入
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(__file__)))
    from modules.tool_manager import tool


@tool
def analyze_customer_satisfaction(time_period: str = "month") -> Dict[str, Any]:
    """
    分析客户满意度数据
    
    Args:
        time_period: 时间周期，可选值：day, week, month, quarter, year
        
    Returns:
        包含满意度分析结果的字典
    """
    # 模拟数据 - 实际项目中替换为真实数据源
    satisfaction_data = {
        "day": {"score": 4.2, "responses": 150, "trend": "stable"},
        "week": {"score": 4.3, "responses": 850, "trend": "improving"},
        "month": {"score": 4.5, "responses": 3200, "trend": "improving"},
        "quarter": {"score": 4.4, "responses": 9500, "trend": "stable"},
        "year": {"score": 4.6, "responses": 38500, "trend": "improving"}
    }
    
    if time_period not in satisfaction_data:
        time_period = "month"
    
    data = satisfaction_data[time_period]
    
    return {
        "success": True,
        "data": {
            "time_period": time_period,
            "satisfaction_score": data["score"],
            "total_responses": data["responses"],
            "trend": data["trend"],
            "interpretation": f"客户满意度评分为{data['score']}/5.0，趋势{data['trend']}。",
            "timestamp": datetime.now().isoformat()
        }
    }


@tool
def generate_customer_report(
    start_date: str,
    end_date: str,
    report_type: str = "summary"
) -> Dict[str, Any]:
    """
    生成客户分析报告
    
    Args:
        start_date: 开始日期，格式：YYYY-MM-DD
        end_date: 结束日期，格式：YYYY-MM-DD
        report_type: 报告类型，可选值：summary, detailed, comparative
        
    Returns:
        包含报告数据的字典
    """
    try:
        # 解析日期
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        
        # 模拟报告数据
        report_data = {
            "report_id": f"cust_rep_{int(datetime.now().timestamp())}",
            "period": f"{start_date} 至 {end_date}",
            "type": report_type,
            "metrics": {
                "new_customers": 1250,
                "retention_rate": 0.85,
                "avg_satisfaction": 4.4,
                "complaint_resolution_time": "2.5天",
                "repeat_purchase_rate": 0.72
            },
            "insights": [
                "客户满意度保持稳定增长趋势",
                "新客户获取成本有所下降",
                "客户投诉响应时间需要进一步优化",
                "高价值客户占比提升至35%"
            ],
            "recommendations": [
                "加强客户服务团队培训",
                "优化投诉处理流程",
                "推出VIP客户专属服务",
                "定期进行客户满意度调研"
            ],
            "generated_at": datetime.now().isoformat()
        }
        
        return {
            "success": True,
            "data": report_data
        }
        
    except ValueError as e:
        return {
            "success": False,
            "error": f"日期格式错误: {str(e)}，请使用YYYY-MM-DD格式"
        }


@tool
def get_customer_segments() -> List[Dict[str, Any]]:
    """
    获取客户细分数据
    
    Returns:
        客户细分列表
    """
    segments = [
        {
            "segment": "VIP客户",
            "percentage": 15,
            "characteristics": ["高消费", "高忠诚度", "高满意度"],
            "revenue_contribution": "45%"
        },
        {
            "segment": "普通客户",
            "percentage": 60,
            "characteristics": ["中等消费", "一般忠诚度", "中等满意度"],
            "revenue_contribution": "40%"
        },
        {
            "segment": "新客户",
            "percentage": 25,
            "characteristics": ["低消费", "低忠诚度", "满意度待观察"],
            "revenue_contribution": "15%"
        }
    ]
    
    return segments


# 工具描述信息（可选）
TOOL_DESCRIPTIONS = {
    "analyze_customer_satisfaction": "分析客户满意度数据和趋势",
    "generate_customer_report": "生成客户分析报告",
    "get_customer_segments": "获取客户细分数据"
}
```

### 步骤3：配置工具激活规则
在 `session_rag_agent.py` 的 `process_query` 方法中添加工具激活逻辑：

```python
# 在 process_query 方法中找到工具激活部分
if "customer_service" in current_loaded:
    # 如果customer_service知识库被激活，提供客户分析工具
    customer_tools = ["analyze_customer_satisfaction", "generate_customer_report", "get_customer_segments"]
    available_tools.extend(customer_tools)
    available_tools = list(set(available_tools))  # 去重
```

## 工具注册与使用

### 工具装饰器详解
`@tool` 装饰器自动完成以下功能：
1. **函数注册**: 将函数注册到工具管理器
2. **参数解析**: 自动提取函数签名和参数说明
3. **错误处理**: 提供统一的错误处理机制
4. **日志记录**: 记录工具调用情况

### 工具函数要求
1. **清晰的文档字符串**: 包含函数说明、参数说明、返回值说明
2. **类型注解**: 使用Python类型注解
3. **返回值标准化**: 返回字典或列表，包含成功状态
4. **错误处理**: 妥善处理异常情况

### 工具调用流程
1. 用户查询触发意图检测
2. 系统确定可用工具
3. 专家LLM决定是否调用工具
4. 工具管理器执行具体工具函数
5. 结果返回给LLM生成最终响应

## 配置意图检测

### 修改意图检测关键词
在 `session_rag_agent.py` 的 `_fallback_keyword_intent_detection` 方法中添加关键词：

```python
def _fallback_keyword_intent_detection(self, query: str) -> List[str]:
    """关键词匹配回退方法"""
    query_lower = query.lower()
    libraries = []

    # ... 现有关键词检测 ...

    # 客户服务相关关键词
    if any(word in query_lower for word in ["客户", "服务", "投诉", "咨询", "热线", "客服", "满意度"]):
        libraries.append("customer_service")

    # 去重
    libraries = list(set(libraries))

    print(f"🎯 关键词回退意图检测: 查询='{query}' -> 激活库={libraries}")
    return libraries
```

### 配置LLM意图检测提示词
如果需要更精确的意图检测，可以修改 `intent_detector.py` 中的提示词模板，添加新的知识库选项。

## 测试新功能

### 测试步骤
1. **重启系统**: 停止并重新启动所有服务
2. **验证知识库加载**: 检查启动日志是否显示新知识库
3. **验证工具加载**: 检查启动日志是否显示新工具
4. **功能测试**: 使用相关查询测试新功能

### 测试命令
```bash
# 测试知识库查询
curl -X POST http://localhost:8003/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "客户服务热线是多少？", "session_id": "test"}'

# 测试工具调用
curl -X POST http://localhost:8003/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "分析一下最近一个月的客户满意度", "session_id": "test"}'
```

### 查看日志
- **后端日志**: 查看API服务器CMD窗口
- **前端日志**: 浏览器开发者工具控制台
- **系统状态**: 访问 http://localhost:8003/api/system-status

## 最佳实践

### 知识库设计
1. **主题聚焦**: 每个知识库专注于一个主题领域
2. **内容结构化**: 使用一致的格式和分类
3. **定期更新**: 建立知识更新机制
4. **质量审核**: 确保知识准确性和实用性

### 工具设计
1. **功能单一**: 每个工具完成一个明确的功能
2. **接口清晰**: 提供清晰的参数和返回值
3. **错误友好**: 返回有意义的错误信息
4. **性能优化**: 避免长时间运行的操作

### 集成测试
1. **单元测试**: 为每个工具编写测试用例
2. **集成测试**: 测试知识库和工具的协同工作
3. **性能测试**: 确保系统响应速度
4. **用户测试**: 收集实际用户反馈

## 故障排除

### 常见问题

#### 问题1：知识库未加载
**症状**: 系统启动时未显示新知识库
**解决方案**:
1. 检查JSON文件格式是否正确
2. 确认文件在 `知识池/` 目录下
3. 查看启动日志中的错误信息
4. 重启系统

#### 问题2：工具未注册
**症状**: 工具函数未出现在可用工具列表中
**解决方案**:
1. 检查 `@tool` 装饰器是否正确导入
2. 确认函数有清晰的文档字符串
3. 查看工具管理器加载日志
4. 检查Python导入路径

#### 问题3：意图检测不准确
**症状**: 相关查询未激活正确的知识库
**解决方案**:
1. 检查关键词配置
2. 优化意图检测提示词
3. 增加训练数据
4. 调整匹配阈值

#### 问题4：工具调用失败
**症状**: 工具执行时出现错误
**解决方案**:
1. 检查工具函数逻辑
2. 验证参数类型和格式
3. 查看错误日志
4. 添加异常处理

### 调试技巧
1. **启用详细日志**: 修改日志级别为DEBUG
2. **使用测试脚本**: 创建独立的测试脚本
3. **逐步验证**: 从简单功能开始测试
4. **对比分析**: 与现有功能对比调试

## 总结
通过本文档的指导，您可以轻松地为PowerMind 300系统添加新的知识库和工具。系统的模块化设计使得扩展功能变得简单而灵活。记住遵循最佳实践，进行充分测试，确保新功能的稳定性和实用性。

如有问题，请参考现有功能的实现，或联系系统维护人员获取支持。
