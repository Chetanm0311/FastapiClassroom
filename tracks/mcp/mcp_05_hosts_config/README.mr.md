# 05 · Host आणि config: तुमचा server Kiro / Claude शी जोडा ⚙️

## 🎯 तुम्ही काय शिकाल
- `command`, `args` आणि `env` सह `mcp.json` ची नोंद लिहिणे.
- Kiro, Claude Desktop आणि Cursor त्यांची config कुठे शोधतात ते जाणून घेणे.
- config मधील सर्वात सामान्य चुका आणि त्यांचे उपाय ओळखणे.
- host मध्ये न दिसणाऱ्या server चे debug करणे.

## 📖 गोष्ट
DesiKart च्या एका developer ने server बनवला जो terminal मध्ये व्यवस्थित चालतो. पण Kiro मध्ये **एकही tool दिसला नाही**. 😤

तीन तासांनी कारण सापडले: config मध्ये `"args": ["shop_server.py"]` लिहिले होते, म्हणजे **relative path**. host (Kiro) server ला **स्वतःच्या फोल्डरमधून** चालवतो, developer च्या project फोल्डरमधून नाही. फाइल सापडलीच नाही आणि server कोणताही संदेश न देता बंद झाला.

शिकवण: host ला सगळे स्पष्टपणे सांगावे लागते: कोणता command, कोणती फाइल, कोणते environment variables.

### 😄 गमतीशीर प्रसंग
![config मधील चुका](story-scene.svg)

## 🎬 ॲनिमेशन
### ॲनिमेशन 1: host server कसा चालवतो
![Host चा प्रवाह](animation.svg)

### ॲनिमेशन 2: config, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

## 👨‍🏫 तीन टप्प्यांत config लिहा

### टप्पा 1 · किमान नोंद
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
**समजावून सांगा:** host `command` ला `args` सह subprocess म्हणून चालवतो आणि stdio वर JSON-RPC द्वारे त्याच्याशी बोलतो. दोन्ही path **absolute** आहेत.

**करून पाहा:** terminal मध्ये तोच command चालवा: `python /abs/path/to/shop_server.py`. तो शांतपणे input ची वाट पाहायला हवा.

### टप्पा 2 · environment variables जोडा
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
**समजावून सांगा:** सेटिंग्ज आणि secrets `env` मध्ये ठेवतात. ते कोड आणि git च्या बाहेर ठेवा.

### टप्पा 3 · फाइल host जिथे वाचतो तिथे ठेवा
| Host | Config फाइल |
|---|---|
| **Kiro** | workspace: `.kiro/settings/mcp.json`, किंवा user: `~/.kiro/settings/mcp.json` |
| **Claude Desktop** | `claude_desktop_config.json` |
| **Cursor** | `.cursor/mcp.json` |

सर्वांमध्ये format जवळजवळ सारखाच आहे.

**करून पाहा:** **▶ Demo** चालवा आणि योग्य config ची तुलना relative path असलेल्या config शी करा.

## 🧠 महत्त्वाचे मुद्दे
| Key | अर्थ |
|---|---|
| `mcpServers` | सर्व servers चा dictionary (नावे तुम्ही निवडता) |
| `command` | कोणता प्रोग्राम चालवायचा (`python`, `uvx`, `npx`, ...) |
| `args` | त्या प्रोग्रामला द्यायचे arguments (**script चा पूर्ण path**) |
| `env` | environment variables (secrets इथे, कोडमध्ये नाही) |

### सर्वात सामान्य चुका
| चूक | लक्षण | उपाय |
|---|---|---|
| **Relative path** | server शांतपणे सुरू होत नाही | **absolute** path |
| चुकीचा Python | `ModuleNotFoundError: mcp` | venv मधील Python चा पूर्ण path |
| server `print()` करतो | "invalid JSON" किंवा connect होत नाही | logs फक्त **stderr** वर |
| config बदलल्यावर restart नाही | जुना server चालू आहे | host मध्ये server **reconnect किंवा restart** करा |
| कोडमध्ये secrets | leak चा धोका | `env` मध्ये ठेवा, git मध्ये टाकू नका |

### debug कसे करावे
1. terminal मध्ये config मध्ये आहे तोच command चालवा (`python /abs/server.py`). तो चालतो का?
2. **Inspector** शी connect करा (या Classroom मध्ये 🔌 Connect). tools दिसतात का?
3. host चे MCP logs वाचा.

## 🔁 प्रवाह
```mermaid
flowchart LR
    C[📄 mcp.json] --> H[🖥 Host]
    H -->|subprocess| S[🛠 python server.py]
    H <-->|stdin / stdout JSON-RPC| S
    S --> T[🟢 यादीत tools दिसतात]
```

## ▶️ चालवून पाहा
Classroom मध्ये या मॉड्यूलचा **▶ Demo** tab उघडा. तो तुमच्या मशीनसाठी **खरी config** बनवतो, host प्रमाणे server चालवतो (🟢 connected), आणि मग **relative path** ची चूक दाखवतो, जिथे server **सुरू होत नाही** (🔴). terminal मधून चालवण्यासाठी:
```bash
cd tracks/mcp/mcp_05_hosts_config
python demo.py
```

## ✍️ सराव (✍️ Exercise tab)
| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | `build_server_config(name, command, args, env)` | config बनवणे |
| 2 | `merge_configs(base, override)` | global आणि project config एकत्र करणे |
| 3 | `validate_config(cfg)` | चुका पकडणे |

## 🧪 स्वतः करून पाहा
1. demo मधील योग्य config तुमच्या स्वतःच्या absolute paths सह `.kiro/settings/mcp.json` मध्ये कॉपी करा.
2. `args` relative path मध्ये बदला आणि host logs मधील अपयश पाहा.
3. server च्या एका प्रतीत `print("hello")` जोडा आणि stdout स्वच्छ का ठेवावे ते पाहा.

## 🎯 प्रश्नमंजुषा
1. relative path का अयशस्वी होतो? *(host server ला स्वतःच्या working फोल्डरमधून चालवतो.)*
2. secrets कुठे ठेवावे? *(`env` मध्ये, कोड किंवा git मध्ये नाही.)*
3. server connect होत नाही, पहिले पाऊल कोणते? *(तोच command terminal मध्ये चालवा.)*
