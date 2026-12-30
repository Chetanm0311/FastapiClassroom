# 06 · कडक मॅनेजर (Dependencies, Errors आणि Status Codes)

## 🎯 तुम्ही काय शिकाल
- पुन्हा वापरता येणाऱ्या तपासण्या **dependency** म्हणून लिहिणे आणि `Depends` ने जोडणे.
- `Query` ने query parameters ची validation करणे आणि `Header` ने request header वाचणे.
- endpoint चे संरक्षण करणारे आणि `401` परत देणारे गेट बनवणे.
- स्वतःचा exception तयार करणे आणि त्याचे सुटसुटीत response मध्ये रूपांतर करणे.
- प्रत्येक परिस्थितीसाठी योग्य **status code** निवडणे.

## 📖 गोष्ट
Chai Café मध्ये गर्दी वाढली आहे आणि Chotu ने **मॅनेजर शर्मा** यांना नेमले आहे. स्वयंपाकघरात कोणालाही शिरू देण्यापूर्वी शर्मा काही तपासण्या करतात:
1. "तुमच्याकडे staff ची चावी आहे का?" → header तपासणारी **dependency**.
2. "तुम्ही पान -3 मागत आहात का?" → pagination नीट करणारी **dependency**.
3. "जळलेला टोस्ट? तो मेन्यूमध्ये नाही!" → योग्य **error response**.

**Dependency** म्हणजे पुन्हा वापरता येणारा कोड, जो तुमच्या endpoint *च्या आधी* चालतो. एकदा लिहा आणि सगळीकडे वापरा.

## 🎬 ॲनिमेशन 1: मॅनेजरचे गेट
![मॅनेजरचे गेट](story-scene.svg)

## 🎬 ॲनिमेशन 2: गेटमधून जाणारा प्रवाह
![Dependency चे गेट](animation.svg)

## 🎬 ॲनिमेशन 3: Dependency, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

## 👨‍🏫 कोड चार टप्प्यांत बनवा
प्रत्येक टप्पा विद्यार्थ्यांसोबत लाइव्ह टाइप करा आणि पुढे जाण्यापूर्वी `/docs` मध्ये करून पाहा.

### टप्पा 1 · पहिली dependency: pagination
```python
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Query

app = FastAPI()

DRINKS = {
    1: "Masala Chai",
    2: "Cold Coffee",
    3: "Lemon Soda",
    4: "Filter Coffee",
    5: "Green Tea",
}


def pagination(
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
) -> dict[str, int]:
    return {"skip": skip, "limit": limit}


Page = Annotated[dict[str, int], Depends(pagination)]


@app.get("/drinks")
def list_drinks(page: Page):
    items = [{"id": drink_id, "name": name} for drink_id, name in DRINKS.items()]
    return items[page["skip"] : page["skip"] + page["limit"]]
```
**समजावून सांगा:** `pagination` हा एक छोटा मदतनीस आहे जो endpoint च्या आधी चालतो. `Depends` म्हणतो: "आधी हे चालव आणि जे मिळेल ते मला दे." `Annotated` मुळे type आणि dependency एकत्र राहतात, त्यामुळे function चा signature स्वच्छ राहतो.

**करून पाहा:** `/drinks?skip=2&limit=2` उघडा, मग `/drinks?limit=500` उघडून `422` error पाहा.

### टप्पा 2 · Staff च्या चावीची तपासणी
```python
STAFF_KEY = "chai123"


def require_staff(x_staff_key: Annotated[str | None, Header()] = None) -> None:
    if x_staff_key != STAFF_KEY:
        raise HTTPException(status_code=401, detail="Staff only! Show your key 🔑")
```
**समजावून सांगा:** हे गेट आहे. header मध्ये योग्य चावी नसेल तर dependency इथेच `401` उठवते आणि endpoint चालतच नाही. FastAPI `x_staff_key` हे `x-staff-key` header मधून वाचतो.

### टप्पा 3 · गेट endpoint ला लावा
```python
@app.delete("/drinks/{drink_id}", status_code=204, dependencies=[Depends(require_staff)])
def delete_drink(drink_id: int):
    if drink_id not in DRINKS:
        raise HTTPException(status_code=404, detail="No such drink")
    del DRINKS[drink_id]
```
**समजावून सांगा:** गेट एकदा लिहा आणि ज्या endpoint ला हवे तिथे लावा. endpoint ला तपासणी हवी पण तिचे परत आलेले मूल्य नको असेल तेव्हा `dependencies=[...]` वापरतात.

**करून पाहा:** `/docs` मध्ये header शिवाय DELETE चालवा, `401` मिळेल. header `x-staff-key: chai123` जोडा, `204` मिळेल.

### टप्पा 4 · स्वतःचा error बनवा
```python
from fastapi import Request
from fastapi.responses import JSONResponse


class BurntToastError(Exception):
    def __init__(self, item: str):
        self.item = item


@app.exception_handler(BurntToastError)
def burnt_toast_handler(request: Request, exc: BurntToastError):
    return JSONResponse(
        status_code=418,
        content={"message": f"'{exc.item}'? We don't serve that. The toaster is on strike 🍞🔥"},
    )


@app.get("/drinks/{drink_id}")
def get_drink(drink_id: str):
    if drink_id == "burnt-toast":
        raise BurntToastError(drink_id)
    if not drink_id.isdigit() or int(drink_id) not in DRINKS:
        raise HTTPException(status_code=404, detail="No such drink")
    return {"id": int(drink_id), "name": DRINKS[int(drink_id)]}
```
**समजावून सांगा:** तुमचा exception कोडमध्ये कुठेही उठवा. registered handler त्याचे एकसारख्या JSON response मध्ये रूपांतर करतो, त्यामुळे endpoint मध्ये response बनवण्याचा तपशील येत नाही.

**करून पाहा:** `/drinks/burnt-toast` उघडा आणि `418` चे उत्तर वाचा.

> संपूर्ण चालणारा कोड `main.py` मध्ये आहे.

## 🧠 महत्त्वाचे मुद्दे
| संकल्पना | कशी लक्षात ठेवाल |
|---|---|
| `Depends(f)` | endpoint च्या आधीचे **गेट** 🚪 |
| `Header()` | ग्राहक **खिशात** आणतो ते तिकीट |
| `401` | "तुम्ही **कोण** आहात?" |
| `403` | "तुम्हाला ओळखतो, पण **आत जाण्यास मनाई आहे**" |
| `exception_handler` | तुमचा स्वतःचा **error चा फलक** 🪧 |

## 🔁 Request चा प्रवाह
```mermaid
flowchart TD
    R[Request] --> D1[Depends: pagination]
    R --> D2[Depends: require_staff]
    D2 -->|चुकीची चावी| E[401 Unauthorized]
    D2 -->|योग्य चावी| F[Endpoint चालतो]
    D1 --> F
    F -->|सापडले नाही| E2[404]
    F -->|ठीक| OK[200 / 201]
```

## 🧩 Status code ची तालिका
| Code | नाव | कॅफेच्या भाषेत अर्थ |
|---|---|---|
| 200 | OK | हा घ्या तुमचा चहा |
| 201 | Created | ऑर्डर नोंदवली |
| 204 | No Content | काम झाले, परत द्यायला काही नाही |
| 400 | Bad Request | तुमची ऑर्डर समजली नाही |
| 401 | Unauthorized | तुम्ही कोण? |
| 403 | Forbidden | तुम्हाला ओळखतो, पण हे फक्त staff साठी आहे |
| 404 | Not Found | ते आमच्याकडे नाही |
| 409 | Conflict | ते आधीच आहे |
| 422 | Unprocessable | तुमच्या ऑर्डरमधील काही fields चुकीची आहेत (FastAPI आपोआप देतो) |
| 500 | Server Error | स्वयंपाकघराला आग लागली 🔥 (आपलीच चूक) |

## ▶️ चालवून पाहा
```bash
cd 06_dependencies_errors
uvicorn main:app --reload
```
`/docs` मध्ये `DELETE` साठी header `x-staff-key: chai123` लागतो. header सह आणि header शिवाय, दोन्ही करून पाहा.

## ✍️ सराव: स्वतः लिहा (e-commerce)
Classroom (`http://127.0.0.1:9000`) मध्ये या मॉड्यूलचा **✍️ Exercise** tab उघडा. विषय: pagination, admin गेट, स्वतःचा error आणि सध्याचा user. editor मध्ये कोड लिहा, **▶ Run tests** दाबा आणि ✅/❌ निकाल वाचा.

| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | Pagination dependency | `Depends`, `Query` |
| 2 | Admin key चे गेट (401) | `Header` |
| 3 | `OutOfStockError` (409) | `exception_handler` |
| 4 | `get_current_user` | एक dependency, अनेक route |

अडल्यास 💡 Hint पाहा, आणि शेवटी 👀 Solution. editor खालील **🔍 Try** box मध्ये तुम्ही तुमचा कोड कोणत्याही request ने चालवू शकता.

## 🧪 स्वतः करून पाहा
1. `GET /drinks?skip=2&limit=2` चालवा, मग `limit=500` (422).
2. चावीशिवाय DELETE (401), चुकीच्या चावीसह (401) आणि `chai123` सह (204) चालवा.
3. `GET /drinks/burnt-toast` चालवून स्वतःचा error सुरू करा.
4. दुसरी dependency जोडा जी प्रत्येक request चा path log करेल.

## 🎯 प्रश्नमंजुषा
1. `Depends` काय करतो? *(endpoint च्या आधी पुन्हा वापरता येणारा कोड चालवतो)*
2. 401 की 403: server ला तुम्ही कोण आहात ते माहीत नाही? *(401)*
3. 401 की 403: server तुम्हाला ओळखतो पण परवानगी नाही? *(403)*
