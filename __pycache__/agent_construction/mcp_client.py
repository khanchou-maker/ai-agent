import requests
import json
from tools.weather_tool import WeatherTool, MockWeatherTool

class EnhancedMCPClient:
    def __init__(self, base_url=None, api_key=None, use_mock_weather=True):
        self.base_url = base_url
        self.headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}' if api_key else ''
        }
        
        # 初始化天气工具
        if use_mock_weather:
            self.weather_tool = MockWeatherTool()
            print("✅ 使用模拟天气数据")
        else:
            self.weather_tool = WeatherTool(api_key)
            print("✅ 使用真实天气API")
    
    def call_tool(self, tool_name, parameters):
        """调用工具"""
        print(f"🛠️ 执行工具调用: {tool_name} -> {parameters}")
        
        if tool_name == "weather_current":
            result = self.weather_tool.get_current_weather(parameters.get("city"))
        elif tool_name == "weather_forecast":
            result = self.weather_tool.get_weather_forecast(
                parameters.get("city"), 
                parameters.get("days", 3)
            )
        else:
            # 对于其他工具，使用MCP服务器
            result = self._call_mcp_tool(tool_name, parameters)
        
        print(f"📊 工具返回: {result}")
        return result
    
    def _call_mcp_tool(self, tool_name, parameters):
        """调用远程MCP工具"""
        if not self.base_url:
            return {"error": "MCP服务器未配置"}
            
        payload = {
            'tool': tool_name,
            'parameters': parameters
        }
        
        try:
            response = requests.post(
                f'{self.base_url}/tools/call',
                headers=self.headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {'error': f'MCP调用失败: {str(e)}'}

    def list_tools(self):
        """获取可用工具列表"""
        tools = [
            {
                "name": "weather_current",
                "description": "查询城市实时天气信息，包括温度、湿度、风力等",
                "parameters": {
                    "city": "城市名称（如：北京、上海）"
                }
            },
            {
                "name": "weather_forecast",
                "description": "查询城市天气预报，支持1-7天预报",
                "parameters": {
                    "city": "城市名称",
                    "days": "预报天数，默认为3天"
                }
            }
        ]
        
        # 如果配置了MCP服务器，也获取远程工具
        if self.base_url:
            try:
                remote_tools = self._list_remote_tools()
                if "tools" in remote_tools:
                    tools.extend(remote_tools["tools"])
            except Exception as e:
                print(f"⚠️ 获取远程工具失败: {e}")
                
        return {"tools": tools}
    
    def _list_remote_tools(self):
        """获取远程工具列表"""
        try:
            response = requests.get(
                f'{self.base_url}/tools',
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {'error': f'获取工具列表失败: {str(e)}'}
        