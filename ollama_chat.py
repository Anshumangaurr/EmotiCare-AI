import requests

def chat_with_phi(user_input):
    url = "http://localhost:11434/api/generate"

    payload = {
        "model": "phi",
        "prompt": user_input,
        "stream": False
    }

    response = requests.post(url, json=payload)

    if response.status_code == 200:
        return response.json()['response']
    else:
        return "Error talking to AI"

# test
while True:
    msg = input("You: ")
    reply = chat_with_phi(msg)
    print("EmotiCare:", reply)
