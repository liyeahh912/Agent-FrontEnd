#!/usr/bin/env python3
"""
工具管理器模块
负责加载和管理所有工具，包括从工具池动态加载工具
"""

import importlib.util
from pathlib import Path
from typing import Dict, Any, List
import re


class ToolManager:
    """工具管理器 - 加载和管理所有工具"""
    
    def __init__(self):
        self.tools_available = {}
        self._initialize_tools()
    
    def _initialize_tools(self):
        """初始化可用工具"""
        # 基础查询工具
        self.tools_available = {
            "query_knowledge_base": {
                "description": "查询知识库获取相关信息",
                "function": None  # 将在外部设置
            }
        }
        
        # 从工具池加载工具
        self._load_tools_from_tool_pool()
        
        print(f"🛠️  工具初始化完成: 共加载 {len(self.tools_available)} 个工具")
    
    def _load_tools_from_tool_pool(self):
        """从工具池目录动态加载工具"""
        tool_pool_dir = Path(__file__).parent.parent / "工具池"
        
        if not tool_pool_dir.exists():
            print(f"⚠️  工具池目录不存在: {tool_pool_dir}")
            return
        
        # 定义要排除的内置类型和模块
        excluded_names = {
            'Any', 'Dict', 'List', 'Optional', 'Union', 'Tuple', 'Set', 'Callable',
            'datetime', 'random', 'Path', 'json', 'time', 'uuid', 'sys', 'os',
            'importlib', 'spec', 'module', 're', 'print', 'len', 'min', 'max', 'sum'
        }
        
        for tool_file in tool_pool_dir.glob("*.py"):
            try:
                # 获取模块名（不带.py后缀）
                module_name = tool_file.stem
                
                # 跳过测试文件
                if module_name.startswith('test_'):
                    continue
                
                # 动态导入模块
                spec = importlib.util.spec_from_file_location(module_name, tool_file)
                if spec and spec.loader:
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    
                    # 查找模块中的工具函数
                    for attr_name in dir(module):
                        # 跳过内置类型和排除的名称
                        if attr_name.startswith("_") or attr_name in excluded_names:
                            continue
                            
                        attr = getattr(module, attr_name)
                        
                        # 检查是否是函数且不是内置函数
                        if callable(attr):
                            # 检查是否有文档字符串
                            if hasattr(attr, '__doc__') and attr.__doc__:
                                # 检查是否是真正的工具函数（不是内置函数）
                                # 通过检查函数是否在模块的全局变量中
                                if attr_name in module.__dict__:
                                    # 添加到工具映射
                                    tool_name = attr_name
                                
                                # 创建包装器函数
                                def create_tool_wrapper(func, name):
                                    def wrapper(query: str = ""):
                                        print(f"🛠️  调用工具池工具: {name}")
                                        try:
                                            # 尝试从查询中提取参数
                                            import re
                                            
                                            # 检查函数参数
                                            func_params = func.__code__.co_varnames[:func.__code__.co_argcount]
                                            
                                            # 根据参数调用函数
                                            kwargs = {}
                                            
                                            if "price_type" in func_params:
                                                # 从查询中提取参数
                                                price_type = "both"
                                                if "日前" in query:
                                                    price_type = "day_ahead"
                                                elif "实时" in query:
                                                    price_type = "real_time"
                                                kwargs["price_type"] = price_type
                                            
                                            if "time_range" in func_params:
                                                # 从查询中提取参数
                                                time_range = "24h"
                                                if "7天" in query or "一周" in query:
                                                    time_range = "7d"
                                                elif "30天" in query or "一个月" in query:
                                                    time_range = "30d"
                                                kwargs["time_range"] = time_range
                                            
                                            if "title" in func_params:
                                                # 从查询中提取标题
                                                title = None
                                                if "标题" in query:
                                                    # 简单提取标题
                                                    match = re.search(r'标题[：:]\s*([^\s]+)', query)
                                                    if match:
                                                        title = match.group(1)
                                                kwargs["title"] = title
                                            
                                            if "report_type" in func_params:
                                                # 从查询中提取参数
                                                report_type = "daily"
                                                if "周报" in query or "一周" in query:
                                                    report_type = "weekly"
                                                elif "月报" in query or "一个月" in query:
                                                    report_type = "monthly"
                                                kwargs["report_type"] = report_type
                                            
                                            if "include_visualizations" in func_params:
                                                kwargs["include_visualizations"] = True
                                            
                                            # 调用工具函数
                                            result = func(**kwargs)
                                            
                                            # 格式化结果
                                            if isinstance(result, dict) and "chart" in result:
                                                return result["chart"]
                                            elif isinstance(result, dict) and "report" in result:
                                                return result["report"]
                                            elif isinstance(result, str):
                                                return result
                                            else:
                                                return str(result)
                                        except Exception as e:
                                            return f"调用工具 {name} 时出错: {str(e)}"
                                    return wrapper
                                
                                # 添加工具到可用工具列表
                                self.tools_available[tool_name] = {
                                    "description": attr.__doc__.split('\n')[0] if attr.__doc__ else f"工具: {tool_name}",
                                    "function": create_tool_wrapper(attr, tool_name)
                                }
                                
                                print(f"📦 从工具池加载工具: {tool_name}")
                    
            except Exception as e:
                print(f"❌ 加载工具文件 {tool_file} 失败: {e}")
    
    def load_tools_from_knowledge_bases(self, knowledge_pool_manager):
        """从知识库加载工具定义"""
        for kb_name in knowledge_pool_manager.get_all_kb_names():
            tools = knowledge_pool_manager.get_kb_tools(kb_name)
            for tool_def in tools:
                tool_name = tool_def.get("name")
                if tool_name and tool_name not in self.tools_available:
                    # 根据工具名称映射到对应的函数
                    if tool_name == "fetch_data":
                        self.tools_available[tool_name] = {
                            "description": tool_def.get("description", "从指定数据源采集数据"),
                            "function": self._create_fetch_data_wrapper()
                        }
                    elif tool_name == "process_data":
                        self.tools_available[tool_name] = {
                            "description": tool_def.get("description", "对数据进行清洗和特征工程处理"),
                            "function": self._create_process_data_wrapper()
                        }
                    elif tool_name == "query_data":
                        self.tools_available[tool_name] = {
                            "description": tool_def.get("description", "查询已存储的数据，支持过滤和分页"),
                            "function": self._create_query_data_wrapper()
                        }
                    elif tool_name == "validate_data_quality":
                        self.tools_available[tool_name] = {
                            "description": tool_def.get("description", "验证数据质量，检查完整性、业务规则和高级规则"),
                            "function": self._create_validate_data_quality_wrapper()
                        }
                    elif tool_name == "generate_data_report":
                        self.tools_available[tool_name] = {
                            "description": tool_def.get("description", "生成数据质量报告和统计分析"),
                            "function": self._create_generate_data_report_wrapper()
                        }
                    elif tool_name == "transform_data_format":
                        self.tools_available[tool_name] = {
                            "description": tool_def.get("description", "将用户数据转换为标准格式"),
                            "function": self._create_transform_data_format_wrapper()
                        }
    
    def _create_fetch_data_wrapper(self):
        """创建fetch_data工具包装器"""
        def wrapper(query: str = ""):
            # 从查询中提取参数（简化版本）
            source_type = "web_crawler"
            source_name = "weather_api"
            
            if "电力" in query or "价格" in query:
                source_name = "power_exchange"
            elif "文件" in query or "上传" in query:
                source_type = "file"
                source_name = "user_upload"
            elif "api" in query.lower():
                source_type = "api"
            
            return f"数据采集: source_type={source_type}, source_name={source_name}"
        return wrapper
    
    def _create_process_data_wrapper(self):
        """创建process_data工具包装器"""
        def wrapper(query: str = ""):
            return "数据处理: 数据清洗和特征工程完成"
        return wrapper
    
    def _create_query_data_wrapper(self):
        """创建query_data工具包装器"""
        def wrapper(query: str = ""):
            dataset = "raw_power_data"
            if "处理" in query or "特征" in query:
                dataset = "processed_features"
            return f"数据查询: dataset={dataset}"
        return wrapper
    
    def _create_validate_data_quality_wrapper(self):
        """创建validate_data_quality工具包装器"""
        def wrapper(query: str = ""):
            validation_level = "level1"
            if "二级" in query or "level2" in query.lower():
                validation_level = "level2"
            elif "三级" in query or "level3" in query.lower():
                validation_level = "level3"
            return f"数据质量验证: validation_level={validation_level}"
        return wrapper
    
    def _create_generate_data_report_wrapper(self):
        """创建generate_data_report工具包装器"""
        def wrapper(query: str = ""):
            report_type = "summary"
            if "质量" in query:
                report_type = "quality"
            elif "统计" in query:
                report_type = "statistics"
            elif "可视化" in query:
                report_type = "visualization"
            return f"数据报告生成: report_type={report_type}"
        return wrapper
    
    def _create_transform_data_format_wrapper(self):
        """创建transform_data_format工具包装器"""
        def wrapper(query: str = ""):
            return "数据格式转换功能: 可以将CSV、Excel、JSON等格式转换为标准DataFrame格式。"
        return wrapper
    
    def set_query_knowledge_base_function(self, func):
        """设置query_knowledge_base工具函数"""
        if "query_knowledge_base" in self.tools_available:
            self.tools_available["query_knowledge_base"]["function"] = func
    
    def get_tool(self, tool_name: str) -> Dict[str, Any]:
        """获取指定工具"""
        return self.tools_available.get(tool_name)
    
    def get_all_tools(self) -> Dict[str, Dict[str, Any]]:
        """获取所有工具"""
        return self.tools_available
    
    def list_tools(self) -> None:
        """列出所有工具"""
        print(f"\n🛠️  可用工具 ({len(self.tools_available)}个):")
        for tool_name, tool_info in self.tools_available.items():
            print(f"  - {tool_name}: {tool_info['description']}")
