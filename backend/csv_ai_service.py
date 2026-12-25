import pandas as pd
from backend.gemini_service import client

def ask_csv(question, file_path="data/sales.csv"):
    df = pd.read_csv(file_path)

    csv_data = df.to_string(index=False)

    prompt = f"""
    You are a business data analyst.

    Analyze this dataset:
    {csv_data}

    Answer this question using the dataset:
    {question}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text

if __name__ == "__main__":
    answer = ask_csv("Which product has the highest total sales?")
    print(answer)