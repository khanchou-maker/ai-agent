import openai
import json
import re
from mcp_client import EnhancedMCPClient

class WeatherLLMAgent:
    def __init__(self, mcp_client, openai_api_key, base_url="http://localhost:11434/v1"):
        self.mcp_client = mcp_client
        openai.api_key = openai_api_key
        openai.api_base = base_url
        self.conversation_history = []
    
    def process_user_input(self, user_input):
        """处理用户输入并决定是否调用工具"""
        # 分析用户意图
        tool_decision = self._analyze_weather_intent(user_input)
        
        if tool_decision.get('need_clarification'):
            return tool_decision['message']
        
        if tool_decision['use_tool']:
            # 调用天气工具
            print(f"🔧 调用工具: {tool_decision['tool_name']}, 参数: {tool_decision['parameters']}")
            tool_result = self.mcp_client.call_tool(
                tool_decision['tool_name'],
                tool_decision['parameters']
            )
            
            # 基于工具结果生成自然语言回复
            response = self._generate_weather_response(
                user_input, 
                tool_decision, 
                tool_result
            )
            return response
        else:
            # 直接回复非天气相关问题
            return self._generate_direct_response(user_input)
    
    def _analyze_weather_intent(self, user_input):
        """分析天气查询意图 - 针对DeepSeek-R1优化"""
        user_input_lower = user_input.lower()
        
        # 更全面的天气关键词
        weather_keywords = [
            '天气', '气温', '温度', 'weather', 'temperature', 
            '下雨', '下雪', '刮风', '湿度', '气象', '气候',
            '热', '冷', '凉爽', '暖和', '干燥', '潮湿'
        ]
        forecast_keywords = ['预报', '未来', '明天', '后天', '周', 'forecast', 'tomorrow']
        current_keywords = ['现在', '当前', '实时', '此刻', 'now', 'current']
        
        has_weather = any(keyword in user_input_lower for keyword in weather_keywords)
        has_forecast = any(keyword in user_input_lower for keyword in forecast_keywords)
        has_current = any(keyword in user_input_lower for keyword in current_keywords)
        
        # 如果没有天气相关词汇，直接返回
        if not has_weather:
            return {'use_tool': False}
        
        # 提取城市名称
        city = self._extract_city_name(user_input)
        if not city:
            return {
                'use_tool': False,
                'need_clarification': True,
                'message': '请问您想查询哪个城市的天气呢？我可以帮您查询实时天气或天气预报。'
            }
        
        # 决定使用哪个工具
        if has_forecast or (not has_current and '天' in user_input_lower):
            days = self._extract_forecast_days(user_input)
            return {
                'use_tool': True,
                'tool_name': 'weather_forecast',
                'parameters': {'city': city, 'days': days}
            }
        else:
            return {
                'use_tool': True,
                'tool_name': 'weather_current',
                'parameters': {'city': city}
            }
    
    def _extract_city_name(self, user_input):
        """从用户输入中提取城市名称 - 增强版"""
        # 扩展城市列表
        common_cities = [
            '北京', '上海', '广州', '深圳', '杭州', '南京', '成都', '重庆', 
            '武汉', '西安', '天津', '苏州', '郑州', '长沙', '沈阳', '青岛',
            '宁波', '无锡', '佛山', '东莞', '厦门', '福州', '合肥', '济南',
            '哈尔滨', '长春', '大连', '昆明', '南宁', '太原', '石家庄', '兰州'
        ]
        
        # 精确匹配
        for city in common_cities:
            if city in user_input:
                return city
        
        # 使用正则表达式提取
        patterns = [
            r'(.+?)(?:的)?天气',
            r'查询(.+?)天气',
            r'(.+?)天气怎么样',
            r'(.+?)的气温',
            r'weather in (.+?)',
            r'(.+?) weather',
            r'(.+?)温度'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, user_input)
            if match:
                city_candidate = match.group(1).strip()
                # 过滤掉常见修饰词
                exclude_words = ['今天', '明天', '最近', '当地', '本地', '当前']
                if (city_candidate not in exclude_words and 
                    len(city_candidate) <= 4 and 
                    len(city_candidate) >= 2):
                    return city_candidate
        
        return None
    
    def _extract_forecast_days(self, user_input):
        """提取预报天数"""
        user_input_lower = user_input.lower()
        
        if '明天' in user_input_lower or '1天' in user_input:
            return 1
        elif '后天' in user_input_lower or '2天' in user_input:
            return 2
        elif '大后天' in user_input_lower or '3天' in user_input:
            return 3
        elif '一周' in user_input_lower or '7天' in user_input:
            return 7
        elif '五天' in user_input_lower or '5天' in user_input:
            return 5
        else:
            return 3  # 默认3天
    
    def _generate_weather_response(self, user_input, tool_decision, tool_result):
        """基于天气数据生成自然语言回复"""
        if "error" in tool_result:
            error_msg = tool_result['error']
            if "未找到城市" in error_msg:
                return f"抱歉，我没有找到这个城市的信息。请检查城市名称是否正确，或者尝试查询其他城市。"
            else:
                return f"获取天气信息时遇到问题：{error_msg}。请稍后再试。"
        
        tool_name = tool_decision['tool_name']
        
        if tool_name == "weather_current":
            return self._format_current_weather(tool_result)
        elif tool_name == "weather_forecast":
            return self._format_weather_forecast(tool_result)
        else:
            # 使用DeepSeek-R1来格式化回复
            return self._format_with_deepseek(tool_result, user_input)
    
    def _format_current_weather(self, weather_data):
        """格式化实时天气回复"""
        # 添加表情符号增强可读性
        weather_emojis = {
            '晴': '☀️', '多云': '⛅', '阴': '☁️', '雨': '🌧️', 
            '雪': '❄️', '雷阵雨': '⛈️', '雾': '🌫️', '沙尘': '🌪️'
        }
        
        weather_text = weather_data['weather']
        emoji = weather_emojis.get(weather_text, '🌤️')
        
        return f"""{emoji} **{weather_data['city']}当前天气**

• **天气状况**：{weather_data['weather']}
• **当前温度**：{weather_data['temperature']}
• **体感温度**：{weather_data.get('feels_like', 'N/A')}
• **湿度**：{weather_data['humidity']}
• **风力**：{weather_data['wind']}
• **能见度**：{weather_data.get('visibility', 'N/A')}

💡 **温馨提示**：{self._get_weather_tips(weather_data)}"""
    
    def _format_weather_forecast(self, forecast_data):
        """格式化天气预报回复"""
        response = f"📅 **{forecast_data['city']}未来{forecast_data['forecast_days']}天天气预报**\n\n"
        
        weather_emojis = {
            '晴': '☀️', '多云': '⛅', '阴': '☁️', '雨': '🌧️', 
            '雪': '❄️', '雷阵雨': '⛈️', '小雨': '🌦️', '中雨': '🌧️',
            '大雨': '💦', '暴雨': '⛈️'
        }
        
        for i, day in enumerate(forecast_data['forecasts']):
            day_emoji = weather_emojis.get(day['day_weather'], '🌤️')
            night_emoji = weather_emojis.get(day['night_weather'], '🌙')
            
            # 日期格式化
            if i == 0:
                day_label = "今天"
            elif i == 1:
                day_label = "明天"
            elif i == 2:
                day_label = "后天"
            else:
                day_label = f"第{i+1}天"
            
            response += f"**{day_label}** ({day['date']})\n"
            response += f"{day_emoji} 白天：{day['day_weather']}，{night_emoji} 夜间：{day['night_weather']}\n"
            response += f"🌡️ 温度：{day['min_temp']} ~ {day['max_temp']}\n"
            response += f"💧 湿度：{day['humidity']}，🌬️ 风力：{day['wind']}\n\n"
        
        response += "📋 **出行建议**：根据天气预报合理安排您的行程。"
        return response
    
    def _get_weather_tips(self, weather_data):
        """根据天气状况提供温馨提示"""
        temp = int(weather_data['temperature'].replace('°C', ''))
        weather = weather_data['weather']
        
        tips = []
        
        if temp < 5:
            tips.append("天气寒冷，请注意保暖")
        elif temp < 15:
            tips.append("天气较凉，建议穿外套")
        elif temp > 28:
            tips.append("天气炎热，注意防暑降温")
        
        if '雨' in weather:
            tips.append("记得带伞哦")
        elif '雪' in weather:
            tips.append("路面可能湿滑，注意安全")
        elif '晴' in weather and temp > 25:
            tips.append("紫外线较强，注意防晒")
        
        return "；".join(tips) if tips else "天气舒适，适合外出活动"
    
    def _format_with_deepseek(self, data, user_input):
        """使用DeepSeek-R1来格式化回复"""
        try:
            prompt = f"""
请根据以下结构化数据，以自然、友好的方式回答用户的问题。

用户问题：{user_input}

数据内容：
{json.dumps(data, ensure_ascii=False, indent=2)}

请生成一个自然流畅的中文回复，不要直接复制JSON数据，要用通俗易懂的语言描述这些信息。
"""
            
            response = self.openai_client.chat.completions.create(
                model="deepseek-r1",
                messages=[
                    {"role": "system", "content": "你是一个专业的天气助手，擅长将结构化数据转换为自然语言描述。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7,
                top_p=0.9
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"天气信息：{json.dumps(data, ensure_ascii=False)}"
    
    def _generate_direct_response(self, user_input):
        """生成直接回复（非天气问题） - 适配DeepSeek-R1"""
        try:
            response = self.openai_client.chat.completions.create(
                model="deepseek-r1",
                messages=[
                    {
                        "role": "system", 
                        "content": """你是一个专注于天气查询的AI助手。请按照以下规则回复：

1. 如果用户询问天气相关问题，请引导他们具体说明要查询的城市
2. 如果是问候或简单聊天，可以友好回应但引导到天气话题
3. 如果是其他专业问题，请礼貌说明你主要专注于天气查询
4. 保持回复友好、专业且简洁

记住：你的核心功能是天气查询助手。"""
                    },
                    {"role": "user", "content": user_input}
                ],
                max_tokens=300,
                temperature=0.7,
                top_p=0.9
            )
            return response.choices[0].message.content
        except Exception as e:
            return "我主要专注于天气查询服务。如果您有天气相关问题，请告诉我您想查询哪个城市的天气！"