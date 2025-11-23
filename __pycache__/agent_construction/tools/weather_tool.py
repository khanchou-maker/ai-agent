import requests
import json
from datetime import datetime

class WeatherTool:
    def __init__(self, api_key=None):
        # 可以使用和风天气、OpenWeatherMap等API
        # 这里以和风天气为例
        self.api_key = api_key 
        self.base_url = "https://devapi.qweather.com/v7"
    
    def get_current_weather(self, city_name):
        """获取当前天气"""
        try:
            # 第一步：获取城市ID
            geo_url = f"{self.base_url}/geo/city/lookup"
            geo_params = {
                "key": self.api_key,
                "location": city_name,
                "range": "cn",
                "number": 1
            }
            
            geo_response = requests.get(geo_url, params=geo_params, timeout=10)
            geo_data = geo_response.json()
            
            if geo_data["code"] != "200" or not geo_data.get("location"):
                return {"error": f"未找到城市: {city_name}"}
            
            location_id = geo_data["location"][0]["id"]
            city_name = geo_data["location"][0]["name"]
            
            # 第二步：获取实时天气
            weather_url = f"{self.base_url}/weather/now"
            weather_params = {
                "key": self.api_key,
                "location": location_id
            }
            
            weather_response = requests.get(weather_url, params=weather_params, timeout=10)
            weather_data = weather_response.json()
            
            if weather_data["code"] == "200":
                now = weather_data["now"]
                return {
                    "city": city_name,
                    "temperature": f"{now['temp']}°C",
                    "feels_like": f"{now['feelsLike']}°C",
                    "weather": now["text"],
                    "humidity": f"{now['humidity']}%",
                    "wind": f"{now['windDir']} {now['windScale']}级",
                    "visibility": f"{now['vis']}公里",
                    "update_time": weather_data["updateTime"]
                }
            else:
                return {"error": "获取天气数据失败"}
                
        except Exception as e:
            return {"error": f"天气查询异常: {str(e)}"}
    
    def get_weather_forecast(self, city_name, days=3):
        """获取天气预报"""
        try:
            # 获取城市ID（同上）
            geo_url = f"{self.base_url}/geo/city/lookup"
            geo_params = {
                "key": self.api_key,
                "location": city_name,
                "range": "cn",
                "number": 1
            }
            
            geo_response = requests.get(geo_url, params=geo_params, timeout=10)
            geo_data = geo_response.json()
            
            if geo_data["code"] != "200" or not geo_data.get("location"):
                return {"error": f"未找到城市: {city_name}"}
            
            location_id = geo_data["location"][0]["id"]
            city_name = geo_data["location"][0]["name"]
            
            # 获取天气预报
            forecast_url = f"{self.base_url}/weather/3d"
            forecast_params = {
                "key": self.api_key,
                "location": location_id
            }
            
            forecast_response = requests.get(forecast_url, params=forecast_params, timeout=10)
            forecast_data = forecast_response.json()
            
            if forecast_data["code"] == "200":
                forecasts = []
                for day_data in forecast_data["daily"][:days]:
                    forecasts.append({
                        "date": day_data["fxDate"],
                        "day_weather": day_data["textDay"],
                        "night_weather": day_data["textNight"],
                        "max_temp": f"{day_data['tempMax']}°C",
                        "min_temp": f"{day_data['tempMin']}°C",
                        "wind": f"{day_data['windDirDay']} {day_data['windScaleDay']}级",
                        "humidity": f"{day_data['humidity']}%"
                    })
                
                return {
                    "city": city_name,
                    "forecast_days": days,
                    "forecasts": forecasts
                }
            else:
                return {"error": "获取天气预报失败"}
                
        except Exception as e:
            return {"error": f"天气预报查询异常: {str(e)}"}

# 模拟天气数据（用于测试，当没有API key时）
class MockWeatherTool:
    def get_current_weather(self, city_name):
        mock_data = {
            "北京": {"city": "北京", "temperature": "15°C", "weather": "晴", "humidity": "45%", "wind": "北风3级", "feels_like": "15°C", "visibility": "10公里"},
            "上海": {"city": "上海", "temperature": "18°C", "weather": "多云", "humidity": "65%", "wind": "东南风2级", "feels_like": "17°C", "visibility": "8公里"},
            "广州": {"city": "广州", "temperature": "25°C", "weather": "阵雨", "humidity": "85%", "wind": "南风4级", "feels_like": "26°C", "visibility": "5公里"},
            "深圳": {"city": "深圳", "temperature": "26°C", "weather": "雷阵雨", "humidity": "80%", "wind": "西南风3级", "feels_like": "27°C", "visibility": "6公里"},
            "杭州": {"city": "杭州", "temperature": "16°C", "weather": "阴", "humidity": "70%", "wind": "东风2级", "feels_like": "15°C", "visibility": "7公里"},
            "南京": {"city": "南京", "temperature": "14°C", "weather": "小雨", "humidity": "75%", "wind": "东北风3级", "feels_like": "13°C", "visibility": "4公里"},
            "成都": {"city": "成都", "temperature": "17°C", "weather": "雾", "humidity": "80%", "wind": "微风1级", "feels_like": "16°C", "visibility": "2公里"},
            "重庆": {"city": "重庆", "temperature": "19°C", "weather": "多云", "humidity": "78%", "wind": "南风2级", "feels_like": "18°C", "visibility": "3公里"}
        }
        return mock_data.get(city_name, {"error": f"未找到城市: {city_name}"})
    
    def get_weather_forecast(self, city_name, days=3):
        base_forecast = {
            "city": city_name,
            "forecast_days": days,
            "forecasts": [
                {"date": "2024-01-15", "day_weather": "晴", "night_weather": "多云", "max_temp": "16°C", "min_temp": "8°C", "wind": "北风3级", "humidity": "45%"},
                {"date": "2024-01-16", "day_weather": "多云", "night_weather": "阴", "max_temp": "14°C", "min_temp": "6°C", "wind": "东北风2级", "humidity": "50%"},
                {"date": "2024-01-17", "day_weather": "小雨", "night_weather": "小雨", "max_temp": "12°C", "min_temp": "5°C", "wind": "东风3级", "humidity": "85%"}
            ]
        }
        return base_forecast