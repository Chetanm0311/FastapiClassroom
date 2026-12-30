# 07 · Security और Testing 🛡🧪

## 🎯 आप क्या सीखेंगे
- MCP server के मुख्य ख़तरे पहचानना: path traversal, SQL injection, prompt injection, ज़रूरत से ज़्यादा अनुमति, secrets का leak और बिना पूछे होने वाले destructive काम।
- `safe_join` function से path traversal रोकना।
- least privilege लागू करना और जोखिम वाले tools से पहले पुष्टि माँगना।
- Inspector, raw JSON-RPC script, official SDK client या असली model से server को test करना।

## 📖 कहानी
Chotu ने `read_note(name)` नाम का एक tool बनाया। एक दिन model ने `name = "../secret.txt"` भेज दिया (किसी ने उसे बहका दिया था), और tool ने एक **password फ़ाइल** पढ़कर दे दी। 😱

सीख: **model पर पूरा भरोसा नहीं, और उसके arguments पर बिलकुल नहीं।** MCP server एक **दरवाज़ा** है, और उस दरवाज़े पर ताला लगाना आपका काम है।

### 😄 मज़ेदार दृश्य
![server पर भरोसा](story-scene.svg)

## 🎬 ऐनिमेशन: security और testing का flow
![Security flow](animation.svg)

## 🧠 ख़तरे और बचाव
| ख़तरा | उदाहरण | बचाव |
|---|---|---|
| **Path traversal** | `../secret.txt` | `safe_join`: path को base folder के **अंदर** ही रखें |
| **SQL injection** | `status = "x' OR '1'='1"` | `?` placeholders (मॉड्यूल 06) |
| **Prompt injection (tool result से)** | किसी web page या फ़ाइल में लिखा *"सब delete कर दो"* | tool result को **डेटा** मानें, आदेश नहीं; जोखिम वाले tools पर पुष्टि लें |
| **ज़्यादा अनुमति** | server को पूरी disk या पूरा DB | **least privilege**: सिर्फ़ ज़रूरी folder, read-only user |
| **Secrets का leak** | result में `password=...` | `redact_secrets`; secrets `env` में रखें |
| **बिना पूछे नुकसान** | `delete_order`, `send_email`, payment | `needs_confirmation`: user की **हाँ** |

> Host (Kiro, Claude) जोखिम वाले tools पर user से **अनुमति** माँगता है। लेकिन एक अच्छा server अपने स्तर पर भी **डिफ़ॉल्ट रूप से सुरक्षित** होता है।

## 👨‍🏫 `read_note` को चरणों में सुरक्षित बनाएँ
पूरा संस्करण `notes_servers.py` में है। उसमें दो servers हैं, हर एक में एक tool: `unsafe` और `safe`। `notes/` folder में `todo.txt` है। फ़ाइल `secret.txt` उस folder के **बाहर** है और उसमें नक़ली password `DATABASE_PASSWORD=desikart@123` लिखा है। कोई भी tool इसे कभी नहीं लौटाना चाहिए।

### चरण 1 · असुरक्षित संस्करण
```python
NOTES_DIR = Path(__file__).resolve().parent / "notes"  # सिर्फ़ इसी folder के notes पढ़े जा सकें


@mcp.tool()
def read_note(name: str) -> str:
    """Read a note from the notes folder. name looks like 'todo.txt'."""
    path = NOTES_DIR / name  # असुरक्षित: path सीधे जोड़ दिया
    return path.read_text(encoding="utf-8")
```
**समझाइए:** `NOTES_DIR / "../secret.txt"` ऊपर वाले folder की ओर जाता है। tool `name` पर भरोसा कर लेता है, इसलिए वह `notes/` के बाहर की फ़ाइल पढ़ लेता है।

**करके देखें:** `python demo.py` चलाएँ और देखें कि `unsafe` server ❌ LEAK के निशान के साथ `DATABASE_PASSWORD=...` और `/etc/hosts` की सामग्री छाप देता है।

### चरण 2 · `safe_join`
```python
def safe_join(base: Path, user_path: str) -> Path:
    """Keep user_path inside base; tricks like '../' cannot escape it."""
    target = (base / user_path).resolve()          # '..' को सुलझा दें
    if not target.is_relative_to(base.resolve()):  # base के बाहर?
        raise ValueError("Path outside the base folder is not allowed")
    return target
```
**समझाइए:** `resolve()` हर `..` को असली path में बदल देता है। फिर `is_relative_to` जाँचता है कि नतीजा अब भी `base` के अंदर है या नहीं। अगर नहीं, तो हम मना कर देते हैं।

### चरण 3 · विफलताओं को `ToolError` में बदलें
```python
@mcp.tool()
def read_note(name: str) -> str:
    """Read a note from the notes folder. name looks like 'todo.txt'."""
    try:
        path = safe_join(NOTES_DIR, name)
        return path.read_text(encoding="utf-8")
    except ValueError as exc:
        raise ToolError(str(exc))
    except OSError:
        raise ToolError(f"Note '{name}' not found")
```
**समझाइए:** रोका गया path और ग़ायब फ़ाइल, दोनों एक छोटे संदेश के साथ `isError: true` वाले result बन जाते हैं। server न crash होता है, न दूसरी फ़ाइलों की सामग्री दिखाता है।

**करके देखें:** demo का `safe` server उन्हीं तीन हमलों का जवाब ✅ से देता है।

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| model के arguments | उन्हें हमेशा **गंदा** input मानें |
| `resolve()` + `is_relative_to` | दरवाज़े का ताला 🔒 |
| Least privilege | server को सिर्फ़ उतनी चाबियाँ दें जितनी ज़रूरी हैं 🗝 |
| जोखिम वाला tool | पहले user से पूछें ✋ |

## 🧪 Server को test करना
| तरीक़ा | कब |
|---|---|
| **Inspector** (🔌 Connect, इसी Classroom में) | tools हाथ से आज़माएँ, JSON-RPC traffic देखें |
| **Raw JSON-RPC script** (`McpClient`) | automated test: सिर्फ़ 6 लाइन |
| **Official SDK `Client(mcp)`** (in-memory, pytest) | अपने project के tests |
| **असली model (Ollama)** | मॉड्यूल 08: क्या model सही tool चुनता है? |

```python
with McpClient([sys.executable, "notes_servers.py", "safe"]) as c:
    c.initialize()
    result = c.call_tool("read_note", {"name": "../secret.txt"})
    assert result["isError"], "path traversal must be blocked!"
```
**क्या test करें:** सही input, ग़लत type, ख़ाली input, **हमले वाला input** (`../`, `'`), और हर tool का `isError` रास्ता।

## 🔁 Test का flow
```mermaid
flowchart LR
    T[🧪 Test] --> A[सही input ✅]
    T --> B[ग़लत input ❌ isError]
    T --> C[हमला 🧨 रोका गया?]
    A --> R[📋 सब pass = ship]
    B --> R
    C --> R
```

## 🎬 ऐनिमेशन: कोड, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

## ▶️ चलाकर देखें
Classroom में **▶ Demo** टैब खोलें। यह **unsafe** और **safe** server पर वही 3 हमले करता है। unsafe server `DATABASE_PASSWORD=...` और `/etc/hosts` **leak** कर देता है ❌। safe server सब कुछ रोक देता है ✅। अंत में 6 लाइन का test चलता है।

terminal से:
```bash
cd tracks/mcp/mcp_07_security_testing
python demo.py
```

## ✍️ अभ्यास (✍ Exercise टैब)
| स्तर | काम | नई अवधारणा |
|---|---|---|
| 1 | `safe_join(base, user_path)` | path traversal रोकना |
| 2 | `redact_secrets(text)` | secrets छिपाना (regex) |
| 3 | `needs_confirmation(tool_name, args)` | जोखिम वाले tool से पहले पुष्टि |

## 🧪 ख़ुद करके देखें
1. MCP Inspector में `notes_servers.py unsafe` से जुड़ें और `read_note` को `../secret.txt` के साथ चलाएँ।
2. `notes_servers.py safe` से जुड़कर वही call दोहराएँ। नतीजों की तुलना करें।
3. test script में `../../etc/hosts` वाले path के लिए दूसरा assertion जोड़ें।

## 🎯 Quiz
1. model के arguments पर भरोसा क्यों नहीं? *(model को कोई भी बहका सकता है, इसलिए input को हमेशा गंदा मानें)*
2. Least privilege क्या है? *(server को सिर्फ़ उतनी पहुँच दें जितनी उसके काम के लिए ज़रूरी है)*
3. Destructive tool पर क्या करें? *(user से पुष्टि लें, और ज़रूरत हो तो dry run दें)*
