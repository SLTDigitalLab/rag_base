# AI Health Consultant - Backend

## LLM Setup

**Install Ollama**
Download and install Ollama from the [official website](https://ollama.com/).
Run the installer and follow the setup instructions.

Verify Ollama Installation:
```bash
ollama version
```

**Download LLM locally**
Download and run DeepSeek R1 (Parameters 1.5b model)
```bash
ollama run deepseek-r1:1.5b
```

## Project Setup

Clone the repository:
```bash
git clone https://github.com/Hexabins-Pvt-Ltd/AI-Health-Consultant.git
```

Navigate to project directory:
```bash
cd AI-Health-Consultant
```
**Virtual Environment Setup**

Create a Virtual Environment and Activate it:
```bash
python -m venv venv
```
```bash
source venv/bin/activate
```

**Install Dependencies**

Install the Required Dependencies:
```bash
pip install -r requirements.txt
```

**Run the APP**

Start the API using the following command:
```bash
python app.py
```
This will start the API on port 8000.


## Test APIs
Send a GET request to,
```bash 
http://127.0.0.1:8000/
```
```
Response will look like,
```
```bash
{
  "response": "Welcome to Hexabins AI",
}
```

Send a POST request to,
```bash 
http://127.0.0.1:8000/api/health-query
```

with a Json body,
```bash
{
    "user_id": "1",
    "chat_session_id": "92c8501f-fk05-47c9-b349-7136083e5h",
    "query": "how overcome diabetes"
}
```
Response will look like,
```bash
{
  "response": "The symptoms of cancer include ...",
}
```
