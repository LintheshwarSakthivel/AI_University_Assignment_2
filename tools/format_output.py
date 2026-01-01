import json

def format_output(output: str) -> str:
    """
    Formats a JSON output into a human-readable string.
    The JSON should have a 'key' for the title and a 'value' with a list of points.
    """
    try:
        data = json.loads(output)
        title = data.get("key", "Summary")
        points = data.get("value", [])
        
        formatted_string = f"**{title}**\n\n"
        for i, point in enumerate(points, 1):
            formatted_string += f"{i}. {point}\n"
            
        return formatted_string
    except (json.JSONDecodeError, AttributeError):
        # If it's not the expected JSON, return the original string
        return output
