# 05 · Host और config: अपने server को Kiro / Claude से जोड़ें ⚙️

## 🎯 आप क्या सीखेंगे
- `command`, `args` और `env` के साथ `mcp.json` की प्रविष्टि लिखना।
- यह जानना कि Kiro, Claude Desktop और Cursor अपनी config कहाँ खोजते हैं।
- config की सबसे आम गलतियाँ और उनके समाधान पहचानना।
- ऐसे server को debug करना जो host में दिखाई नहीं देता।

## 📖 कहानी
DesiKart के एक developer ने server बनाया जो terminal में ठीक चलता है। लेकिन Kiro में **कोई tool दिखा ही नहीं**। 😤

तीन घंटे बाद कारण मिला: config में `"args": ["shop_server.py"]` लिखा था, यानी **relative path**। host (Kiro) server को **अपने फ़ोल्डर** से चलाता है, developer के project फ़ोल्डर से नहीं। फ़ाइल मिली ही नहीं, और server बिना कोई संदेश दिए बंद हो गया।

सीख: host को सब कुछ साफ़-साफ़ बताना पड़ता है: कौन सा command, कौन सी फ़ाइल, कौन से environment variables।

### 😄 मज़ेदार दृश्य
![config की गलतियाँ](story-scene.svg)

## 🎬 ऐनिमेशन
### ऐनिमेशन 1: host server को कैसे चलाता है
![Host का प्रवाह](animation.svg)

### ऐनिमेशन 2: config, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

## 👨‍🏫 तीन चरणों में config लिखें

### चरण 1 · न्यूनतम प्रविष्टि
```json
{
  "mcpServers": {
    "desikart": {
      "command": "/abs/path/to/venv/bin/python",
      "args": ["/abs/path/to/shop_server.py"]
    }
  }
}
```
**समझाइए:** host `command` को `args` के साथ subprocess के रूप में चलाता है और stdio पर JSON-RPC से उससे बात करता है। दोनों path **absolute** हैं।

**करके देखें:** terminal में वही command चलाएँ: `python /abs/path/to/shop_server.py`। उसे चुपचाप input की प्रतीक्षा करनी चाहिए।

### चरण 2 · environment variables जोड़ें
```json
{
  "mcpServers": {
    "desikart": {
      "command": "/abs/path/to/venv/bin/python",
      "args": ["/abs/path/to/shop_server.py"],
      "env": { "SHOP_MODE": "demo" }
    }
  }
}
```
**समझाइए:** सेटिंग और secrets `env` में रखे जाते हैं। उन्हें कोड और git से बाहर रखें।

### चरण 3 · फ़ाइल को वहाँ रखें जहाँ host उसे पढ़ता है
| Host | Config फ़ाइल |
|---|---|
| **Kiro** | workspace: `.kiro/settings/mcp.json`, या user: `~/.kiro/settings/mcp.json` |
| **Claude Desktop** | `claude_desktop_config.json` |
| **Cursor** | `.cursor/mcp.json` |

सभी में format लगभग एक जैसा है।

**करके देखें:** **▶ Demo** चलाएँ और सही config की तुलना relative path वाली config से करें।

## 🧠 मुख्य बातें
| Key | मतलब |
|---|---|
| `mcpServers` | सभी servers का dictionary (नाम आप चुनते हैं) |
| `command` | कौन सा प्रोग्राम चलाना है (`python`, `uvx`, `npx`, ...) |
| `args` | उस प्रोग्राम को दिए जाने वाले arguments (**script का पूरा path**) |
| `env` | environment variables (secrets यहीं, कोड में नहीं) |

### सबसे आम गलतियाँ
| गलती | लक्षण | समाधान |
|---|---|---|
| **Relative path** | server चुपचाप शुरू नहीं होता | **absolute** path |
| गलत Python | `ModuleNotFoundError: mcp` | venv वाले Python का पूरा path |
| server `print()` करता है | "invalid JSON" या connect नहीं होता | logs सिर्फ़ **stderr** पर |
| config बदलकर restart नहीं किया | पुराना server चल रहा है | host में server को **reconnect या restart** करें |
| कोड में secrets | leak का ख़तरा | `env` में रखें, git में न डालें |

### debug करने का तरीक़ा
1. terminal में ठीक वही command चलाएँ जो config में है (`python /abs/server.py`)। क्या वह चलता है?
2. **Inspector** से connect करें (इस Classroom में 🔌 Connect)। क्या tools दिखते हैं?
3. host के MCP logs पढ़ें।

## 🔁 प्रवाह
```mermaid
flowchart LR
    C[📄 mcp.json] --> H[🖥 Host]
    H -->|subprocess| S[🛠 python server.py]
    H <-->|stdin / stdout JSON-RPC| S
    S --> T[🟢 सूची में tools दिखते हैं]
```

## ▶️ चलाकर देखें
Classroom में इस मॉड्यूल का **▶ Demo** tab खोलें। यह आपकी मशीन के लिए **असली config** बनाता है, host की तरह server चलाता है (🟢 connected), और फिर **relative path** की गलती दिखाता है, जहाँ server **शुरू नहीं होता** (🔴)। terminal से चलाने के लिए:
```bash
cd tracks/mcp/mcp_05_hosts_config
python demo.py
```

## ✍️ अभ्यास (✍️ Exercise tab)
| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | `build_server_config(name, command, args, env)` | config बनाना |
| 2 | `merge_configs(base, override)` | global और project config मिलाना |
| 3 | `validate_config(cfg)` | गलतियाँ पकड़ना |

## 🧪 खुद करके देखें
1. demo की सही config को अपने absolute paths के साथ `.kiro/settings/mcp.json` में कॉपी करें।
2. `args` को relative path में बदलें और host logs में विफलता देखें।
3. server की एक कॉपी में `print("hello")` जोड़ें और देखें कि stdout साफ़ क्यों रहना चाहिए।

## 🎯 प्रश्नोत्तरी
1. relative path क्यों विफल होता है? *(host server को अपने working फ़ोल्डर से चलाता है।)*
2. secrets कहाँ रखें? *(`env` में, कोड या git में नहीं।)*
3. server connect नहीं हो रहा, पहला क़दम क्या है? *(वही command terminal में चलाएँ।)*
