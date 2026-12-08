import ast
import datetime
import operator

from google import genai
from google.genai import types

client = genai.Client()  # otomatis membaca GEMINI_API_KEY

# Kalau muncul error "model not found", ganti nama model ini
# dengan yang terbaru di: https://ai.google.dev/gemini-api/docs/models
MODEL = "gemini-3.5-flash"


# ====== ALAT-ALAT AGENT ======
def get_current_time() -> str:
    """Mengambil tanggal dan jam saat ini."""
    return datetime.datetime.now().strftime("%A, %d %B %Y %H:%M:%S")


def calculate(expression: str) -> str:
    """Menghitung ekspresi matematika sederhana, contoh: 12*(3+4)."""
    ops = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
    }

    def hitung(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            return ops[type(node.op)](hitung(node.left), hitung(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in ops:
            return ops[type(node.op)](hitung(node.operand))
        raise ValueError("Ekspresi tidak valid")

    try:
        return str(hitung(ast.parse(expression, mode="eval").body))
    except Exception as e:
        return f"Error: {e}"


# ====== AGENT ======
config = types.GenerateContentConfig(
    system_instruction="Kamu adalah asisten yang membantu. Jawab dalam bahasa Indonesia. Gunakan alat bila perlu.",
    tools=[get_current_time, calculate],  # Gemini otomatis memanggil alat ini
)


def run_agent(goal: str) -> str:
    response = client.models.generate_content(
        model=MODEL,
        contents=goal,
        config=config,
    )
    return response.text


if __name__ == "__main__":
    while True:
        goal = input("\nTugas untuk agent (ketik 'keluar' untuk berhenti): ")
        if goal.lower() == "keluar":
            break
        print("\nJawaban:", run_agent(goal))
