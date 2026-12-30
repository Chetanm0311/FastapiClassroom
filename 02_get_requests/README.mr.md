# 02 · "मेन्यूमध्ये काय आहे?" (GET Requests)

## 🎯 तुम्ही काय शिकाल
- `GET` वापरून डेटा वाचणे आणि तो JSON म्हणून परत देणे.
- **path parameter** वापरून एखादी विशिष्ट वस्तू निवडणे (`/drinks/2`).
- **query parameters** वापरून यादी फिल्टर करणे (`/drinks?cold=true`).
- काही सापडले नाही तर योग्य `404` परत देणे.

## 📖 गोष्ट
Chai Café मध्ये सकाळची गर्दी आहे. ग्राहक कॅशियरला तीन प्रकारचे प्रश्न विचारत आहेत:

- "जे काही आहे ते सगळे दाखवा." → सर्व drinks ची यादी.
- "drink क्रमांक 2 मिळेल का?" → एक विशिष्ट drink, म्हणजे **path parameter**.
- "फक्त थंड drinks, ₹50 पेक्षा कमी." → फिल्टर केलेली यादी, म्हणजे **query parameters**.

यापैकी कोणताही प्रश्न मेन्यू बदलत नाही. मेन्यू पाहिल्याने मेन्यू बदलत नाही. `GET` चा नेमका हाच अर्थ आहे: **फक्त वाचणे**.

## 🎬 ॲनिमेशन 1: GET म्हणजे काय?
![GET म्हणजे संग्रहालय](get-museum.svg)

GET म्हणजे संग्रहालय. तुम्ही पाहू शकता, पण हात लावू शकत नाही. डेटा बदलण्याचे काम POST, PUT आणि DELETE करतात (मॉड्यूल 03).

## 🎬 ॲनिमेशन 2: URL चे भाग (path विरुद्ध query)
![Path विरुद्ध query](animation.svg)

## 🎬 ॲनिमेशन 3: GET चा कोड, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

## 👨‍🏫 GET API चार टप्प्यांत बनवा
प्रत्येक टप्पा विद्यार्थ्यांसोबत लाइव्ह टाइप करा आणि पुढे जाण्यापूर्वी `/docs` मध्ये चालवून पाहा.

### टप्पा 1 · सर्वात छोटा GET: संपूर्ण मेन्यू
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
**समजावून सांगा:** `@app.get("/drinks")` हा एक दिशादर्शक फलक आहे. client ने `GET /drinks` पाठवले की FastAPI त्याखालील function चालवतो. function जे परत देतो ते आपोआप JSON होते.

### टप्पा 2 · Path parameter: एक विशिष्ट drink
```python
@app.get("/drinks/{drink_id}")
def get_drink(drink_id: int):
    for drink in DRINKS:
        if drink["id"] == drink_id:
            return drink
```
**समजावून सांगा:** `{drink_id}` ही URL मधील रिकामी जागा आहे. type hint `: int` FastAPI ला सांगते की फक्त पूर्ण संख्या स्वीकारा आणि किंमत त्याच प्रकारात बदला.

**करून पाहा:** `/drinks/1` उघडा. नंतर `/drinks/banana` उघडून `422` error पाहा. तुम्ही validation चा एकही कोड लिहिला नाही; type hint ने ते काम केले.

### टप्पा 3 · "सापडले नाही" साठी 404
```python
from fastapi import HTTPException


@app.get("/drinks/{drink_id}")
def get_drink(drink_id: int):
    for drink in DRINKS:
        if drink["id"] == drink_id:
            return drink
    raise HTTPException(status_code=404, detail="Drink not found")
```
**समजावून सांगा:** loop ला काही सापडले नाही तर गप्प बसू नका. `HTTPException` उठवा, म्हणजे client ला स्पष्ट `404` आणि संदेश मिळेल.

**करून पाहा:** `/drinks/99` उघडा.

### टप्पा 4 · Query parameters: फिल्टर करणे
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
**समजावून सांगा:** जो function argument path मध्ये नाही तो आपोआप query parameter होतो. `= None` मुळे तो ऐच्छिक होतो, म्हणून फिल्टरशिवायही `/drinks` चालते.

**करून पाहा:** `/drinks?cold=true`, नंतर `/drinks?cold=true&max_price=50`.

> संपूर्ण चालणारा कोड `main.py` मध्ये आहे.

## 🧠 महत्त्वाचे मुद्दे
| संकल्पना | कशी लक्षात ठेवाल |
|---|---|
| `@app.get("/x")` | दुकानाबाहेरचा दिशादर्शक फलक 🪧 |
| `def` function | स्वयंपाकघरातील आचारी 👨‍🍳 |
| `return {...}` | ताट वाढणे; FastAPI त्याचे JSON करते 🍵 |
| Path parameter | **कोणते?** (drink क्रमांक 2) |
| Query parameter | **कसे?** (थंड, स्वस्त) |
| Type hint `: int` | दारावरचा पहारेकरी; चुकीचा प्रकार म्हणजे `422` 💂 |
| `HTTPException(404)` | "संपले आहे" असा फलक |

## 🔁 Request चा प्रवाह
```mermaid
flowchart LR
    R["GET /drinks?cold=true&max_price=50"] --> P{FastAPI URL वाचतो}
    P -->|path चा भाग| A["/drinks"]
    P -->|query चा भाग| B["cold=true, max_price=50"]
    A --> F[Function चालतो]
    B --> F
    F --> J[JSON response]
```

## 🧩 Path विरुद्ध query
| प्रकार | कसा दिसतो | कशासाठी | उदाहरण |
|---|---|---|---|
| Path parameter | `/drinks/2` | **एक resource** ओळखण्यासाठी | `GET /drinks/2` |
| Query parameter | `/drinks?cold=true` | **फिल्टर, क्रम, पाने** यासाठी | `GET /drinks?max_price=50` |

## ▶️ चालवून पाहा
```bash
cd 02_get_requests
uvicorn main:app --reload
```
नंतर `http://127.0.0.1:8000/docs` उघडा.

## ✍️ सराव: तुमचा स्वतःचा GET route लिहा
Classroom (`http://127.0.0.1:9000`) मध्ये या मॉड्यूलचा **✍️ Exercise** tab उघडा. तिथे built-in editor मध्ये फोन कॅटलॉगसाठी query-parameter फिल्टर लिहायचे आहेत. काहीही install करावे लागत नाही.

| पातळी | काम | नवीन संकल्पना |
|---|---|---|
| 1 | `?brand=samsung` ने फिल्टर | एक ऐच्छिक query parameter |
| 2 | `?min_price=` आणि `?max_price=` | `float` आणि 422 error |
| 3 | `?location=pune` | अनेक फिल्टर एकत्र |
| 4 👑 | `in_stock` आणि `limit` (बोनस: `Query(10, ge=1)`) | `bool`, default किंमत, `Query` |

कोड लिहा, **▶ Run tests** दाबा आणि ✅/❌ निकाल वाचा. अडल्यास 💡 Hint पाहा, आणि शेवटी 👀 Solution.

## 🧪 स्वतः करून पाहा
1. `GET /drinks`, नंतर `GET /drinks?cold=true`, नंतर `GET /drinks?cold=true&max_price=50` चालवा.
2. `GET /drinks/1`, नंतर `/drinks/99` (404), नंतर `/drinks/banana` (422) चालवा.
3. निकालांची संख्या मर्यादित करणारा `limit` query parameter (default 10) जोडा.

## 🎯 प्रश्नमंजुषा
1. Path की query: "drink क्रमांक 7 शोधा"? *(path)*
2. Path की query: "किमतीनुसार क्रम लावा"? *(query)*
3. `/drinks/banana` का अयशस्वी होते? *(type hint मध्ये `int` आहे)*
