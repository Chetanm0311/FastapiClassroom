# 04 · "सख़्त सुरक्षा गार्ड" (Pydantic)

## 🎯 आप क्या सीखेंगे
- Pydantic `BaseModel` से request body का रूप बताना।
- `Field` से validation के नियम जोड़ना।
- `Literal` से मान सीमित करना और अपना `@field_validator` लिखना।
- अलग input और output model इस्तेमाल करना, ताकि गोपनीय जानकारी API से बाहर न जाए।
- एक model के अंदर दूसरे model और सूचियाँ रखना।

## 📖 कहानी
Chai Café का कारोबार बढ़ रहा है और काउंटर पर आने वाली ऑर्डर पर्चियाँ गड़बड़ होने लगी हैं। Chotu ने **Pydantic** नाम का एक गार्ड रखा है, जो दरवाज़े पर खड़ा होकर हर पर्ची जाँचता है:

- "कीमत `-50` है? आज नहीं।"
- "ग्राहक का नाम ख़ाली है? कृपया घर जाइए।"
- "ईमेल में `hello` लिखा है? यह ईमेल नहीं है।"
- बाहर जाते समय भी गार्ड देखता है कि मालिक का फ़ोन नंबर जैसी कोई गोपनीय बात café से बाहर न जाए।

ग़लत डेटा दरवाज़े पर ही रुक जाता है, इसलिए रसोई (आपके कोड) को हमेशा साफ़ डेटा ही मिलता है।

## 🎬 ऐनिमेशन
### 😄 कहानी का दृश्य
![गार्ड का फ़ॉर्म](story-scene.svg)

### 💂 गार्ड क्या करता है
![Pydantic गार्ड](animation.svg)

### 🧑‍🍳 Model, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

## 👨‍🏫 पाँच चरणों में बनाएँ
हर चरण विद्यार्थियों के साथ लाइव टाइप करें और आगे बढ़ने से पहले `/docs` में चलाकर देखें।

### चरण 1 · पहला model (सिर्फ़ types)
```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class DrinkIn(BaseModel):
    name: str
    price: float


@app.post("/drinks", status_code=201)
def add_drink(drink: DrinkIn):
    return {"added": drink}
```
**समझाइए:** `BaseModel` गार्ड को नियमों की किताब देता है। `price: float` का मतलब है कि सिर्फ़ संख्या स्वीकार होगी।

**करके देखें:** `{"name": "Chai", "price": "a lot"}` भेजें और `422` संदेश साथ मिलकर पढ़ें।

### चरण 2 · `Field` से नियम जोड़ें
```python
from pydantic import BaseModel, Field


class DrinkIn(BaseModel):
    name: str = Field(min_length=2, max_length=40)
    price: float = Field(gt=0, le=500)
```
**समझाइए:** `gt=0` का मतलब है 0 से बड़ा। `le=500` का मतलब है 500 या उससे कम। `min_length=2` का मतलब है कम से कम 2 अक्षर।

**करके देखें:** `price: -5` भेजें, फिर `price: 9999`।

### चरण 3 · तय मानों की सूची और अपना नियम
```python
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class DrinkIn(BaseModel):
    name: str = Field(min_length=2, max_length=40, examples=["Masala Chai"])
    price: float = Field(gt=0, le=500, description="Price in rupees")
    size: Literal["S", "M", "L"] = "M"

    @field_validator("name")
    @classmethod
    def no_water_please(cls, v: str) -> str:
        if v.lower() == "water":
            raise ValueError("We don't sell water. This is a café, not a tap.")
        return v.title()
```
**समझाइए:** `Literal` इन तीन मानों में से सिर्फ़ एक स्वीकार करता है। `field_validator` गार्ड का अपना निजी नियम है। वह मान को साफ़ भी कर सकता है: यहाँ वह नाम को title case में लौटाता है।

**करके देखें:** `"name": "water"` भेजें, फिर `"size": "XL"`।

### चरण 4 · अलग input और output model (पासवर्ड छिपाएँ)
```python
from pydantic import BaseModel, EmailStr, Field


class CustomerIn(BaseModel):
    name: str = Field(min_length=2)
    email: EmailStr
    password: str = Field(min_length=6)


class CustomerOut(BaseModel):
    id: int
    name: str
    email: EmailStr


@app.post("/customers", response_model=CustomerOut, status_code=201)
def register_customer(customer: CustomerIn):
    # The returned dict contains the password on purpose.
    # response_model filters it out before it reaches the client.
    return {"id": 1, **customer.model_dump()}
```
**समझाइए:** पासवर्ड अंदर आता है, पर बाहर कभी नहीं जाता। `response_model` निकास पर गार्ड की जाँच है।

**करके देखें:** response में पासवर्ड ढूँढें। वह वहाँ नहीं है। 🎉

### चरण 5 · Model के अंदर model (nested)
```python
class Address(BaseModel):
    street: str
    city: str


class OrderItem(BaseModel):
    drink: str
    qty: int = Field(default=1, ge=1, le=20)


class BigOrder(BaseModel):
    customer: str
    address: Address
    items: list[OrderItem] = Field(min_length=1)


@app.post("/big-orders")
def place_big_order(order: BigOrder):
    total_cups = sum(item.qty for item in order.items)
    return {"message": f"Delivering {total_cups} cups to {order.address.city} 🛵", "order": order}
```
**समझाइए:** कोई field ख़ुद एक model हो सकता है, या models की सूची। Pydantic हर स्तर जाँचता है, इसलिए `items` के भीतर गहरे में लिखी ग़लत `qty` भी दरवाज़े पर पकड़ ली जाती है।

**करके देखें:** यह body भेजें:
```json
{"customer": "Ravi", "address": {"street": "MG Road", "city": "Pune"},
 "items": [{"drink": "Chai", "qty": 2}, {"drink": "Coffee", "qty": 1}]}
```

> पूरा चलने योग्य कोड `main.py` में है।

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| `BaseModel` | गार्ड की **नियमों की किताब** 📕 |
| `Field(gt=0)` | "0 से **बड़ा** होना चाहिए" |
| `Literal` | **सिर्फ़ यही विकल्प** |
| `response_model` | **निकास पर जाँच** 🔍 |
| 422 | "फ़ॉर्म ग़लत भरा है, **वापस जाइए**" |

## 🔁 Request का प्रवाह
```mermaid
flowchart LR
    A[Client JSON] --> B{Pydantic गार्ड}
    B -->|अमान्य| C[422 + साफ़ error संदेश]
    B -->|मान्य| D[आपके function को साफ़ Python object मिलता है]
    D --> E[डेटा लौटाएँ]
    E --> F{response_model फ़िल्टर}
    F --> G[सुरक्षित JSON बाहर]
```

## 🧩 गार्ड की बेल्ट के औज़ार
| औज़ार | उदाहरण | मतलब |
|------|---------|---------|
| Types | `price: float` | संख्या होनी चाहिए |
| Optional | `note: str \| None = None` | छोड़ा जा सकता है |
| `Field` | `Field(gt=0, le=500)` | 0 से बड़ा, अधिकतम 500 |
| `min_length` | `Field(min_length=2)` | कम से कम 2 अक्षर |
| Nested model | `address: Address` | model के अंदर model |
| List | `items: list[Item]` | किसी चीज़ के कई मान |
| `Literal` / Enum | `size: Literal["S","M","L"]` | सिर्फ़ यही मान |
| Validator | `@field_validator("name")` | आपका अपना नियम |
| `response_model` | `response_model=DrinkOut` | बाहर जाने वाले डेटा को फ़िल्टर करें |

## ▶️ चलाकर देखें
```bash
cd 04_pydantic
uvicorn main:app --reload
```
फिर `http://127.0.0.1:8000/docs` खोलें।

## ✍️ अभ्यास: खुद लिखें (e-commerce)
Classroom (`http://127.0.0.1:9000`) में इस मॉड्यूल का **✍️ Exercise** tab खोलें। विषय है विक्रेता, ग्राहक और ऑर्डर के डेटा की validation। editor में कोड लिखें, **▶ Run tests** दबाएँ और ✅/❌ नतीजे पढ़ें।

| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | product के नियम (`Field`) | `gt`, `ge`, `min_length` |
| 2 | `Literal` श्रेणी और `@field_validator` | आपका अपना नियम |
| 3 | उपयोगकर्ता पंजीकृत करें और पासवर्ड छिपाएँ | input/output model |
| 4 | ऑर्डर: model के अंदर model | nested model, lists |

अटक जाएँ तो 💡 Hint देखें, और आख़िरी कदम के रूप में 👀 Solution। editor के नीचे **🔍 Try** बॉक्स में आप अपने कोड को कोई भी request भेज सकते हैं।

## 🧪 खुद करके देखें
1. `POST /drinks` को `price: -5` के साथ भेजें और error पढ़ें।
2. `POST /drinks` को नाम `"water"` के साथ भेजें।
3. `POST /customers` भेजें और जाँचें कि पासवर्ड response में **नहीं** है।
4. `POST /big-orders` को nested `address` और `items` की सूची के साथ भेजें।
5. `ge=0` वाला `calories` field जोड़ें।

## 🎯 प्रश्नोत्तरी
1. Validation विफल होने पर कौन सा status code मिलता है? *(422)*
2. `CustomerIn` और `CustomerOut` दोनों क्यों? *(ताकि पासवर्ड कभी लीक न हो)*
3. `model_dump()` किसलिए है? *(model को dict में बदलने के लिए)*
