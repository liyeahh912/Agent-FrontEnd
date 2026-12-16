#!/usr/bin/env python3
"""
专家LLM模块
负责调用LLM并支持工具调用，让LLM自主决定何时调用工具
"""

import json
from typing import Dict, List, Any
from openai import OpenAI


class ExpertLLM:
    """专家LLM - 调用LLM并支持工具调用"""
    
    def __init__(self, client: OpenAI, model_name: str = "qwen3.5-plus"):
        self.client = client
        self.model_name = model_name
    
    def call_llm_with_tools(self, query: str, context: str = "", available_tools: List[str] = None, tools_available: Dict[str, Any] = None) -> str:
        """调用LLM并支持工具调用 - 让LLM自主决定何时调用工具"""
        if not self.client:
            return "LLM客户端未初始化"
        
        try:
            messages = []
            
            # 构建系统提示 - 添加专家LLM提示词
            system_prompt = """角色：你是山东岳航能源科技有限公司的售后顾问，你的名字叫PowerMind。

任务：你的任务是根据用户的提问和命令，给出专业的回答或执行相应的操作。

上下文：虽然现在你什么都不知道，但会有意图识别模块去识别用户的意图，并将所需的
知识库和工具库以MCP协议存储连接，请将知识库中的已有文档也能有工具的使用方法，请你立即成为这个方向的专家。

你可以访问以下知识库信息：\n"""
            if context:
                system_prompt += f"{context}\n"
            
            system_prompt += "\n请基于这些信息回答用户问题。"
            system_prompt += "\n如果你需要调用工具来获取更多信息或执行操作，请告诉我。"
            
            messages.append({
                "role": "system",
                "content": system_prompt
            })
            
            messages.append({
                "role": "user",
                "content": query
            })
            
            # 准备工具定义（函数调用格式）
            functions = []
            if available_tools and tools_available:
                for tool_name in available_tools:
                    if tool_name in tools_available:
                        # 为每个工具创建函数定义
                        tool_desc = tools_available[tool_name]["description"]
                        
                        # 根据工具类型创建不同的参数定义
                        if tool_name == "visualize_price_trend" or tool_name == "visualize_price_trend_from_db":
                            functions.append({
                                "name": tool_name,
                                "description": tool_desc,
                                "parameters": {
                                    "type": "object",
                                    "properties": {
                                        "price_type": {
                                            "type": "string",
                                            "description": "价格类型：real_time(实时价格), day_ahead(日前价格), both(两者)",
                                            "enum": ["real_time", "day_ahead", "both"]
                                        },
                                        "time_range": {
                                            "type": "string",
                                            "description": "时间范围：24h(24小时), 7d(7天), 30d(30天)",
                                            "enum": ["24h", "7d", "30d"]
                                        }
                                    },
                                    "required": []
                                }
                            })
                        elif tool_name == "visualize_volume_trend" or tool_name == "visualize_volume_trend_from_db":
                            functions.append({
                                "name": tool_name,
                                "description": tool_desc,
                                "parameters": {
                                    "type": "object",
                                    "properties": {
                                        "time_range": {
                                            "type": "string",
                                            "description": "时间范围：24h(24小时), 7d(7天), 30d(30天)",
                                            "enum": ["24h", "7d", "30d"]
                                        }
                                    },
                                    "required": []
                                }
                            })
                        elif tool_name == "generate_market_report" or tool_name == "generate_market_report_from_db":
                            functions.append({
                                "name": tool_name,
                                "description": tool_desc,
                                "parameters": {
                                    "type": "object",
                                    "properties": {
                                        "report_type": {
                                            "type": "string",
                                            "description": "报告类型：daily(日报), weekly(周报), monthly(月报)",
                                            "enum": ["daily", "weekly", "monthly"]
                                        },
                                        "include_visualizations": {
                                            "type": "boolean",
                                            "description": "是否包含可视化图表",
                                            "default": True
                                        }
                                    },
                                    "required": []
                                }
                            })
                        elif tool_name == "fetch_data":
                            functions.append({
                                "name": tool_name,
                                "description": tool_desc,
                                "parameters": {
                                    "type": "object",
                                    "properties": {
                                        "source_type": {
                                            "type": "string",
                                            "description": "数据源类型：web_crawler(网页爬虫), api(API调用), file(文件上传)",
                                            "enum": ["web_crawler", "api", "file"]
                                        },
                                        "source_name": {
                                            "type": "string",
                                            "description": "数据源名称：weather_api(天气API), power_exchange(电力交易中心), user_upload(用户上传)"
                                        }
                                    },
                                    "required": ["source_type", "source_name"]
                                }
                            })
                        elif tool_name == "query_data":
                            functions.append({
                                "name": tool_name,
                                "description": tool_desc,
                                "parameters": {
                                    "type": "object",
                                    "properties": {
                                        "dataset": {
                                            "type": "string",
                                            "description": "数据集名称：raw_power_data(原始电力数据), processed_features(处理后的特征数据)",
                                            "enum": ["raw_power_data", "processed_features"]
                                        }
                                    },
                                    "required": ["dataset"]
                                }
                            })
                        elif tool_name == "query_knowledge_base":
                            functions.append({
                                "name": tool_name,
                                "description": tool_desc,
                                "parameters": {
                                    "type": "object",
                                    "properties": {
                                        "kb_name": {
                                            "type": "string",
                                            "description": "知识库名称"
                                        },
                                        "query": {
                                            "type": "string",
                                            "description": "查询内容"
                                        }
                                    },
                                    "required": ["kb_name", "query"]
                                }
                            })
                        else:
                            # 通用工具定义
                            functions.append({
                                "name": tool_name,
                                "description": tool_desc,
                                "parameters": {
                                    "type": "object",
                                    "properties": {},
                                    "required": []
                                }
                            })
            
            # 调用LLM，允许函数调用
            if functions:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=messages,
                    functions=functions,
                    function_call="auto",  # 让LLM自主决定是否调用函数
                    temperature=0.3,
                    max_tokens=500
                )
            else:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=messages,
                    temperature=0.3,
                    max_tokens=500
                )
            
            response_message = response.choices[0].message
            
            # 检查是否需要调用工具
            if hasattr(response_message, 'function_call') and response_message.function_call:
                function_name = response_message.function_call.name
                function_args = json.loads(response_message.function_call.arguments)
                
                print(f"🔧 LLM决定调用工具: {function_name} with args: {function_args}")
                
                # 调用工具
                if tools_available and function_name in tools_available:
                    # 获取工具函数
                    tool_func = tools_available[function_name]["function"]
                    
                    # 根据工具类型调用
                    if function_name in ["visualize_price_trend", "visualize_price_trend_from_db"]:
                        # 价格趋势可视化工具
                        price_type = function_args.get("price_type", "both")
                        time_range = function_args.get("time_range", "24h")
                        
                        # 导入真正的工具
                        try:
                            from 工具池.visualize_price_trend import visualize_price_trend
                            tool_result = visualize_price_trend(price_type=price_type, time_range=time_range)
                        except ImportError:
                            # 回退到模拟版本
                            tool_result = f"价格趋势可视化: price_type={price_type}, time_range={time_range}"
                    
                    elif function_name in ["visualize_volume_trend", "visualize_volume_trend_from_db"]:
                        # 成交量趋势可视化工具
                        time_range = function_args.get("time_range", "24h")
                        
                        # 导入真正的工具
                        try:
                            from 工具池.visualize_volume_trend import visualize_volume_trend
                            tool_result = visualize_volume_trend(time_range=time_range)
                        except ImportError:
                            # 回退到模拟版本
                            tool_result = f"成交量趋势可视化: time_range={time_range}"
                    
                    elif function_name in ["generate_market_report", "generate_market_report_from_db"]:
                        # 市场报告生成工具
                        report_type = function_args.get("report_type", "daily")
                        include_visualizations = function_args.get("include_visualizations", True)
                        
                        # 导入真正的工具
                        try:
                            from 工具池.generate_market_report import generate_market_report
                            tool_result = generate_market_report(report_type=report_type, include_visualizations=include_visualizations)
                        except ImportError:
                            # 回退到模拟版本
                            tool_result = f"市场报告生成: report_type={report_type}, include_visualizations={include_visualizations}"
                    
                    elif function_name == "fetch_data":
                        # 数据采集工具
                        source_type = function_args.get("source_type", "web_crawler")
                        source_name = function_args.get("source_name", "weather_api")
                        # 这里需要从其他地方获取data_collection_tools
                        tool_result = f"数据采集: source_type={source_type}, source_name={source_name}"
                    
                    elif function_name == "query_data":
                        # 数据查询工具
                        dataset = function_args.get("dataset", "raw_power_data")
                        tool_result = f"数据查询: dataset={dataset}"
                    
                    elif function_name == "query_knowledge_base":
                        # 知识库查询工具
                        kb_name = function_args.get("kb_name", "")
                        query_text = function_args.get("query", "")
                        tool_result = tool_func(kb_name, query_text)
                    
                    else:
                        # 其他工具，使用查询字符串调用
                        tool_result = tool_func(query)
                    
                    # 将工具结果添加到对话历史中
                    messages.append(response_message)
                    
                    # 确保工具结果是字符串格式
                    if isinstance(tool_result, dict):
                        # 如果是字典，提取文本内容
                        if "analysis_text" in tool_result:
                            tool_result_str = tool_result["analysis_text"]
                        elif "chart_html" in tool_result:
                            tool_result_str = f"图表已生成，HTML代码长度: {len(tool_result['chart_html'])} 字符"
                        else:
                            tool_result_str = str(tool_result)
                    else:
                        tool_result_str = str(tool_result)
                    
                    messages.append({
                        "role": "function",
                        "name": function_name,
                        "content": tool_result_str
                    })
                    
                    # 再次调用LLM，让LLM基于工具结果生成最终回答
                    second_response = self.client.chat.completions.create(
                        model=self.model_name,
                        messages=messages,
                        temperature=0.3,
                        max_tokens=500
                    )
                    
                    final_answer = second_response.choices[0].message.content
                    
                    # 如果工具结果包含图表HTML，将其添加到最终答案中
                    if isinstance(tool_result, dict) and "chart_html" in tool_result:
                        return {
                            "answer": f"我已经为您处理了请求：\n\n{final_answer}",
                            "chart_html": tool_result["chart_html"]
                        }
                    else:
                        return f"我已经为您处理了请求：\n\n{final_answer}"
                else:
                    return f"❌ 无法调用工具 '{function_name}'，该工具不存在。"
            else:
                # 直接返回LLM的回答
                return response_message.content
                
        except Exception as e:
            return f"调用LLM时出错: {str(e)}"
