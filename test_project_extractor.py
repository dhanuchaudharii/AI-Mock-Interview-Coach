
from backend.app.services.project_extractor import extract_projects

resume_1 = """
PROJECTS

1. Stock Price Prediction using Deep Learning Algorithm
Technologies: Python | LSTM | Flask | React | MySQL
Developed a stock price prediction application.
Integrated an LSTM model to predict future stock prices.

2. RAG-Based Q&A Data Pipeline
Python | LangChain | Hugging Face | FAISS | NLP
Built a document question-answering application.
Used FAISS to retrieve relevant document information.

EDUCATION
B.E. Computer Engineering
"""

results = extract_projects(resume_1)

print("TEST 1")
print("Total projects:", len(results))

for project in results:
    print("\nProject:", project["project_name"])
    print("Description:", project["description"])
    print("Technologies:", project["technologies"])
