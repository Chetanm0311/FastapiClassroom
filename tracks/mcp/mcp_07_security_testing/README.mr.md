# 07 · Security आणि Testing 🛡🧪

## 🎯 तुम्ही काय शिकाल
- MCP server चे मुख्य धोके ओळखणे: path traversal, SQL injection, prompt injection, गरजेपेक्षा जास्त परवानगी, secrets चा leak आणि विचारल्याशिवाय होणारी destructive कामे.
- `safe_join` function ने path traversal थांबवणे.
- least privilege लागू करणे आणि धोकादायक tools आधी पुष्टी मागणे.
- Inspector, raw JSON-RPC script, official SDK client किंवा खऱ्या model ने server ची test करणे.

## 📖 गोष्ट
Chotu ने `read_note(name)` नावाचा एक tool बनवला. एके दिवशी model ने `name = "../secret.txt"` पाठवले (कोणीतरी त्याला भलत्या मार्गाला लावले होते), आणि tool ने एक **password फाइल** वाचून दिली. 😱

धडा: **model वर पूर्ण विश्वास नको, आणि त्याच्या arguments वर तर मुळीच नको.** MCP server हा एक **दरवाजा** आहे, आणि त्या दरवाजाला कुलूप लावणे तुमचे काम आहे.

### 😄 गमतीशीर प्रसंग
![server वर विश्वास](story-scene.svg)

## 🎬 ऍनिमेशन: security आणि testing चा flow
![Security flow](animation.svg)

## 🧠 धोके आणि बचाव
| धोका | उदाहरण | बचाव |
|---|---|---|
| **Path traversal** | `../secret.txt` | `safe_join`: path ला base folder च्या **आतच** ठेवा |
| **SQL injection** | `status = "x' OR '1'='1"` | `?` placeholders (मॉड्यूल 06) |
| **Prompt injection (tool result मधून)** | एखाद्या web page किंवा फाइलमध्ये लिहिले *"सगळे delete करा"* | tool result ला **डेटा** माना, आदेश नाही; धोकादायक tools वर पुष्टी घ्या |
| **जास्त परवानगी** | server ला पूर्ण disk किंवा पूर्ण DB | **least privilege**: फक्त आवश्यक folder, read-only user |
| **Secrets चा leak** | result मध्ये `password=...` | `redact_secrets`; secrets `env` मध्ये ठेवा |
| **विचारल्याशिवाय नुकसान** | `delete_order`, `send_email`, payment | `needs_confirmation`: user चा **होकार** |

> Host (Kiro, Claude) धोकादायक tools वर user कडून **परवानगी** मागतो. पण चांगला server स्वतःही **डिफॉल्टनुसार सुरक्षित** असतो.

## 👨‍🏫 `read_note` टप्प्याटप्प्याने सुरक्षित करा
संपूर्ण आवृत्ती `notes_servers.py` मध्ये आहे. त्यात दोन servers आहेत, प्रत्येकात एक tool: `unsafe` आणि `safe`. `notes/` folder मध्ये `todo.txt` आहे. `secret.txt` ही फाइल त्या folder च्या **बाहेर** आहे आणि तिच्यात बनावट password `DATABASE_PASSWORD=desikart@123` लिहिला आहे. कोणताही tool तो कधीही परत देऊ नये.

### टप्पा 1 · असुरक्षित आवृत्ती
```python
NOTES_DIR = Path(__file__).resolve().parent / "notes"  # फक्त याच folder मधील notes वाचता यावेत


@mcp.tool()
def read_note(name: str) -> str:
    """Read a note from the notes folder. name looks like 'todo.txt'."""
    path = NOTES_DIR / name  # असुरक्षित: path थेट जोडला
    return path.read_text(encoding="utf-8")
```
**समजावून सांगा:** `NOTES_DIR / "../secret.txt"` हा वरच्या folder कडे जातो. tool `name` वर विश्वास ठेवतो, म्हणून तो `notes/` च्या बाहेरची फाइल वाचतो.

**करून पाहा:** `python demo.py` चालवा आणि `unsafe` server ❌ LEAK च्या खुणेसह `DATABASE_PASSWORD=...` आणि `/etc/hosts` ची सामग्री छापतो हे पाहा.

### टप्पा 2 · `safe_join`
```python
def safe_join(base: Path, user_path: str) -> Path:
    """Keep user_path inside base; tricks like '../' cannot escape it."""
    target = (base / user_path).resolve()          # '..' सोडवून घ्या
    if not target.is_relative_to(base.resolve()):  # base च्या बाहेर?
        raise ValueError("Path outside the base folder is not allowed")
    return target
```
**समजावून सांगा:** `resolve()` प्रत्येक `..` ला खऱ्या path मध्ये बदलतो. मग `is_relative_to` निकाल अजूनही `base` च्या आत आहे का ते तपासतो. नसेल तर आपण नकार देतो.

### टप्पा 3 · अपयशांचे `ToolError` मध्ये रूपांतर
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
**समजावून सांगा:** अडवलेला path आणि गहाळ फाइल, दोन्ही छोट्या संदेशासह `isError: true` असलेले result बनतात. server crash होत नाही आणि इतर फाइल्सची सामग्रीही दाखवत नाही.

**करून पाहा:** demo मधील `safe` server त्याच तीन हल्ल्यांना ✅ ने उत्तर देतो.

## 🧠 महत्त्वाचे मुद्दे
| संकल्पना | कशी लक्षात ठेवाल |
|---|---|
| model चे arguments | त्यांना नेहमी **अस्वच्छ** input माना |
| `resolve()` + `is_relative_to` | दरवाजाचे कुलूप 🔒 |
| Least privilege | server ला फक्त तितक्याच चाव्या द्या ज्या आवश्यक आहेत 🗝 |
| धोकादायक tool | आधी user ला विचारा ✋ |

## 🧪 Server ची test करणे
| पद्धत | केव्हा |
|---|---|
| **Inspector** (🔌 Connect, याच Classroom मध्ये) | tools हाताने वापरून पाहा, JSON-RPC traffic पाहा |
| **Raw JSON-RPC script** (`McpClient`) | automated test: फक्त 6 ओळी |
| **Official SDK `Client(mcp)`** (in-memory, pytest) | स्वतःच्या project चे tests |
| **खरा model (Ollama)** | मॉड्यूल 08: model योग्य tool निवडतो का? |

```python
with McpClient([sys.executable, "notes_servers.py", "safe"]) as c:
    c.initialize()
    result = c.call_tool("read_note", {"name": "../secret.txt"})
    assert result["isError"], "path traversal must be blocked!"
```
**काय test करावे:** योग्य input, चुकीचा type, रिकामा input, **हल्ल्याचा input** (`../`, `'`), आणि प्रत्येक tool चा `isError` मार्ग.

## 🔁 Test चा flow
```mermaid
flowchart LR
    T[🧪 Test] --> A[योग्य input ✅]
    T --> B[चुकीचा input ❌ isError]
    T --> C[हल्ला 🧨 अडवला?]
    A --> R[📋 सगळे pass = ship]
    B --> R
    C --> R
```

## 🎬 ऍनिमेशन: कोड, ओळ-दर-ओळ
![कोडची उकल](code-walkthrough.svg)

## ▶️ चालवून पाहा
Classroom मधील **▶ Demo** टॅब उघडा. तो **unsafe** आणि **safe** server वर तेच 3 हल्ले करतो. unsafe server `DATABASE_PASSWORD=...` आणि `/etc/hosts` **leak** करतो ❌. safe server सगळे अडवतो ✅. शेवटी 6 ओळींची test चालते.

terminal मधून:
```bash
cd tracks/mcp/mcp_07_security_testing
python demo.py
```

## ✍️ सराव (✍ Exercise टॅब)
| पातळी | काम | नवी संकल्पना |
|---|---|---|
| 1 | `safe_join(base, user_path)` | path traversal थांबवणे |
| 2 | `redact_secrets(text)` | secrets लपवणे (regex) |
| 3 | `needs_confirmation(tool_name, args)` | धोकादायक tool आधी पुष्टी |

## 🧪 स्वतः करून पाहा
1. MCP Inspector मध्ये `notes_servers.py unsafe` शी जोडा आणि `read_note` ला `../secret.txt` द्या.
2. `notes_servers.py safe` शी जोडून तीच call पुन्हा करा. निकालांची तुलना करा.
3. test script मध्ये `../../etc/hosts` या path साठी दुसरे assertion जोडा.

## 🎯 Quiz
1. model च्या arguments वर विश्वास का नको? *(model ला कोणीही भलत्या मार्गाला लावू शकतो, म्हणून input नेहमी अस्वच्छ माना)*
2. Least privilege म्हणजे काय? *(server ला त्याच्या कामासाठी आवश्यक तितकीच पोहोच द्या)*
3. Destructive tool वर काय करावे? *(user कडून पुष्टी घ्या, आणि गरज असल्यास dry run द्या)*
