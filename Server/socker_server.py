import ollama

image_path = "image/tree.jpeg"

def analyze_image(path):
    response = ollama.chat(
        model='qwen3.5:4b',
        messages=[
            {
                'role': 'user',
                'content': 'What is in this image? Provide a brief summary in less than 20 words.',
                'images': [path]  # You can pass a list of multiple images
            }
        ],
        stream=False
    )

    return response['message']['content']

try:
    reult = analyze_image(image_path)
    print(f"Ollama replied with this shit:{reult}")
except Exception as e:
    print(f"Something blasted: {e}")
