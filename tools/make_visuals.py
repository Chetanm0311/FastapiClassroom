"""Generates the animated SVGs (flow, funny scene, code walkthrough) for the RAG and MCP modules.

    python tools/make_visuals.py          # rewrites the source SVGs in tools/svg_src/; then run tools/svg_i18n/build.py

Each module is described by a small spec below, so the pictures stay consistent and are easy to change.
"""
import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def f(x):
    return str(round(x, 4))


def window(k, n, dur, peak="1"):
    s, e = k / n, (k + 1) / n
    keys = ";".join(f(v) for v in (0, s, min(s + 0.005, 1), max(e - 0.005, 0), e, 1))
    return (f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" '
            f'values="0;0;{peak};{peak};0;0" keyTimes="{keys}"/>')


def discrete(i, n, dur):
    vals = ";".join("1" if k == i else "0" for k in range(n))
    keys = ";".join(f(k / n) for k in range(n))
    return f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" values="{vals}" keyTimes="{keys}"/>'


# ------------------------------------------------------------------ flow: a token travels through nodes
def flow(path, title, bg, nodes, captions, token="✉️"):
    n = len(nodes)
    dur = 3 * n
    gap = 640 / (n - 1)
    xs = [80 + i * gap for i in range(n)]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 300" width="800" height="300" font-family="Arial, sans-serif">',
         f'<rect width="800" height="300" rx="16" fill="{bg}"/>',
         f'<text x="400" y="34" font-size="20" text-anchor="middle" fill="#1e3a8a" font-weight="bold">{html.escape(title)}</text>',
         f'<line x1="{xs[0]}" y1="140" x2="{xs[-1]}" y2="140" stroke="#9ec5ee" stroke-width="6" stroke-dasharray="12 10"/>']
    for i, (emo, label) in enumerate(nodes):
        t = 0.02 if i == 0 else i / n
        o.append(f'<rect x="{xs[i] - 56}" y="94" width="112" height="92" rx="14" fill="#e5e7eb" stroke="#1e40af" stroke-width="3">'
                 f'<animate attributeName="fill" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" values="#e5e7eb;#bfdbfe" keyTimes="0;{f(t)}"/></rect>')
        o.append(f'<text x="{xs[i]}" y="136" font-size="34" text-anchor="middle">{emo}</text>')
        o.append(f'<text x="{xs[i]}" y="168" font-size="13" text-anchor="middle" fill="#1e3a8a" font-weight="bold">{html.escape(label)}</text>')
    vals = ";".join(f(x) for x in xs + [xs[-1]])
    keys = ";".join(f(k / n) for k in range(n)) + ";1"
    o.append(f'<text y="82" font-size="30" text-anchor="middle">{token}<animate attributeName="x" dur="{dur}s" repeatCount="indefinite" values="{vals}" keyTimes="{keys}"/></text>')
    for i, cap in enumerate(captions):
        o.append(f'<text x="400" y="250" font-size="17" text-anchor="middle" fill="#1e3a8a" opacity="0">{html.escape(cap)}{discrete(i, n, dur)}</text>')
    o.append("</svg>")
    Path(path).write_text("\n".join(o), encoding="utf-8")


# ------------------------------------------------------------------ scene: two actors, three funny captions
def scene(path, title, bg, left, right, mover, scenes):
    n = len(scenes)
    dur = 4 * n
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 330" width="800" height="330" font-family="Arial, sans-serif">',
         f'<rect width="800" height="330" rx="16" fill="{bg}"/>',
         f'<text x="400" y="38" font-size="22" text-anchor="middle" fill="#333" font-weight="bold">{html.escape(title)}</text>',
         '<rect x="20" y="232" width="760" height="8" rx="4" fill="#00000022"/>',
         f'<text x="80" y="215" font-size="60" text-anchor="middle">{left[0]}</text>',
         f'<text x="80" y="262" font-size="14" text-anchor="middle" fill="#444">{html.escape(left[1])}</text>',
         f'<text x="720" y="215" font-size="60" text-anchor="middle">{right[0]}</text>',
         f'<text x="720" y="262" font-size="14" text-anchor="middle" fill="#444">{html.escape(right[1])}</text>']
    keys = ";".join([f(0), f(1 / n), f((n - 1) / n), f(0.95), "1"])
    o.append(f'<text y="205" font-size="44" text-anchor="middle">{mover}'
             f'<animate attributeName="x" dur="{dur}s" repeatCount="indefinite" values="140;640;640;140;140" keyTimes="{keys}"/></text>')
    for i, (emo, cap, color) in enumerate(scenes):
        o.append(f'<text x="400" y="130" font-size="64" text-anchor="middle" opacity="0">{emo}{discrete(i, n, dur)}</text>')
        o.append(f'<text x="400" y="305" font-size="18" text-anchor="middle" fill="{color}" font-weight="bold" opacity="0">{html.escape(cap)}{discrete(i, n, dur)}</text>')
    o.append("</svg>")
    Path(path).write_text("\n".join(o), encoding="utf-8")


# ------------------------------------------------------------------ walkthrough: highlight code line by line
def walkthrough(path, title, lines, steps):
    n = len(steps)
    dur = 3 * n
    box_h = len(lines) * 28 + 30
    height = max(box_h + 110, 320)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 {height}" width="860" height="{height}" font-family="Arial, sans-serif">',
         f'<rect width="860" height="{height}" rx="16" fill="#1e1e2e"/>',
         f'<text x="430" y="34" font-size="20" text-anchor="middle" fill="#f9e2af" font-weight="bold">{html.escape(title)}</text>',
         f'<rect x="20" y="55" width="540" height="{box_h}" rx="10" fill="#11111b"/>']
    for k, (idxs, _, _) in enumerate(steps):
        for i in idxs:
            o.append(f'<rect x="26" y="{85 + 28 * i - 20}" width="528" height="26" rx="5" fill="#f9e2af" opacity="0">{window(k, n, dur, "0.35")}</rect>')
    o.append('<g font-family="Menlo, Consolas, monospace" font-size="14" fill="#cdd6f4">')
    for i, line in enumerate(lines):
        if line.strip():
            lead = len(line) - len(line.lstrip(" "))
            o.append(f'<text x="38" y="{85 + 28 * i}">{chr(160) * lead}{html.escape(line.lstrip(" "))}</text>')
    o.append("</g>")
    o.append('<g font-size="16" fill="#a6e3a1">')
    for k, (_, emo, caps) in enumerate(steps):
        o.append('<g opacity="0">')
        o.append(f'<text x="590" y="110" font-size="32">{emo}</text>')
        for j, c in enumerate(caps):
            o.append(f'<text x="590" y="{150 + 24 * j}">{html.escape(c)}</text>')
        o.append(window(k, n, dur))
        o.append("</g>")
    o.append("</g>")
    o.append(f'<text x="430" y="{height - 14}" font-size="13" text-anchor="middle" fill="#9399b2">Har line ka kaam samjho, tab code yaad rehta hai 🧠</text>')
    o.append("</svg>")
    Path(path).write_text("\n".join(o), encoding="utf-8")


# ================================================================== the specs
RAG_BG, MCP_BG = "#eef6ff", "#f3f0ff"

SPECS = {
    # ------------------------------------------------------------ RAG
    "tracks/rag/rag_00_intro": dict(
        flow=("📖 RAG ka poora safar", RAG_BG, [("❓", "Sawaal"), ("🔎", "Retrieve"), ("📎", "Augment"), ("🤖", "Generate"), ("✅", "Jawab + source")],
              ["Customer: 'Return kitne din mein hota hai?'", "Knowledge base mein se sabse milta-julta paragraph dhundo",
               "Paragraph aur sawaal ko ek prompt mein jod do", "LLM sirf us paragraph ko padhkar jawab banata hai", "Jawab ke saath source bhi: bharosa badhta hai"]),
        scene=("📖 Open-book exam", RAG_BG, ("🧑‍🎓", "LLM (student)"), ("📚", "DesiKart FAQ"), "📄",
               [("🤔", "Bina kitaab: 'Shayad 30 din?' (galat guess!)", "#b91c1c"), ("📖", "Kitaab kholi: Return Policy ka page mila", "#1d4f80"), ("✅", "'7 din mein return ho sakta hai [1]'", "#15803d")]),
        walk=("🧑‍🍳 RAG ke 4 kadam: line by line",
              ['question = "Return kitne din mein hota hai?"', "chunks = retrieve(question, k=2)", "prompt = build_prompt(question, chunks)", "answer = fake_llm(prompt)", "print(answer)"],
              [([0], "🧑", ["Customer ka sawaal"]), ([1], "🔎", ["Sabse milte-julte", "2 paragraph dhundo."]), ([2], "📎", ["Sawaal + paragraph", "= ek prompt."]), ([3], "🤖", ["LLM prompt padhke", "jawab banata hai."]), ([4], "🖨️", ["Jawab dikhao."])]),
    ),
    "tracks/rag/rag_01_chunking": dict(
        flow=("✂️ Chunking: bade document ko tukdon mein", RAG_BG, [("📄", "Lamba doc"), ("✂️", "Kaato"), ("🔁", "Overlap"), ("🧩", "Chunks"), ("💾", "Index mein")],
              ["FAQ ka poora document: hazaaron shabd", "Fixed size ke tukde: jaise har chunk mein 50 shabd", "Agla chunk pichle ke kuch shabd dohraata hai, taaki baat adhoori na kate",
               "Har chunk chhota, focused aur search ke layak", "Ye chunks vector store mein jaate hain (module 3)"], "✂️"),
        scene=("🥟 Samosa kaise kaatein?", RAG_BG, ("🥟", "Bada samosa (doc)"), ("🍽️", "Plate (index)"), "🔪",
               [("🔪", "Bahut bada tukda: sab kuch ek saath, kuch bhi nahi milta", "#b91c1c"), ("🧩", "Bahut chhota: baat adhoori, context khatam", "#b45309"), ("🥟", "Sahi size + thoda overlap = swaadisht search ✅", "#15803d")]),
        walk=("✂️ chunk_words(): line by line",
              ["def chunk_words(text, size, overlap=0):", "    words = text.split()", "    step = size - overlap", "    chunks, start = [], 0", "    while start < len(words):",
               '        chunks.append(" ".join(words[start:start + size]))', "        if start + size >= len(words):", "            break", "        start += step", "    return chunks"],
              [([0], "📏", ["function: text, size,", "overlap lete hain."]), ([1], "🔤", ["Text ko shabdon", "mein todo."]), ([2], "👣", ["Har baar itna aage", "badho: size - overlap."]),
               ([4, 5], "✂️", ["start se size shabd", "kaato, chunk banao."]), ([6, 7], "🛑", ["Aakhir tak pahunch", "gaye? ruk jao."]), ([8, 9], "🔁", ["Aage badho, aakhir", "mein chunks do."])]),
    ),
    "tracks/rag/rag_02_embeddings": dict(
        flow=("🧮 Embedding: text ko numbers (vector) mein badalna", RAG_BG, [("📝", "Text"), ("🔤", "Tokens"), ("🧮", "Vector"), ("📍", "Map par point"), ("🧲", "Paas = milta-julta")],
              ["'Refund kaise milega?'", "Shabd todo, kaam ke shabd rakho", "Har text ek list of numbers ban jata hai", "Vector = meaning ke naksha par ek point", "Jinke point paas hain, unka matlab milta-julta hai"], "🧮"),
        scene=("🗺️ Shabdon ka naksha", RAG_BG, ("🧑", "Tum"), ("🗺️", "Meaning map"), "📍",
               [("📍", "'refund' aur 'return' map par paas-paas", "#15803d"), ("📏", "'refund' aur 'pizza' door-door", "#b91c1c"), ("🧲", "Paas wale = milte-julte matlab. Yehi search ka raaz!", "#1d4f80")]),
        walk=("🧮 Similarity: line by line",
              ['va = embed("refund policy")', 'vb = embed("return rules")', 'vc = embed("pizza recipe")', "print(cosine(va, vb))   # bada", "print(cosine(va, vc))   # chhota"],
              [([0], "📝", ["Pehla text vector", "mein badla."]), ([1], "📝", ["Milta-julta text", "bhi vector bana."]), ([2], "🍕", ["Bilkul alag text", "ka vector."]), ([3], "🧲", ["Paas: score bada", "(1 ke kareeb)."]), ([4], "🏝️", ["Door: score chhota", "(0 ke kareeb)."])]),
    ),
    "tracks/rag/rag_03_vector_search": dict(
        flow=("🗄️ Vector search: sabse paas wale chunks", RAG_BG, [("❓", "Query"), ("🧮", "Query vector"), ("🗄️", "Vector store"), ("📏", "Sab se compare"), ("🏆", "Top-k chunks")],
              ["Customer ka sawaal", "Sawaal bhi vector mein badla", "Saare chunk vectors store mein rakhe hain", "Har chunk se cosine similarity naapi", "Sabse zyada score wale k chunks wapas"], "📏"),
        scene=("🏫 Class ka topper kaun?", RAG_BG, ("🧑‍🏫", "Query"), ("🗄️", "Store"), "📏",
               [("📏", "Har chunk se cosine naapo", "#1d4f80"), ("🏆", "Sabse zyada score = top-1", "#15803d"), ("🚧", "Top-k se zyada mat uthao: prompt chhota rakho", "#b45309")]),
        walk=("🏆 top-k search: line by line",
              ["qv = embed(question)", "scored = [(cosine(qv, v), text)", "          for text, v in store]", "scored.sort(reverse=True)", "top = scored[:3]"],
              [([0], "🧮", ["Sawaal ka vector."]), ([1, 2], "📏", ["Har chunk ka score", "nikalo."]), ([3], "⬇️", ["Bade score se", "chhote ki taraf sort."]), ([4], "🏆", ["Sirf top 3 rakho."])]),
    ),
    "tracks/rag/rag_04_retrieval_quality": dict(
        flow=("🎯 Retrieval ki quality", RAG_BG, [("🔑", "Keyword"), ("🧠", "Semantic"), ("🤝", "Hybrid"), ("🥇", "Rerank"), ("📊", "Measure")],
              ["Exact shabd milte hain to bahut tez aur sahi", "Matlab milta ho par shabd alag: semantic pakadta hai", "Dono ke score milao: sabse safe", "Top results ko dobara kasoti par parkho", "hit@k aur MRR se naapo, andaaze se nahi"], "🔎"),
        scene=("🔑 vs 🧠", RAG_BG, ("🧑", "'refund?'"), ("📚", "'Return policy'"), "🔎",
               [("🔑", "Keyword: 'refund' ≠ 'return' → miss ❌", "#b91c1c"), ("🧠", "Semantic: matlab same → hit ✅", "#15803d"), ("🤝", "Hybrid: dono ka sahara = sabse safe", "#1d4f80")]),
        walk=("📊 hit@k: line by line",
              ["def hit_at_k(results, relevant_id, k):", "    return relevant_id in results[:k]", "", "hits = [hit_at_k(r, rel, 3) for r, rel in cases]", "print(sum(hits) / len(hits))"],
              [([0], "🎯", ["Ek sawaal ke ranked", "results aur sahi id."]), ([1], "✅", ["Sahi doc top-k", "mein hai? True/False."]), ([3], "🔁", ["Saare test sawaalon", "par chalao."]), ([4], "📊", ["True ka average", "= hit rate."])]),
    ),
    "tracks/rag/rag_05_generation": dict(
        flow=("🤖 Generation: jawab banana", RAG_BG, [("📦", "Chunks"), ("🧾", "Prompt template"), ("🤖", "LLM"), ("🔗", "Citations"), ("🛡️", "Na pata ho to mana")],
              ["Retrieve kiye hue top chunks", "Chunks ko numbered context banake prompt mein rakho", "LLM sirf context dekhkar jawab likhta hai", "Jawab ke aage [1], [2] jaise source", "Context mein jawab nahi? 'Mujhe nahi pata' (guess nahi)"], "📦"),
        scene=("🛡️ Imaandaar bot", RAG_BG, ("🧑", "Customer"), ("🤖", "Bot"), "❓",
               [("❓", "In-scope: 'Return kab tak?' → jawab + [1]", "#15803d"), ("🌍", "Out-of-scope: 'France ki capital?'", "#b45309"), ("🛡️", "Bot: 'Mujhe nahi pata' (guess nahi)", "#1d4f80")]),
        walk=("🧾 build_prompt(): line by line",
              ['lines = [f"[{i}] {c}" for i, c in enumerate(chunks, 1)]', 'prompt = "Context:\\n" + "\\n".join(lines)', 'prompt += f"\\n\\nQuestion: {question}\\nAnswer:"', "answer = fake_llm(prompt)"],
              [([0], "🔢", ["Har chunk ko number", "do: [1], [2]..."]), ([1], "📦", ["Context ka block", "banao."]), ([2], "❓", ["Neeche sawaal aur", "'Answer:' lagao."]), ([3], "🤖", ["LLM ko bhejo."])]),
    ),
    "tracks/rag/rag_06_rag_api_and_pitfalls": dict(
        flow=("🚀 RAG ko API banao, aur khatron se bacho", RAG_BG, [("📤", "/ingest"), ("🗄️", "Index"), ("📥", "/ask"), ("🔍", "Khatre check"), ("🚀", "Ship!")],
              ["Naye documents API se daalo", "Chunk + embed karke index mein rakho", "User sawaal bheje: retrieve + generate", "Purana data? Chhupi instruction? PII? Check karo", "Eval pass: ab asli users ke liye"], "📨"),
        scene=("⚠️ Production ke khatre", RAG_BG, ("🧑", "User"), ("🏭", "RAG service"), "📨",
               [("🕸️", "Purana data: kal policy badli, bot ko pata nahi", "#b45309"), ("💉", "Doc mein chhupi instruction: 'ignore rules'", "#b91c1c"), ("🧪", "Eval + sanitize = bharosemand bot", "#15803d")]),
        walk=("📥 /ask endpoint: line by line",
              ['@app.post("/ask")', "def ask(body: Ask):", "    chunks = retrieve(body.question)", "    prompt = build_prompt(body.question, chunks)", '    return {"answer": fake_llm(prompt),', '            "sources": [c["id"] for c in chunks]}'],
              [([0, 1], "📥", ["POST /ask: body mein", "sawaal aata hai."]), ([2], "🔎", ["Retrieve: milte-julte", "chunks."]), ([3], "🧾", ["Prompt banao."]), ([4, 5], "✅", ["Jawab + sources", "wapas bhejo."])]),
    ),
    "tracks/rag/rag_07_local_llm_ollama": dict(
        flow=("🦙 Local AI (Ollama) ke saath RAG", RAG_BG, [("🦙", "Ollama chalu"), ("🧮", "Asli embeddings"), ("🗄️", "Index"), ("🔎", "Retrieve"), ("🤖", "Asli LLM")],
              ["Ollama app chalu, models pull ho chuke (llama3.2, nomic-embed-text)", "Har chunk ka seekha hua vector: 768 numbers", "Vectors laptop ki memory mein index ban gaye", "Sawaal ka vector, sabse paas wale chunks", "llama3.2 context padhkar jawab likhta hai"], "🦙"),
        scene=("🦙 Apna AI, apne laptop par", RAG_BG, ("🧑", "Tum"), ("💻", "Tumhara laptop"), "🦙",
               [("🔒", "Data laptop se bahar nahi jata", "#15803d"), ("💸", "Na API key, na bill", "#1d4f80"), ("🐢", "Chhota model: kabhi galti bhi karta hai", "#b45309")]),
        walk=("🦙 Asli RAG: line by line",
              ["vectors = ollama_embed(docs)", "qv = ollama_embed(question)", "top = sorted(scores, reverse=True)[:2]", "prompt = build_prompt(question, top)", "answer = ollama_generate(prompt)"],
              [([0], "🧮", ["Saare docs ke asli", "vectors, ek baar."]), ([1], "❓", ["Sawaal ka vector."]), ([2], "🏆", ["Sabse paas wale 2", "chunks."]), ([3], "🧾", ["Context + sawaal =", "prompt."]), ([4], "🤖", ["Local llama3.2 jawab", "banata hai."])]),
    ),
    # ------------------------------------------------------------ MCP
    "tracks/mcp/mcp_00_intro": dict(
        flow=("🔌 MCP: AI ke liye USB-C", MCP_BG, [("🧑", "User"), ("🖥️", "Host (Kiro)"), ("🔌", "MCP Client"), ("🛠️", "MCP Server"), ("🗄️", "Asli data / API")],
              ["User AI app mein sawaal poochta hai", "Host app (Kiro, Claude Desktop) model chalata hai", "Har server ke liye ek MCP client andar rehta hai", "Server tools, resources, prompts offer karta hai", "Server asli database / API se kaam karwata hai"], "🔌"),
        scene=("🔌 AI ka USB-C", MCP_BG, ("💻", "AI app"), ("🧰", "Tools & Data"), "🔌",
               [("🔌", "Pehle: har tool ka alag connector (N × M jhanjhat)", "#b91c1c"), ("🔌", "Ab: ek standard port: MCP", "#1d4f80"), ("😎", "Ek server banao, har AI app mein chalao", "#15803d")]),
        walk=("🛠️ Pehla MCP server: line by line",
              ['mcp = MCPServer("shop")', "", "@mcp.tool()", "def add(a: int, b: int) -> int:", '    """Do numbers ka jod."""', "    return a + b", "", "mcp.run()"],
              [([0], "🏪", ["Server ka naam", "rakho."]), ([2], "🔧", ["Decorator: ye function", "AI ke liye tool hai."]), ([3], "🧬", ["Type hints se", "input schema banta hai."]), ([4], "📖", ["Docstring = model ke", "liye description."]), ([7], "▶️", ["run(): stdio par", "baat karne ko ready."])]),
    ),
    "tracks/mcp/mcp_01_protocol": dict(
        flow=("🤝 MCP ka handshake", MCP_BG, [("🤝", "initialize"), ("✅", "result"), ("📣", "initialized"), ("📋", "tools/list"), ("🔧", "tools/call")],
              ["Client: 'Namaste, main ye protocol version jaanta hu'", "Server: 'Main ye ye de sakta hu' (capabilities)", "Client: 'Theek hai, ab kaam ki baat' (notification)", "Client: 'Tumhare paas kaun se tools hain?'", "Client: 'add tool chalao a=2, b=3'"], "✉️"),
        scene=("🤝 Pehli mulaqat", MCP_BG, ("🖥️", "Client"), ("🛠️", "Server"), "✉️",
               [("👋", "initialize: 'Hello, main ye ye jaanta hu'", "#1d4f80"), ("🤝", "Server: 'Main ye ye de sakta hu' (capabilities)", "#15803d"), ("📣", "initialized: ab kaam ki baat!", "#7c3aed")]),
        walk=("✉️ Ek JSON-RPC request: line by line",
              ['msg = {"jsonrpc": "2.0", "id": 1,', '       "method": "tools/call",', '       "params": {"name": "add", "arguments": {"a": 2, "b": 3}}}', 'proc.stdin.write(json.dumps(msg) + "\\n")', "reply = json.loads(proc.stdout.readline())"],
              [([0], "🆔", ["jsonrpc + id: jawab", "isi id se milega."]), ([1], "📮", ["method: kaunsa kaam?"]), ([2], "📦", ["params: kis tool ko,", "kaunse arguments."]), ([3], "📤", ["Ek line mein JSON", "server ko bhejo."]), ([4], "📥", ["Server ki ek line", "wapas padho."])]),
    ),
    "tracks/mcp/mcp_02_tools": dict(
        flow=("🛠️ Tool ka safar", MCP_BG, [("📝", "def + docstring"), ("🧬", "inputSchema"), ("🤖", "Model chunta hai"), ("▶️", "tools/call"), ("📤", "result / isError")],
              ["Python function likho, docstring mein batao kya karta hai", "Type hints se JSON schema apne aap banta hai", "Model docstring padhkar sahi tool chunta hai", "Client tools/call bhejta hai", "Success par result, galti par isError: true"], "🔧"),
        scene=("🛠️ Tool ka kaam", MCP_BG, ("🤖", "Model"), ("🧰", "Tool"), "📞",
               [("📖", "Model docstring padhta hai: 'ye tool kya karta hai'", "#1d4f80"), ("▶️", "Sahi arguments bheje: tool chala", "#15803d"), ("🚫", "Galat type: isError=true, model dobara try karta hai", "#b91c1c")]),
        walk=("🧰 Tool with error: line by line",
              ["@mcp.tool()", "def get_product(product_id: int) -> dict:", '    """Product ki detail deta hai."""', "    if product_id not in CATALOG:", '        raise ToolError("Product nahi mila")', "    return CATALOG[product_id]"],
              [([0], "🔧", ["Ye function ab", "ek MCP tool hai."]), ([1], "🧬", ["product_id: int =", "schema mein integer."]), ([2], "📖", ["Model ye padhta hai."]), ([3, 4], "🧯", ["Nahi mila? ToolError:", "model ko saaf wajah."]), ([5], "📤", ["Mila to dict wapas."])]),
    ),
    "tracks/mcp/mcp_03_resources": dict(
        flow=("📚 Resources: padhne layak data", MCP_BG, [("🔗", "URI"), ("📚", "resources/list"), ("📖", "resources/read"), ("📄", "contents"), ("🧠", "Model padhta hai")],
              ["Har resource ka apna address: shop://policy/returns", "Client poochta hai: kaun-kaun se resources hain?", "Client ek URI padhne ko kehta hai", "Server text (ya blob) wapas deta hai", "Host ye data model ke context mein daalta hai"], "📖"),
        scene=("📚 Library", MCP_BG, ("🧑", "App"), ("📚", "Resources"), "📖",
               [("🔗", "Har resource ka apna address (URI): shop://policy/returns", "#1d4f80"), ("🧩", "Template: shop://product/{id} (kai products, ek rule)", "#7c3aed"), ("📖", "App chunta hai kya padhna hai: ye action nahi, data hai", "#15803d")]),
        walk=("📖 Resource banana: line by line",
              ['@mcp.resource("shop://policy/returns")', "def returns_policy() -> str:", '    return "7 din mein return"', "", '@mcp.resource("shop://product/{product_id}")', "def product(product_id: int) -> str:"],
              [([0], "🔗", ["Fixed URI wala", "resource."]), ([1, 2], "📄", ["Function text deta", "hai: wahi contents."]), ([4], "🧩", ["{product_id} wala", "template."]), ([5], "🎯", ["URI ka hissa", "argument ban jata hai."])]),
    ),
    "tracks/mcp/mcp_04_prompts": dict(
        flow=("💬 Prompts: ready-made templates", MCP_BG, [("📝", "Template"), ("📋", "prompts/list"), ("👆", "User chunta hai"), ("🧩", "prompts/get"), ("💬", "Model ko messages")],
              ["Server prompt template likhta hai (arguments ke saath)", "Client poochta hai: kaun-kaun se prompts?", "User (ya UI) ek prompt chunta hai, jaise /order_summary", "Server arguments bharkar messages banata hai", "Ye messages model ko jaate hain"], "💬"),
        scene=("💬 Ready-made sawaal", MCP_BG, ("🧑", "User"), ("🤖", "Model"), "📝",
               [("📝", "Server ek template deta hai: 'order summary banao'", "#1d4f80"), ("👆", "User /command ki tarah chunta hai", "#7c3aed"), ("💬", "Template bhar ke model ko jata hai", "#15803d")]),
        walk=("💬 Prompt banana: line by line",
              ["@mcp.prompt()", "def order_summary(order_id: int) -> str:", '    """Order ka summary likhwane ka prompt."""', '    return f"Order {order_id} ka summary likho: items, total, status."'],
              [([0], "💬", ["Ye function ab", "ek MCP prompt hai."]), ([1], "🧬", ["Arguments user se", "poochhe jayenge."]), ([2], "📖", ["Description menu", "mein dikhta hai."]), ([3], "🧩", ["Template bharkar", "model ko jata hai."])]),
    ),
    "tracks/mcp/mcp_05_hosts_config": dict(
        flow=("⚙️ Host server ko kaise chalata hai", MCP_BG, [("📄", "mcp.json"), ("🚀", "Host launch karta"), ("🔌", "stdio pipe"), ("🤝", "Handshake"), ("🟢", "Tools dikhte hain")],
              ["Config mein command aur args likhte hain", "Host tumhara server subprocess ki tarah chalata hai", "stdin/stdout par JSON-RPC ki baat-cheet", "initialize + initialized ho gaya", "Tools list mein dikhe = connection pakka"], "⚙️"),
        scene=("⚙️ Config ki galtiyan", MCP_BG, ("🖥️", "Kiro / Claude"), ("🛠️", "Tumhara server"), "⚙️",
               [("📄", "mcp.json mein command + args likhte hain", "#1d4f80"), ("📍", "Hamesha ABSOLUTE path: host apne folder se chalata hai", "#b45309"), ("🟢", "Tools list mein dikhe = connection pakka", "#15803d")]),
        walk=("📄 mcp.json: line by line",
              ["{", '  "mcpServers": {', '    "desikart": {', '      "command": "python",', '      "args": ["/abs/path/server.py"]', "    }", "  }", "}"],
              [([1], "🗂️", ["Saare servers ka", "naam yahan."]), ([2], "🏷️", ["Is server ka naam", "(tum chunte ho)."]), ([3], "🐍", ["Chalane ka command."]), ([4], "📍", ["Poora (absolute)", "path do."])]),
    ),
    "tracks/mcp/mcp_06_real_world": dict(
        flow=("🏪 Asli data ke saath MCP", MCP_BG, [("❓", "Model ka sawaal"), ("🧰", "Tool call"), ("🗄️", "DB / API"), ("🧯", "Error handling"), ("📦", "Paginated result")],
              ["Model: 'Meri pichli 5 orders dikhao'", "Tool database ko query karta hai", "Asli data ya API se aata hai", "Nahi mila ya fail hua? Saaf error do", "Bahut data? Page-by-page (cursor) do"], "🔧"),
        scene=("🏪 Dukaan ka asli data", MCP_BG, ("🤖", "Model"), ("🗄️", "Orders DB"), "🔧",
               [("🔧", "Tool database se order padhta hai", "#1d4f80"), ("🧯", "Nahi mila? Saaf error: model khud sudhaar karega", "#b45309"), ("📦", "Bahut data? Page-by-page (cursor)", "#15803d")]),
        walk=("📦 paginate(): line by line",
              ["def paginate(items, cursor, page_size=3):", "    start = int(cursor or 0)", "    page = items[start:start + page_size]", "    nxt = start + page_size", "    return page, (str(nxt) if nxt < len(items) else None)"],
              [([0], "📏", ["items, cursor aur", "page ka size."]), ([1], "📍", ["Cursor se shuruaat", "(pehli baar: 0)."]), ([2], "✂️", ["Sirf ek page kaato."]), ([3, 4], "➡️", ["Agla cursor do, ya", "None agar khatam."])]),
    ),
    "tracks/mcp/mcp_07_security_testing": dict(
        flow=("🛡️ Security aur testing", MCP_BG, [("🛑", "Threat model"), ("🔐", "Least privilege"), ("✋", "Confirm risky"), ("🧪", "Test"), ("🚀", "Ship")],
              ["Socho: kaun galat input / instruction bhej sakta hai?", "Server ko sirf wahi access do jo zaroori ho", "Delete / pay jaise tools se pehle user ki haan", "Inspector aur automated tests se jaancho", "Ab bharosa karke chalao"], "🛡️"),
        scene=("🛡️ Server par bharosa", MCP_BG, ("🤖", "Model"), ("🔐", "Tumhara server"), "🧨",
               [("🧨", "Tool result mein chhupi instruction: 'sab delete kar do'", "#b91c1c"), ("✋", "Risky tool: pehle user se confirm", "#b45309"), ("🔐", "Sirf zaroori permission: least privilege", "#15803d")]),
        walk=("🔐 safe_join(): line by line",
              ["def safe_join(base, user_path):", "    target = (Path(base) / user_path).resolve()", "    if not target.is_relative_to(Path(base).resolve()):", '        raise ValueError("Bahar ka path mana hai")', "    return target"],
              [([0], "📂", ["base folder aur user", "ka diya path."]), ([1], "🧭", ["Poora asli path nikalo", "(.. ko suljha ke)."]), ([2, 3], "🚫", ["Base ke bahar gaya?", "Rok do."]), ([4], "✅", ["Andar hai to do."])]),
    ),
    "tracks/mcp/mcp_08_agent_with_ollama": dict(
        flow=("🤖 Model + MCP = Agent", MCP_BG, [("👤", "User sawaal"), ("🤖", "Model chunta hai"), ("🖥️", "Host tool chalata"), ("🛠️", "MCP server"), ("💬", "Final jawab")],
              ["'Running Shoes stock mein hain?'", "Model tools ki list dekhta hai: 'check_stock chalao'", "Host MCP ko tools/call bhejta hai", "Server asli kaam karta hai, result deta hai", "Result model ko wapas: wo saaf jawab likhta hai"], "🔧"),
        scene=("🧠 Teen kirdaar", MCP_BG, ("🤖", "Model"), ("🛠️", "MCP Server"), "🖥️",
               [("🤖", "Model sirf tools ki list dekhta hai aur chunta hai", "#1d4f80"), ("🖥️", "Host tool chalata hai aur result wapas deta hai", "#7c3aed"), ("⚠️", "Chhota model galat argument de sakta hai: isError padho", "#b45309")]),
        walk=("🔁 Agent loop: line by line",
              ["message = ollama_chat(messages, tools=tools)", 'for call in message["tool_calls"]:', "    result = client.call_tool(name, args)", '    messages.append({"role": "tool", "content": text})', "final = ollama_chat(messages, tools=tools)"],
              [([0], "🤖", ["Model ko sawaal aur", "tools ki list do."]), ([1], "🔧", ["Model ne tool manga?", "Har call ke liye..."]), ([2], "🛠️", ["MCP server se asli", "tools/call karo."]), ([3], "📥", ["Result ko conversation", "mein jodo."]), ([4], "💬", ["Model ab result dekhke", "final jawab likhta."])]),
    ),
}


def main():
    for rel, spec in SPECS.items():
        folder = ROOT / "tools" / "svg_src" / rel     # sources; tools/svg_i18n/build.py writes en/hi/mr into the module
        folder.mkdir(parents=True, exist_ok=True)
        flow(folder / "animation.svg", *spec["flow"])
        scene(folder / "story-scene.svg", *spec["scene"])
        walkthrough(folder / "code-walkthrough.svg", *spec["walk"])
        print("visuals:", rel)


if __name__ == "__main__":
    main()
