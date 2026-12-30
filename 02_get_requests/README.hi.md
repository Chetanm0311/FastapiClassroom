# 02 · "मेन्यू में क्या है?" (GET Requests)

## 🎯 आप क्या सीखेंगे
- `GET` से डेटा पढ़ना और उसे JSON के रूप में लौटाना।
- **path parameter** से एक ख़ास आइटम चुनना (`/drinks/2`)।
- **query parameters** से सूची को फ़िल्टर करना (`/drinks?cold=true`)।
- कुछ न मिलने पर सही `404` लौटाना।

## 📖 कहानी
Chai Café में सुबह की भीड़ है। ग्राहक कैशियर से तीन तरह के सवाल पूछ रहे हैं:

- "जो कुछ है, सब दिखाइए।" → सभी drinks की सूची।
- "क्या drink नंबर 2 मिलेगी?" → एक ख़ास drink, यानी **path parameter**।
- "सिर्फ़ ठंडी drinks, ₹50 से कम।" → फ़िल्टर की हुई सूची, यानी **query parameters**।

इनमें से कोई भी सवाल मेन्यू को बदलता नहीं। मेन्यू देखने से मेन्यू नहीं बदलता। यही `GET` का मतलब है: **सिर्फ़ पढ़ना**।

## 🎬 ऐनिमेशन 1: GET का मतलब क्या है?
![GET एक संग्रहालय है](get-museum.svg)

GET संग्रहालय की तरह है। आप देख सकते हैं, छू नहीं सकते। डेटा बदलने का काम POST, PUT और DELETE का है (मॉड्यूल 03)।

## 🎬 ऐनिमेशन 2: URL के हिस्से (path बनाम query)
![Path बनाम query](animation.svg)

## 🎬 ऐनिमेशन 3: GET का कोड, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

## 👨‍🏫 GET API चार चरणों में बनाएँ
हर चरण विद्यार्थियों के साथ लाइव टाइप करें और आगे बढ़ने से पहले `/docs` में चलाकर देखें।

### चरण 1 · सबसे छोटा GET: पूरा मेन्यू
```python
from fastapi import FastAPI

app = FastAPI()

DRINKS = [
    {"id": 1, "name": "Masala Chai", "price": 20.0, "cold": False},
    {"id": 2, "name": "Cold Coffee", "price": 60.0, "cold": True},
]


@app.get("/drinks")
def list_drinks():
    return DRINKS
```
**समझाइए:** `@app.get("/drinks")` एक संकेत-पट्ट है। जब कोई client `GET /drinks` भेजता है, FastAPI उसके नीचे वाला function चलाता है। function जो लौटाता है, वह अपने आप JSON बन जाता है।

### चरण 2 · Path parameter: एक ख़ास drink
```python
@app.get("/drinks/{drink_id}")
def get_drink(drink_id: int):
    for drink in DRINKS:
        if drink["id"] == drink_id:
            return drink
```
**समझाइए:** `{drink_id}` URL में एक खाली जगह है। type hint `: int` FastAPI को बताता है कि सिर्फ़ पूर्ण संख्या स्वीकार करे और मान को उसी प्रकार में बदल दे।

**करके देखें:** `/drinks/1` खोलें। फिर `/drinks/banana` खोलकर `422` error देखें। आपने validation का कोई कोड नहीं लिखा; type hint ने यह काम किया।

### चरण 3 · "नहीं मिला" पर 404
```python
from fastapi import HTTPException


@app.get("/drinks/{drink_id}")
def get_drink(drink_id: int):
    for drink in DRINKS:
        if drink["id"] == drink_id:
            return drink
    raise HTTPException(status_code=404, detail="Drink not found")
```
**समझाइए:** अगर loop को कुछ नहीं मिला, तो चुप न रहें। `HTTPException` उठाएँ ताकि client को साफ़ `404` और संदेश मिले।

**करके देखें:** `/drinks/99` खोलें।

### चरण 4 · Query parameters: फ़िल्टर करना
```python
@app.get("/drinks")
def list_drinks(cold: bool | None = None, max_price: float | None = None):
    result = DRINKS
    if cold is not None:
        result = [d for d in result if d["cold"] == cold]
    if max_price is not None:
        result = [d for d in result if d["price"] <= max_price]
    return result
```
**समझाइए:** जो function argument path में नहीं है, वह अपने आप query parameter बन जाता है। `= None` उसे वैकल्पिक बनाता है, इसलिए बिना फ़िल्टर के `/drinks` भी चलता है।

**करके देखें:** `/drinks?cold=true`, फिर `/drinks?cold=true&max_price=50`।

> पूरा चलने योग्य कोड `main.py` में है।

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| `@app.get("/x")` | दुकान के बाहर लगा संकेत-पट्ट 🪧 |
| `def` function | रसोई के अंदर का रसोइया 👨‍🍳 |
| `return {...}` | थाली परोसना; FastAPI उसे JSON बना देता है 🍵 |
| Path parameter | **कौन सा?** (drink नंबर 2) |
| Query parameter | **कैसा?** (ठंडा, सस्ता) |
| Type hint `: int` | गेट का पहरेदार; गलत प्रकार पर `422` 💂 |
| `HTTPException(404)` | "ख़त्म हो गया" की तख़्ती |

## 🔁 Request का प्रवाह
```mermaid
flowchart LR
    R["GET /drinks?cold=true&max_price=50"] --> P{FastAPI URL पढ़ता है}
    P -->|path वाला हिस्सा| A["/drinks"]
    P -->|query वाला हिस्सा| B["cold=true, max_price=50"]
    A --> F[Function चलता है]
    B --> F
    F --> J[JSON response]
```

## 🧩 Path बनाम query
| प्रकार | कैसा दिखता है | किसलिए | उदाहरण |
|---|---|---|---|
| Path parameter | `/drinks/2` | **एक resource** पहचानने के लिए | `GET /drinks/2` |
| Query parameter | `/drinks?cold=true` | **फ़िल्टर, क्रम, पन्ने** के लिए | `GET /drinks?max_price=50` |

## ▶️ चलाकर देखें
```bash
cd 02_get_requests
uvicorn main:app --reload
```
फिर `http://127.0.0.1:8000/docs` खोलें।

## ✍️ अभ्यास: अपना GET route खुद लिखें
Classroom (`http://127.0.0.1:9000`) में इस मॉड्यूल का **✍️ Exercise** tab खोलें। वहाँ built-in editor में फ़ोन कैटलॉग के लिए query-parameter फ़िल्टर लिखने हैं। कुछ install करने की ज़रूरत नहीं।

| स्तर | काम | नई अवधारणा |
|---|---|---|
| 1 | `?brand=samsung` से फ़िल्टर | एक वैकल्पिक query parameter |
| 2 | `?min_price=` और `?max_price=` | `float` और 422 error |
| 3 | `?location=pune` | कई फ़िल्टर एक साथ |
| 4 👑 | `in_stock` और `limit` (बोनस: `Query(10, ge=1)`) | `bool`, default मान, `Query` |

कोड लिखें, **▶ Run tests** दबाएँ और ✅/❌ नतीजे पढ़ें। अटक जाएँ तो 💡 Hint देखें, और आख़िर में 👀 Solution।

## 🧪 खुद करके देखें
1. `GET /drinks`, फिर `GET /drinks?cold=true`, फिर `GET /drinks?cold=true&max_price=50` चलाएँ।
2. `GET /drinks/1`, फिर `/drinks/99` (404), फिर `/drinks/banana` (422) चलाएँ।
3. एक `limit` query parameter (default 10) जोड़ें जो नतीजों की संख्या सीमित करे।

## 🎯 प्रश्नोत्तरी
1. Path या query: "drink नंबर 7 ढूँढना"? *(path)*
2. Path या query: "कीमत के हिसाब से क्रम"? *(query)*
3. `/drinks/banana` क्यों विफल होता है? *(type hint में `int` लिखा है)*
