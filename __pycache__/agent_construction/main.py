import os
import sys
from dotenv import load_dotenv
import openai
import requests

import openai
import os
import sys

# 旧版本OpenAI初始化方式
openai.api_key = os.getenv('DEEPSEEK_API_KEY')
openai.api_base = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com')

# 设置proxies（如果需要代理）
proxies = {
    "http": "127.0.0.0.1：7897",
    "https": "127.0.0.0.1：7897"
}
openai.proxy = proxies  # 或者使用 openai.requestssession.proxies.update(proxies)

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 先定义检查函数，避免循环导入
def check_ollama_connection(base_url):
    """检查Ollama连接和模型可用性"""
    try:
        import requests
        response = requests.get(f"{base_url.replace('/v1', '')}/api/tags", timeout=10)
        if response.status_code == 200:
            models = response.json().get('models', [])
            deepseek_available = any('deepseek-r1' in model.get('name', '') for model in models)
            
            if deepseek_available:
                print("✅ DeepSeek-R1 模型可用")
                return True
            else:
                print("❌ DeepSeek-R1 模型未找到，请确保已拉取模型")
                print("可用模型:", [model.get('name') for model in models])
                return False
        else:
            print("❌ 无法连接到Ollama服务")
            return False
    except Exception as e:
        print(f"❌ 连接Ollama失败: {str(e)}")
        return False

def main():
    # 加载环境变量
    load_dotenv()
    
    # 配置信息
    MCP_SERVER_URL = os.getenv('MCP_SERVER_URL', '')
    MCP_API_KEY = os.getenv('MCP_API_KEY', '')
    OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434/v1')
    USE_MOCK_WEATHER = os.getenv('USE_MOCK_WEATHER', 'true').lower() == 'true'
    
    print("🔍 检查环境配置...")
    
    # 检查Ollama连接
    if not check_ollama_connection(OLLAMA_BASE_URL):
        print("\n请确保：")
        print("1. Ollama服务正在运行")
        print("2. 已拉取deepseek-r1模型: `ollama pull deepseek-r1`")
        print("3. OLLAMA_BASE_URL配置正确")
        sys.exit(1)
    
    # 现在导入其他模块
    try:
        from mcp_client import EnhancedMCPClient
        from agent_core import WeatherLLMAgent
    except ImportError as e:
        print(f"❌ 导入模块失败: {e}")
        print("请确保以下文件存在：")
        print("- mcp_client.py")
        print("- agent_core.py") 
        print("- tools/weather_tool.py")
        sys.exit(1)
    
    # 初始化客户端和Agent
    print("🚀 初始化天气查询Agent...")
    try:
        mcp_client = EnhancedMCPClient(MCP_SERVER_URL, MCP_API_KEY, USE_MOCK_WEATHER)
        agent = WeatherLLMAgent(mcp_client, "ollama", OLLAMA_BASE_URL)
        print("✅ Agent初始化成功")
    except Exception as e:
        print(f"❌ Agent初始化失败: {e}")
        sys.exit(1)
    
    print("\n" + "=" * 65)
    print("🌤️  智能天气查询Agent系统 (基于DeepSeek-R1)")
    print("=" * 65)
    print("📋 支持功能：")
    print("  • 实时天气查询 - 例：'北京现在天气怎么样？'")
    print("  • 天气预报查询 - 例：'上海未来三天天气预报'")
    print("  • 多城市天气 - 例：'比较北京和上海的天气'")
    print("  • 温度查询 - 例：'广州今天气温多少度？'")
    print("\n🎯 示例命令：")
    print("  '查询北京天气' | '上海明天温度' | '深圳未来一周预报'")
    print("  'quit' 或 '退出' 结束对话")
    print("=" * 65)
    
    while True:
        try:
            user_input = input("\n💬 您: ").strip()
            
            if user_input.lower() in ['quit', '退出', 'exit', 'q']:
                print("\n👋 感谢使用智能天气查询服务，再见！")
                break
            
            if not user_input:
                continue
            
            # 处理用户输入
            print("🤔 正在分析您的请求...")
            response = agent.process_user_input(user_input)
            print(f"\n🤖 助手: {response}")
            
        except KeyboardInterrupt:
            print("\n\n⏹️ 程序被用户中断")
            break
        except Exception as e:
            print(f"\n❌ 发生错误: {str(e)}")
            print("💡 建议检查网络连接或稍后重试")

if __name__ == "__main__":
    main()