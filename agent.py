import datetime
import anthropic

client = anthropic.Anthropic()  # otomatis membaca ANTHROPIC_API_KEY
MODEL = "claude-sonnet-5-5"

# Daftar "alat" yang boleh dipakai agent
tools = [
    {
        "name": "get_current_time",
        "description": "Mengambil tanggal dan jam saat ini.",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "calculate",
        "description": "Menghitung ekspresi matematika sederhana, contoh: 12*(3+4)",
        "input_schema": {
            "type": "object",
            "properties": {"expression": {"type": "string"}},
            "required": ["expression"],
        },
    },
]


def run_tool(name, args):
    """Menjalankan alat yang diminta agent."""
    if name == "get_current_time":
        return datetime.datetime.now().strftime("%A, %d %B %Y %H:%M:%S")
    if name == "calculate":
        expr = args["expression"]
        if not all(c in "0123456789+-*/(). %" for c in expr):
            return "Ekspresi tidak valid"
        try:
            return str(eval(expr, {"__builtins__": {}}, {}))
        except Exception as e:
            return f"Error: {e}"
    return "Alat tidak dikenal"


def run_agent(goal):
    """Loop agent: berpikir -> pakai alat -> lihat hasil -> ulangi."""
    messages = [{"role": "user", "content": goal}]
    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=1000,
            system="Kamu adalah asisten yang membantu. Jawab dalam bahasa Indonesia. Gunakan alat bila perlu.",
            tools=tools,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})

        # Jika agent tidak butuh alat lagi, tugas selesai
        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")

        # Jalankan alat yang diminta, kirim hasilnya kembali ke agent
        results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"[Agent memakai alat: {block.name} {block.input}]")
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": run_tool(block.name, block.input),
                })
        messages.append({"role": "user", "content": results})


if __name__ == "__main__":
    while True:
        goal = input("\nTugas untuk agent (ketik 'keluar' untuk berhenti): ")
        if goal.lower() == "keluar":
            break
        print("\nJawaban:", run_agent(goal))
