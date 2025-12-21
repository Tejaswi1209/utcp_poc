import json
import requests

def load_manual(path="utcp_manual.json"):
    with open(path) as f:
        return json.load(f)

def get_tool_by_name(manual, name):
    for tool in manual["tools"]:
        if tool["name"] == name:
            return tool
    return None

def call_tool(tool, inputs=None):
    url = tool["provider"]["url"]
    # Replace placeholders in URL with input values if needed
    if inputs:
        for k, v in inputs.items():
            url = url.replace(f"{{{k}}}", str(v))
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise an exception for bad status codes
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"[UTCP] Error calling tool: {e}")
        return None

def main():
    manual = load_manual()
    print("Available tools:")
    for i, tool in enumerate(manual["tools"]):
        print(f"{i+1}. {tool['name']}: {tool['description']}")

    choice = input("Select a tool by number: ")
    try:
        idx = int(choice) - 1
        tool = manual["tools"][idx]
    except (ValueError, IndexError):
        print("Invalid selection.")
        return

    inputs = {}
    if "inputs" in tool and "properties" in tool["inputs"]:
        for k, v in tool["inputs"]["properties"].items():
            val = input(f"Enter {k} ({v['type']}): ")
            if v["type"] == "number":
                try:
                    val = float(val)
                except ValueError:
                    print(f"Invalid value for {k}.")
                    return
            inputs[k] = val

    data = call_tool(tool, inputs)

    if data is None:
        return

    # Output formatting for known tools
    if tool["name"] == "getBitcoinPrice":
        price = data["bitcoin"]["usd"]
        print(f"[UTCP] Current Bitcoin Price: ${price:.2f}")
    elif tool["name"] == "getWeather":
        weather = data.get("current_weather", {})
        temp = weather.get("temperature")
        code = weather.get("weathercode")
        print(f"[UTCP] Current Temperature: {temp}°C, Weather Code: {code}")
    else:
        print("[UTCP] Tool output:", data)

if __name__ == "__main__":
    main() 
