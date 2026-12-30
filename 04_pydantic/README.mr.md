# 04 · "कडक सुरक्षा रक्षक" (Pydantic)

## 🎯 तुम्ही काय शिकाल
- Pydantic `BaseModel` वापरून request body चे स्वरूप सांगणे.
- `Field` वापरून validation चे नियम जोडणे.
- `Literal` ने मूल्ये मर्यादित करणे आणि स्वतःचा `@field_validator` लिहिणे.
- वेगवेगळे input आणि output model वापरणे, म्हणजे गोपनीय माहिती API बाहेर जात नाही.
- एका model मध्ये दुसरे model आणि याद्या ठेवणे.

## 📖 गोष्ट
Chai Café चा व्यवसाय वाढतोय आणि काउंटरवर येणाऱ्या ऑर्डर चिठ्ठ्या गोंधळाच्या होऊ लागल्या आहेत. Chotu ने **Pydantic** नावाचा एक रक्षक ठेवला आहे. तो दारात उभा राहून प्रत्येक चिठ्ठी तपासतो:

- "किंमत `-50` आहे? आज नाही."
- "ग्राहकाचे नाव रिकामे आहे? कृपया घरी जा."
- "ईमेलमध्ये `hello` लिहिले आहे? हा ईमेल नाही."
- बाहेर जाताना सुद्धा रक्षक पाहतो की मालकाचा फोन नंबर यांसारखी कोणतीही गोपनीय गोष्ट café बाहेर जात नाही.

चुकीचा डेटा दारातच थांबतो, त्यामुळे स्वयंपाकघराला (तुमच्या कोडला) नेहमी स्वच्छ डेटाच मिळतो.

## 🎬 ॲनिमेशन
### 😄 गोष्टीतील दृश्य
![रक्षकाचा फॉर्म](story-scene.svg)

### 💂 रक्षक काय करतो
![Pydantic रक्षक](animation.svg)

### 🧑‍🍳 Model, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

## 👨‍🏫 पाच टप्प्यांत बनवा
प्रत्येक टप्पा विद्यार्थ्यांसोबत लाइव्ह टाइप करा आणि पुढे जाण्यापूर्वी `/docs` मध्ये चालवून पाहा.

### टप्पा 1 · पहिले model (फक्त types)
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
**समजावून सांगा:** `BaseModel` रक्षकाला नियमांचे पुस्तक देते. `price: float` म्हणजे फक्त संख्या स्वीकारली जाईल.

**करून पाहा:** `{"name": "Chai", "price": "a lot"}` पाठवा आणि `422` संदेश एकत्र वाचा.

### टप्पा 2 · `Field` ने नियम जोडा
```python
from pydantic import BaseModel, Field


class DrinkIn(BaseModel):
    name: str = Field(min_length=2, max_length=40)
    price: float = Field(gt=0, le=500)
```
**समजावून सांगा:** `gt=0` म्हणजे 0 पेक्षा मोठे. `le=500` म्हणजे 500 किंवा त्यापेक्षा कमी. `min_length=2` म्हणजे किमान 2 अक्षरे.

**करून पाहा:** `price: -5` पाठवा, नंतर `price: 9999`.

### टप्पा 3 · ठरावीक मूल्यांची यादी आणि स्वतःचा नियम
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
**समजावून सांगा:** `Literal` या तीनपैकी फक्त एकच मूल्य स्वीकारते. `field_validator` हा रक्षकाचा स्वतःचा खास नियम आहे. तो मूल्य स्वच्छही करू शकतो: इथे तो नाव title case मध्ये परत देतो.

**करून पाहा:** `"name": "water"` पाठवा, नंतर `"size": "XL"`.

### टप्पा 4 · वेगळे input आणि output model (पासवर्ड लपवा)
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
**समजावून सांगा:** पासवर्ड आत येतो, पण बाहेर कधीच जात नाही. `response_model` म्हणजे बाहेर पडताना रक्षकाची तपासणी.

**करून पाहा:** response मध्ये पासवर्ड शोधा. तो तिथे नाही. 🎉

### टप्पा 5 · Model मध्ये model (nested)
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
**समजावून सांगा:** एखादे field स्वतःच एक model असू शकते, किंवा models ची यादी. Pydantic प्रत्येक पातळी तपासते, त्यामुळे `items` च्या आत खोलवर लिहिलेली चुकीची `qty` सुद्धा दारातच पकडली जाते.

**करून पाहा:** ही body पाठवा:
```json
{"customer": "Ravi", "address": {"street": "MG Road", "city": "Pune"},
 "items": [{"drink": "Chai", "qty": 2}, {"drink": "Coffee", "qty": 1}]}
```

> संपूर्ण चालणारा कोड `main.py` मध्ये आहे.

## 🧠 महत्त्वाचे मुद्दे
| संकल्पना | कशी लक्षात ठेवाल |
|---|---|
| `BaseModel` | रक्षकाचे **नियमांचे पुस्तक** 📕 |
| `Field(gt=0)` | "0 पेक्षा **मोठे** हवे" |
| `Literal` | **फक्त हेच पर्याय** |
| `response_model` | **बाहेर पडतानाची तपासणी** 🔍 |
| 422 | "फॉर्म चुकीचा भरला आहे, **परत जा**" |

## 🔁 Request चा प्रवाह
```mermaid
flowchart LR
    A[Client JSON] --> B{Pydantic रक्षक}
    B -->|अवैध| C[422 + स्पष्ट error संदेश]
    B -->|वैध| D[तुमच्या function ला स्वच्छ Python object मिळतो]
    D --> E[डेटा परत द्या]
    E --> F{response_model फिल्टर}
    F --> G[सुरक्षित JSON बाहेर]
```

## 🧩 रक्षकाच्या पट्ट्यातील साधने
| साधन | उदाहरण | अर्थ |
|------|---------|---------|
| Types | `price: float` | संख्या असली पाहिजे |
| Optional | `note: str \| None = None` | वगळता येते |
| `Field` | `Field(gt=0, le=500)` | 0 पेक्षा मोठे, कमाल 500 |
| `min_length` | `Field(min_length=2)` | किमान 2 अक्षरे |
| Nested model | `address: Address` | model मध्ये model |
| List | `items: list[Item]` | एखाद्या गोष्टीची अनेक मूल्ये |
| `Literal` / Enum | `size: Literal["S","M","L"]` | फक्त हीच मूल्ये |
| Validator | `@field_validator("name")` | तुमचा स्वतःचा नियम |
| `response_model` | `response_model=DrinkOut` | बाहेर जाणारा डेटा फिल्टर करा |

## ▶️ चालवून पाहा
```bash
cd 04_pydantic
uvicorn main:app --reload
```
नंतर `http://127.0.0.1:8000/docs` उघडा.

## ✍️ सराव: स्वतः लिहा (e-commerce)
Classroom (`http://127.0.0.1:9000`) मध्ये या मॉड्यूलचा **✍️ Exercise** tab उघडा. विषय आहे विक्रेता, ग्राहक आणि ऑर्डर यांच्या डेटाची validation. editor मध्ये कोड लिहा, **▶ Run tests** दाबा आणि ✅/❌ निकाल वाचा.

| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | product चे नियम (`Field`) | `gt`, `ge`, `min_length` |
| 2 | `Literal` श्रेणी आणि `@field_validator` | तुमचा स्वतःचा नियम |
| 3 | वापरकर्ता नोंदवा आणि पासवर्ड लपवा | input/output model |
| 4 | ऑर्डर: model मध्ये model | nested model, lists |

अडल्यास 💡 Hint पाहा, आणि शेवटचा पर्याय म्हणून 👀 Solution. editor च्या खालील **🔍 Try** box मध्ये तुम्ही तुमच्या कोडला कोणतीही request पाठवू शकता.

## 🧪 स्वतः करून पाहा
1. `POST /drinks` ला `price: -5` सह पाठवा आणि error वाचा.
2. `POST /drinks` ला नाव `"water"` सह पाठवा.
3. `POST /customers` पाठवा आणि पासवर्ड response मध्ये **नाही** हे तपासा.
4. `POST /big-orders` ला nested `address` आणि `items` च्या यादीसह पाठवा.
5. `ge=0` असलेले `calories` field जोडा.

## 🎯 प्रश्नमंजुषा
1. Validation अयशस्वी झाल्यास कोणता status code मिळतो? *(422)*
2. `CustomerIn` आणि `CustomerOut` दोन्ही का? *(पासवर्ड कधीही लीक होऊ नये म्हणून)*
3. `model_dump()` कशासाठी आहे? *(model चे dict मध्ये रूपांतर करण्यासाठी)*
