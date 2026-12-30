# 01 · पहला ग्राहक बोला "चाय!" (Hello FastAPI)

## 🎯 आप क्या सीखेंगे
- एक FastAPI application और अपना पहला **endpoint** बनाना।
- `uvicorn` से development server चलाना।
- दूसरा route जोड़ना और server को अपने आप reload होते देखना।
- `/docs` पर मुफ़्त interactive documentation खोलना।

## 📖 कहानी
Chotu ने अभी-अभी Chai Café खोला है। पहला ग्राहक अंदर आता है और पुकारता है, "चाय!"। café को जवाब देना होगा। यही एक पुकार और एक जवाब आपका पहला **endpoint** है।

आगे के मॉड्यूल में Chotu का café इसी एक अभिवादन से बढ़कर पूरा ऑर्डर सिस्टम बन जाएगा।

## 🎬 ऐनिमेशन 1: कहानी का दृश्य
![पहला ग्राहक](story-scene.svg)

## 🎬 ऐनिमेशन 2: request का सफ़र
![Request का प्रवाह](animation.svg)

## 🎬 ऐनिमेशन 3: कोड, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

## 👨‍🏫 ऐप तीन चरणों में बनाएँ
हर चरण विद्यार्थियों के साथ मिलकर टाइप करें। कॉपी-पेस्ट न करें।

### चरण 1 · सबसे छोटा API
```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Welcome to Chai Café ☕"}
```
**समझाइए:** `app` हमारा café है। `@app.get("/")` दुकान के बाहर लगा संकेत-पट्ट है: जब कोई client `/` पर `GET` request भेजता है, FastAPI उसके नीचे वाला function चलाता है। लौटाया गया `dict` परोसी गई थाली है, और FastAPI उसे JSON में बदल देता है।

### चरण 2 · Server चालू करें
```bash
cd 01_hello_fastapi
uvicorn main:app --reload
```
**समझाइए:** `main:app` का मतलब है "फ़ाइल `main.py` में मौजूद `app` object"। `--reload` हर बार फ़ाइल सहेजने पर server को अपने आप दोबारा चालू कर देता है।

**करके देखें:** browser में `http://127.0.0.1:8000/` और `http://127.0.0.1:8000/docs` खोलें।

### चरण 3 · दूसरा route जोड़ें
```python
@app.get("/about")
def about():
    return {"name": "Chai Café", "open": "7am - 10pm", "owner": "Chotu"}
```
**समझाइए:** हर route एक decorator और एक function से बनता है। FastAPI इन सबको एक ही `app` में रखता है।

**करके देखें:** फ़ाइल सहेजें और `http://127.0.0.1:8000/about` खोलें। server दोबारा चालू नहीं करना पड़ा। 😎

> पूरा चलने योग्य संस्करण `main.py` में है। उसमें app को `title` और `description` भी दिए गए हैं, जो `/docs` में दिखते हैं।

### 😅 आम गलतियाँ
| Error | मतलब | समाधान |
|---|---|---|
| `Error loading ASGI app` | server गलत फ़ोल्डर से चालू किया गया | पहले `cd 01_hello_fastapi` चलाएँ |
| `Not Found` | URL गलत है | `/` या `/about` आज़माएँ |
| कोई बदलाव नहीं दिखता | फ़ाइल सहेजी नहीं गई | `Cmd+S` (या `Ctrl+S`) दबाएँ |

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| `app = FastAPI()` | खुद café ☕ |
| `@app.get("/")` | दुकान के बाहर का संकेत-पट्ट 🪧 |
| decorator के नीचे का function | ऑर्डर संभालने वाला रसोइया 👨‍🍳 |
| लौटाया गया `dict` | परोसी गई थाली; FastAPI उसे JSON बना देता है 🍽️ |
| `--reload` | हर बदलाव के बाद café अपने आप दोबारा खुल जाता है |
| `/docs` | मुफ़्त interactive documentation (Swagger UI) |

## 🔁 Request का प्रवाह
```mermaid
sequenceDiagram
    participant Customer as ग्राहक
    participant FastAPI
    Customer->>FastAPI: GET /
    FastAPI->>FastAPI: read_root() चलाता है
    FastAPI-->>Customer: {"message": "Welcome to Chai Café ☕"}
```

## ▶️ चलाकर देखें
```bash
cd 01_hello_fastapi
uvicorn main:app --reload
```
फिर खोलें:
- `http://127.0.0.1:8000/` आपके JSON response के लिए।
- `http://127.0.0.1:8000/docs` interactive documentation (Swagger UI) के लिए।
- `http://127.0.0.1:8000/redoc` उसी documentation को दूसरे रूप में देखने के लिए।

## ✍️ अभ्यास: खुद लिखें (e-commerce)
Classroom (`http://127.0.0.1:9000`) में इस मॉड्यूल का **✍️ Exercise** tab खोलें। थीम DesiKart नाम का एक ऑनलाइन स्टोर है, और आप उसके पहले route लिखते हैं। editor में कोड लिखें, **▶ Run tests** दबाएँ और ✅/❌ नतीजे पढ़ें।

| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | `GET /` पर स्वागत संदेश | आपका पहला route |
| 2 | एक `/about` पन्ना | dict लौटाना |
| 3 | `/deals` की सूची और `/health` | सूची लौटाना, कई route |

अटक जाएँ तो 💡 Hint देखें, और आख़िर में 👀 Solution। editor के नीचे **🔍 Try** बॉक्स में आप अपने कोड को कोई भी request भेज सकते हैं।

## 🧪 खुद करके देखें
1. संदेश बदलें और फ़ाइल सहेजें। browser को refresh करें।
2. `/about` route बदलें ताकि वह café का बंद रहने वाला दिन भी लौटाए।
3. एक route `def` से और दूसरा `async def` से लिखें। दोनों चलते हैं। अभी `def` का इस्तेमाल करें।

## 🎯 प्रश्नोत्तरी
1. `--reload` क्या करता है? *(फ़ाइल सहेजते ही server को अपने आप दोबारा चालू करता है)*
2. मुफ़्त documentation किस URL पर मिलता है? *(`/docs`)*
3. आपके function का लौटाया `dict` FastAPI क्या करता है? *(उसे JSON में बदल देता है)*
